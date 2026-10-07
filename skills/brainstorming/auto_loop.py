"""Run the owner's loop without him: one new headless session per step.

A step is a build, an auto triage, the design of one queue entry or the design of
the next phase. The script is the loop: it holds no model and uses no tokens. Run
it from the project root:

    python auto_loop.py [sessions] [--pass LINE] [--review LINE]

`sessions` is the most sessions the run may start. The script prints one line per
session, then why the run stopped, the totals, what waits for the owner and what
the run did, and it saves all of that to a file outside the project.

Exit codes: 0 the run ended by its rules; 1 a session failed, left files behind
or made no progress; 2 a start check failed, and no session started.
Design: docs/epics/auto-loop.md in the workflow repo.
"""

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import NamedTuple

import judge

DEFAULT_SESSIONS = 4
MINUTES = {"build": None, "triage": 30, "design": 90, "phase": 120}  # a build has no time limit
FIRST_WORDS = 12  # of an entry in a prompt, and of a new entry in the summary
LABEL_WORDS = 4  # of an entry in a report line
RESULT_CHARACTERS = 200  # of a failed session's result text
REPLY_LINES = 5  # of a build's reply, before the line that says it waits
# One unit is one input token: the weights of docs/epics/cheaper-sessions.md.
WEIGHTS = {"input_tokens": 1, "cache_read_input_tokens": 0.1, "cache_creation_input_tokens": 2, "output_tokens": 5}

FOLDER = Path(__file__).absolute().parent
SKILL_FILE = FOLDER.parent / "autonomous-development" / "SKILL.md"  # it holds the /goal line
REVIEW_SKILL = ".claude/skills-archive/multi-agent-brainstorming"  # in the home folder; a design review reads it
REPORTS = Path.home() / ".claude" / "auto-loop-reports"
EPICS = "docs/epics"
DECISION_LOG = "docs/epics/decision-log.md"
STATUS = ("status", "--short", "--untracked-files=all")

WAITS = "AWAITING USER DECISION"
AUTO_DESIGN = "AUTO DESIGN"
PHASE_WORDS = ("decided", "parked", "draft", "nothing")  # what a phase session reports after "AUTO DESIGN"
DRAFT_STATUS = "Status: draft by the model"
DRAFT_FILE = re.compile(r"Draft design: `([^`]+)`")
PHASE_MARK = re.compile(r"\[phase [^\]]*\]")
PHASE_NUMBER = re.compile(r"\[phase (\d+)")


def git(*args: str) -> str | None:
    """What one git command prints in the project root; None when it fails. The tests replace this function."""
    try:
        run = subprocess.run(
            ["git", *args], capture_output=True, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace"
        )
    except OSError:
        return None
    return run.stdout.rstrip("\n") if run.returncode == 0 else None


def stop(process: subprocess.Popen) -> None:
    """Stop a session with all the processes it started."""
    try:
        if os.name == "nt":
            subprocess.run(
                ["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, stdin=subprocess.DEVNULL
            )
        else:
            os.killpg(process.pid, signal.SIGKILL)
        process.communicate(timeout=10)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass  # it is gone, or it does not answer; the run reports the session either way


def start_session(command: list[str], env: dict[str, str], minutes: int | None) -> tuple[int, str]:
    """One headless session in the project root, standard input closed: its exit code and what it printed.

    TimeoutError when it ran over its time limit. The tests replace this function.
    """
    process = subprocess.Popen(
        command,
        cwd=os.getcwd(),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        encoding="utf-8",
        errors="replace",
        start_new_session=os.name != "nt",  # its own process group, so that stop() reaches all of it
    )
    try:
        out, err = process.communicate(timeout=minutes * 60 if minutes else None)
    except subprocess.TimeoutExpired:
        stop(process)
        raise TimeoutError from None
    except KeyboardInterrupt:
        stop(process)
        raise
    return process.returncode, out or err


def stamp() -> str:
    """The time in the name of the report file. The tests replace this function."""
    return time.strftime("%Y%m%d-%H%M")


def plain(text: str) -> str:
    """A line as the run prints it: ASCII only."""
    return text.encode("ascii", "backslashreplace").decode("ascii")


def plural(count: int, word: str, many: str | None = None) -> str:
    return f"{count} {word if count == 1 else many or word + 's'}"


def amount(value) -> float:
    """A number of a session's result. A missing number counts as 0."""
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else 0


def units(result: dict) -> int:
    """What a session cost in units, from the `usage` numbers of its result."""
    usage = result.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    return round(sum(weight * amount(usage.get(name)) for name, weight in WEIGHTS.items()))


def read_result(output: str) -> dict | None:
    """The JSON object that a session printed, or None."""
    try:
        result = json.loads(output)
    except ValueError:
        return None
    return result if isinstance(result, dict) else None


def split_status(status: str) -> tuple[list[str], list[str]]:
    """The lines of `git status --short` as two lists of names: tracked files with changes, untracked files."""
    lines = [line for line in status.split("\n") if line.strip()]
    tracked = [line[3:] for line in lines if not line.startswith("??")]
    return tracked, [line[3:] for line in lines if line.startswith("??")]


def open_items(todo: str) -> list[str]:
    """The open items under the heading line "## Now": the first line of each, without its box."""
    items: list[str] = []
    inside = False
    for line in todo.split("\n"):
        if not inside:
            inside = line.rstrip() == "## Now"
        elif line.startswith("## "):
            break
        elif line.startswith("- [ ]"):
            items.append(line[5:].strip())
    return items


def marks(entry: str) -> str:
    """The marks that an entry starts with."""
    found = judge.MARKS.match(entry)
    return found.group(0) if found else ""


def unmarked(entry: str) -> str:
    return judge.MARKS.sub("", entry)


def fresh(entries: list[str]) -> int:
    """How many entries no triage has seen: those without `[owner]`."""
    return sum("[owner]" not in marks(entry) for entry in entries)


def phase_number(entry: str) -> float:
    """The number in an entry's `[phase N]` mark. An entry without such a number goes last."""
    found = PHASE_NUMBER.search(marks(entry))
    return int(found.group(1)) if found else float("inf")


def label(entry: str) -> str:
    """An entry in a report line: its phase mark and its first words."""
    phase = PHASE_MARK.search(marks(entry))
    words = " ".join(unmarked(entry).split()[:LABEL_WORDS])
    return f"{phase.group(0)} {words}" if phase else words


def first_words(text: str, texts: list[str]) -> str:
    """The first 12 words of an entry without its marks; more while another entry starts with the same words."""
    words = text.split()
    for count in range(FIRST_WORDS, len(words)):
        start = " ".join(words[:count])
        if sum(other.startswith(start) for other in texts) == 1:
            return start
    return text


def draft_files() -> list[str]:
    """The files in docs/epics/ that hold a line starting with "Status: draft by the model"."""
    return [
        path.as_posix()
        for path in sorted(Path(EPICS).glob("*.md"))
        if any(line.startswith(DRAFT_STATUS) for line in judge.read_text(str(path)).split("\n"))
    ]


def goal_line(skill: str) -> str | None:
    """The fenced block under the heading "## Goal condition", its lines joined with spaces; None without a /goal line."""
    lines = skill.split("\n")
    heading = next((number for number, line in enumerate(lines) if line.rstrip() == "## Goal condition"), None)
    if heading is None:
        return None
    block: list[str] = []
    fences = 0
    for line in lines[heading + 1 :]:
        if line.startswith("```"):
            fences += 1
            if fences == 2:
                break
        elif fences:
            block.append(line)
        elif line.startswith("## "):
            break  # the next heading: no block stands under this one
    goal = judge.collapse(" ".join(block))
    return goal if fences == 2 and goal.startswith("/goal ") else None


def choose_step(todo: str, skipped: set[str], drafts: list[str]) -> tuple[str, str]:
    """The next step, and for a design its entry: the first line of the step choice that holds.

    ("end", why) when nothing is left that the run may do.
    """
    entries = judge.read_marked_entries(todo)
    if open_items(todo):
        return "build", ""
    if fresh(entries):
        return "triage", ""
    waiting = [entry for entry in entries if "[draft]" not in marks(entry) and unmarked(entry) not in skipped]
    if waiting:
        return "design", min(waiting, key=phase_number)  # among equals the first in the file
    if entries:
        return "end", "only entries that wait for you are left"
    if drafts:
        return "end", "a phase design waits for you as a draft"
    return "phase", ""


def session_command(claude: str, prompt: str) -> list[str]:
    """One headless session: it may edit files, use the shell and read two folders outside the project."""
    return [
        claude,
        "-p",
        prompt,
        "--permission-mode",
        "acceptEdits",
        "--allowedTools",
        "Bash,PowerShell,Read",
        "--add-dir",
        FOLDER.as_posix(),
        "--add-dir",
        f"{Path.home().as_posix()}/{REVIEW_SKILL}",
        "--output-format",
        "json",
    ]


class State(NamedTuple):
    """What the script reads before and after each session, and compares."""

    head: str
    items: list[str]  # the open items of `## Now`
    entries: list[str]  # the entries of `## Discovered`, with their marks
    decisions: list[str]  # the `### ` lines of the decision log


def read_state() -> State:
    todo = judge.read_text("TODO.md")
    log = judge.read_text(DECISION_LOG)
    decisions = [line.rstrip() for line in log.split("\n") if line.startswith("### ")]
    head = git("rev-parse", "--short", "HEAD") or ""
    return State(head, open_items(todo), judge.read_marked_entries(todo), decisions)


def changes(before: State, after: State) -> list[str]:
    """What a session changed, for the summary: its commits, items, decisions and new entries."""
    lines: list[str] = []
    if after.head and after.head != before.head:
        span = f"{before.head}..{after.head}" if before.head else after.head
        log = git("log", "--reverse", "--format=%h %s", span) or ""
        lines += [f"commit {line}" for line in log.split("\n") if line]
    lines += [f"closed {item}" for item in before.items if item not in after.items]
    lines += [f"new item {item}" for item in after.items if item not in before.items]
    lines += [f"decision {line[4:]}" for line in after.decisions if line not in before.decisions]
    old = [unmarked(entry) for entry in before.entries]
    for entry in after.entries:
        # A draft keeps its entry and adds two sentences to it: that is no new entry.
        if not any(unmarked(entry).startswith(start) for start in old):
            lines.append("new entry " + " ".join(entry.split()[:FIRST_WORDS]))
    return lines


class Run:
    """One run of the loop: its sessions, every line it printed and what waits for the owner."""

    def __init__(
        self, limit: int, pass_line: str | None, review_line: str, claude: str, goal: str, untracked: list[str]
    ):
        self.limit = limit
        self.pass_line = pass_line
        self.review_line = review_line
        self.claude = claude
        self.goal = goal
        self.untracked = set(untracked)  # the untracked files that the run started with
        self.stamp = stamp()
        self.first = git("rev-parse", "--short", "HEAD") or ""  # the commit before the run
        self.lines: list[str] = []  # every line the run printed
        self.done: list[tuple[str, list[str]]] = []  # each session's report line, and what the session changed
        self.cost = 0.0
        self.units = 0
        self.skipped: set[str] = set()  # the entries that a design session left as they were
        self.waits: list[str] = []  # what the sessions of this run left for the owner
        self.next = ""  # the step that the limit of sessions kept the run from

    def say(self, line: str) -> None:
        line = plain(line)
        print(line, flush=True)
        self.lines.append(line)

    def prompt(self, step: str, entry: str, entries: list[str]) -> str:
        if step == "build":
            return self.goal
        if step == "triage":
            return "/brainstorming triage auto" + (f" {self.pass_line}" if self.pass_line else "")
        design = (
            f'/brainstorming auto design: read "{FOLDER.as_posix()}/auto-design.md" in your first turn'
            f" and follow it. Review line: {self.review_line}."
        )
        if step == "phase":
            return f"{design} No entry: take the next phase."
        return f"{design} Entry: {first_words(unmarked(entry), [unmarked(other) for other in entries])}"

    def finish(self, number: int, step: str, text: str, before: State, result: dict | None = None) -> None:
        """Print a session's report line, add its cost to the totals and keep what the session changed."""
        line = f"{number} {step:<8}{text}"
        if result is not None:
            cost, spent = float(amount(result.get("total_cost_usd"))), units(result)
            self.cost += cost
            self.units += spent
            line = f"{number} {step:<8}{text:<45}  ${cost:.2f}  {spent:,} units"
        self.say(line)
        self.done.append((self.lines[-1], changes(before, read_state())))

    def session(self, number: int, step: str, entry: str) -> str:
        """Run one session and report it: "ok", "failed", "waits", "no progress" or "unchanged"."""
        before = read_state()
        env = dict(os.environ)
        if step == "build":
            env.pop(judge.KEY_VAR, None)  # the key is Jev's, and a project must not spend from it
        command = session_command(self.claude, self.prompt(step, entry, before.entries))
        try:
            code, output = start_session(command, env, MINUTES[step])
        except TimeoutError:
            self.finish(number, step, "failed: time limit, cost unknown", before)
            for line in (git(*STATUS) or "").split("\n"):
                if line.strip():
                    self.say(f"  {line}")
            return "failed"
        except OSError as problem:
            self.finish(number, step, f"failed: could not start: {problem}", before)
            return "failed"
        except KeyboardInterrupt:
            self.finish(number, step, "stopped by Ctrl+C, cost unknown", before)
            raise

        result = read_result(output)
        if result is None or code or result.get("is_error"):
            words = judge.collapse(output if result is None else str(result.get("result") or ""))
            reason = "no JSON object" if result is None else f"exit code {code}" if code else "is_error"
            self.finish(number, step, f"failed: {words[:RESULT_CHARACTERS] or reason}", before, result)
            return "failed"
        status = git(*STATUS)
        tracked, untracked = split_status(status or "")
        new = sorted(set(untracked) - self.untracked)
        if status is None or tracked:
            self.finish(number, step, "failed: uncommitted changes", before, result)
            return "failed"
        if new:
            self.finish(number, step, f"failed: new untracked files: {', '.join(new)}", before, result)
            return "failed"

        after = read_state()
        reply = [line.strip() for line in str(result.get("result") or "").split("\n") if line.strip()]
        report = next((line for line in reversed(reply) if line.startswith(AUTO_DESIGN)), "")
        verdict = "ok"
        if step == "build":
            closed = len(before.items) - len(after.items)
            if reply and reply[-1] == WAITS:
                text, verdict = "waits for you", "waits"
                self.waits += ["- build:", *(f"    {line}" for line in reply[-1 - REPLY_LINES : -1])]
            elif closed > 0:
                text = f"ok: {plural(closed, 'item')} closed"
            else:
                text, verdict = "no item closed", "no progress"
        elif step == "triage":
            handled = fresh(before.entries) - fresh(after.entries)
            if handled > 0:
                text = f"ok: {plural(handled, 'entry', 'entries')} handled"
            else:
                text, verdict = "no progress", "no progress"
        elif step == "design":
            mine = unmarked(entry)
            now = next((other for other in after.entries if unmarked(other).startswith(mine)), None)
            if now is None:
                word = "parked" if report.startswith(f"{AUTO_DESIGN} parked") else "decided"
            elif "[draft]" in marks(now):
                word = "draft"
            else:
                word, verdict = "entry unchanged", "unchanged"
                self.skipped.add(mine)
            text = f"{word}: {label(entry)}"
        else:
            word = (report[len(AUTO_DESIGN) :].split() or [""])[0].rstrip(":")
            if word in PHASE_WORDS:
                text = word
                self.waits.append(f"- phase: {report}")
            else:
                text, verdict = "failed: no report line", "failed"
        self.finish(number, step, text, before, result)
        if report and step in ("design", "phase"):
            self.say(f"  {report}")
        return verdict

    def sessions(self) -> tuple[int, str]:
        """Sessions in turn until a stop rule holds: the exit code, and why the run stopped."""
        unchanged = 0  # design sessions in a row that left their entries as they were
        while True:
            step, entry = choose_step(judge.read_text("TODO.md"), self.skipped, draft_files())
            if step == "end":
                return 0, entry
            verdict = self.session(len(self.done) + 1, step, entry)
            if verdict == "failed":
                return 1, "a session failed"
            if verdict == "waits":
                return 0, "a build waits for your decision"
            unchanged = unchanged + 1 if verdict == "unchanged" else 0
            if verdict == "no progress" or unchanged == 2:
                return 1, "no progress"
            if step == "phase":
                return 0, "a phase session ran"
            if len(self.done) == self.limit:
                step, entry = choose_step(judge.read_text("TODO.md"), self.skipped, draft_files())
                self.next = {"design": f"design {label(entry)}", "end": f"nothing: {entry}"}.get(step, step)
                return 0, f"the limit of {plural(self.limit, 'session')}"

    def waiting(self) -> list[str]:
        """What the owner must look at: the drafts on disk, then what the sessions of this run left."""
        lines: list[str] = []
        named: set[str] = set()
        for entry in judge.read_marked_entries(judge.read_text("TODO.md")):
            if "[draft]" in marks(entry):
                file = DRAFT_FILE.search(entry)
                named.update(file.groups() if file else ())
                lines.append(f"- draft: {label(entry)}" + (f" - {file.group(1)}" if file else ""))
        lines += [f"- phase draft: {path}" for path in draft_files() if path not in named]
        return lines + self.waits

    def save(self) -> None:
        """Save every line the run printed to a file outside the project, and name the file in the last line."""
        name = f"{Path.cwd().name}-{self.stamp}"
        path, number = REPORTS / f"{name}.txt", 1
        while path.exists():  # another run of this minute: its report stays
            number += 1
            path = REPORTS / f"{name}-{number}.txt"
        saved = plain(f"saved: {path}")
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(("\n".join([*self.lines, saved]) + "\n").encode("utf-8"))
        except OSError as problem:
            saved = f"not saved: {path}: {problem.strerror or problem}"
        self.say(saved)

    def loop(self) -> int:
        """The whole run: the sessions, then the report's end and the summary. The exit code of the run."""
        try:
            code, reason = self.sessions()
        except KeyboardInterrupt:
            code, reason = 1, "Ctrl+C"
        self.say(f"stopped: {reason}")
        if self.next:
            self.say(f"next: {self.next}")
        self.say(f"total: {plural(len(self.done), 'session')}, ${self.cost:.2f}, {self.units:,} units")
        waiting = self.waiting()
        if waiting:
            self.say("waits for you:")
            for line in waiting:
                self.say(line)
        self.say("what the run did:")
        for line, changed in self.done:
            self.say(line)
            for change in changed:
                self.say(f"    {change}")
        last = git("rev-parse", "--short", "HEAD") or ""
        if last and last != self.first:
            span = f"{self.first}..{last}" if self.first else last
            self.say(f"git log {span}")
            self.say(git("diff", "--shortstat", span) or " no change in the files")
        else:
            self.say("no commit in this run")
        self.save()
        return code


def given(text: str | None, name: str) -> str | None:
    """A pass line or a review line as the owner gave it, with a point; BadInput when it is no such line."""
    if text is None:
        return None
    judge.parse_line(text, name, 0)
    return text.replace(",", ".")


def start(args: argparse.Namespace) -> Run:
    """The start checks, then a run that has started no session. BadInput names the first problem in one line."""
    limit = DEFAULT_SESSIONS
    if args.sessions is not None:
        if not (args.sessions.isascii() and args.sessions.isdigit() and int(args.sessions) >= 1):
            raise judge.BadInput(f"bad number of sessions: {args.sessions}")
        limit = int(args.sessions)
    pass_line = given(args.pass_line, "pass")
    review_line = given(args.review_line, "review") or f"{judge.DEFAULT_REVIEW:.2f}"
    claude = shutil.which("claude")
    if not claude:
        raise judge.BadInput("claude is not found")
    if git("rev-parse", "--show-prefix") != "":
        raise judge.BadInput(f"not the root of a git folder: {Path.cwd()}")
    for name in ("TODO.md", "PLAN.md"):
        if not Path(name).is_file():
            raise judge.BadInput(f"no {name} in {Path.cwd()}")
    status = git(*STATUS)
    tracked, untracked = split_status(status or "")
    if status is None or tracked:
        raise judge.BadInput("uncommitted changes in tracked files: " + ", ".join(tracked))
    if not os.environ.get(judge.KEY_VAR, "").strip():
        raise judge.BadInput(judge.NO_KEY)
    goal = goal_line(judge.read_text(str(SKILL_FILE)))
    if not goal:
        raise judge.BadInput(f"cannot read the /goal line from {SKILL_FILE}")
    return Run(limit, pass_line, review_line, claude, goal, untracked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run build, triage, design and phase sessions in turn, each new and headless."
    )
    parser.add_argument(
        "sessions", nargs="?", help=f"the most sessions this run may start (default: {DEFAULT_SESSIONS})"
    )
    parser.add_argument(
        "--pass", dest="pass_line", metavar="LINE", help="the pass line of an auto triage (default: the triage's own)"
    )
    parser.add_argument(
        "--review",
        dest="review_line",
        metavar="LINE",
        help=f"the review line of a design session (default: {judge.DEFAULT_REVIEW:.2f})",
    )
    args = parser.parse_args(argv)
    try:
        run = start(args)
    except judge.BadInput as problem:
        print(problem, file=sys.stderr)
        return 2
    return run.loop()


if __name__ == "__main__":
    sys.exit(main())
