"""Run the owner's loop without him: one new headless session per step.

A step is a build, an auto triage, the design of one queue entry or the design of
the next phase. The script is the loop: it holds no model and uses no tokens. Run
it from the project root:

    python auto_loop.py [sessions] [--until week|5h] [--week-line N] [--b-effort LEVEL] [--g-effort LEVEL]
                        [--pass LINE] [--review LINE]

`sessions` is an optional cap on the sessions of the run. The run goes on until a
plan limit: near the 5-hour limit it waits for the reset (`--until week`) or stops
(`--until 5h`), and it stops before the weekly use would reach the week line. Each
line the run prints starts with the time: what a session does, what it finished
while it runs and how it ended; at the end why the run stopped, the totals, what
waits for the owner and what the run did. Each line goes at once to a file outside
the project.

A build closes an item, or ends with the line PART DONE: then four checks decide
whether it did one part of its item, and the next build goes on with it. An item
still open after 5 parts stops the run before the next build.

Exit codes: 0 the run ended by its rules; 1 a session failed, left files behind
or made no progress; 2 a start check failed, and no session started.
Design: docs/epics/auto-loop.md, docs/epics/auto-loop-unattended.md and
docs/epics/one-item-sessions.md in the workflow repo.
"""

import argparse
import json
import os
import queue
import re
import shutil
import signal
import subprocess
import sys
import textwrap
import threading
import time
from pathlib import Path
from typing import NamedTuple

import judge

sys.path.insert(0, str(Path(__file__).absolute().parent.parent / "autonomous-development"))
import context_line  # noqa: E402  the context line, the same as the hook's
import move_done  # noqa: E402  the match of a HANDOVER.md heading with an item, the same as at the close

MINUTES = {"build": None, "triage": 30, "design": 90, "phase": 120}  # a build has no time limit
EFFORTS = ("low", "medium", "high", "xhigh", "max")
B_EFFORT = "high"  # the default effort of triage, design and phase sessions: all of them run /brainstorming
G_EFFORT = "medium"  # the default effort of builds: they run /goal
UNTIL = ("week", "5h")  # what the run does near the 5-hour limit: wait for its reset, or stop
WEEK_LINE = 80  # the default week line, in percent
FIVE_HOUR = "five_hour"  # the 5-hour window; every other window counts like the weekly one
FIVE_HOUR_LINE = 90  # the 5-hour use, in percent, at which the run waits or stops
WINDOW_NAMES = {FIVE_HOUR: "5-hour", "seven_day": "week"}
PROBE = ["-p", "Reply with the word ok.", "--model", "haiku", "--output-format", "stream-json", "--verbose"]
PROBE_MINUTES = 2
ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001  # SetThreadExecutionState: the computer stays awake
NO_PLAN = (
    "cannot watch the plan limits: the start probe found no plan numbers (a login with an API key has none,"
    " and it bills real dollars); give a number of sessions to run anyway"
)
FIRST_WORDS = 12  # of an entry in a prompt
TRIAGE_ENTRIES = 10  # the most entries one triage takes
RESULT_CHARACTERS = 200  # of a failed session's text
POLL_SECONDS = 1  # how often the reader of a session looks at the clock and lets Ctrl+C through
# One unit is one input token: the weights of docs/epics/cheaper-sessions.md.
WEIGHTS = {"input_tokens": 1, "cache_read_input_tokens": 0.1, "cache_creation_input_tokens": 2, "output_tokens": 5}

WIDTH = 100  # of a printed line, its time included
MORE = "      |  "  # the start of a line that goes on with the text of the line above
# What the console cannot show: the signs that a model writes most, as plain ASCII.
SIGNS = str.maketrans(
    {"—": "-", "–": "-", "·": "-", "‘": "'", "’": "'", "“": '"', "”": '"', "…": "..."}
)

FOLDER = Path(__file__).absolute().parent
SKILL_FILE = FOLDER.parent / "autonomous-development" / "SKILL.md"  # it holds the /goal line
REVIEW_SKILL = ".claude/skills-archive/multi-agent-brainstorming"  # in the home folder; a design review reads it
REPORTS = Path.home() / ".claude" / "auto-loop-reports"
PROJECTS = Path.home() / ".claude" / "projects"  # the session logs: <project folder>/<session id>.jsonl
EPICS = "docs/epics"
DECISION_LOG = "docs/epics/decision-log.md"
HANDOVER = "HANDOVER.md"
STATUS = ("status", "--short", "--untracked-files=all")

WAITS = "AWAITING USER DECISION"
PART_DONE = "PART DONE"
PART = re.compile(r"Part (\d+) of this item\b")  # the line of a HANDOVER.md section that gives its part
PART_LIMIT = 5  # an open item at this part or more stops the run before a build
AUTO_DESIGN = "AUTO DESIGN"
PROGRESS = "PROGRESS:"
PROGRESS_RULE = (
    "A script runs this session and shows the owner your progress. Each time you finish a piece of work the owner"
    " would care about, write one line on its own: `PROGRESS: <what is done, in plain words, at most 15 words>`."
    " Write none for reading, testing or committing, and none in your final reply."
)
PHASE_WORDS = ("decided", "parked", "draft", "nothing")  # what a phase session reports after "AUTO DESIGN"
DRAFT_STATUS = "Status: draft by the model"
DRAFT_FILE = re.compile(r"Draft design: `([^`]+)`")
PHASE_NUMBER = re.compile(r"\[phase (\d+)")

clock = time.time  # the tests replace the clock and the sleep
sleep = time.sleep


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
        process.wait(timeout=10)  # its pipes stay with the threads that read them
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass  # it is gone, or it does not answer; the run reports the session either way


def keep_awake(on: bool) -> None:
    """On Windows the computer does not sleep while the run goes on; the screen may turn off. Elsewhere nothing."""
    if os.name != "nt":
        return
    import ctypes

    try:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | (ES_SYSTEM_REQUIRED if on else 0))
    except (AttributeError, OSError):
        pass  # Windows drops the request when the script ends in any way


def read_lines(stream, put) -> None:
    """Every line of a pipe to `put` as it comes, then None when the pipe ends."""
    for line in stream:
        put(line)
    put(None)


def start_session(command: list[str], env: dict[str, str], minutes: float | None, take) -> tuple[int, str]:
    """One headless session in the project root, standard input closed: its exit code and its standard error.

    Each line of its standard output goes to `take` as it comes; a thread reads each pipe, so neither fills up.
    TimeoutError when it ran over its time limit; at that limit and at Ctrl+C the whole session stops.
    The tests replace this function.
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
    lines: queue.Queue = queue.Queue()
    errors: list[str | None] = []
    readers = [
        threading.Thread(target=read_lines, args=(process.stdout, lines.put), daemon=True),
        threading.Thread(target=read_lines, args=(process.stderr, errors.append), daemon=True),
    ]
    for reader in readers:
        reader.start()
    deadline = time.monotonic() + minutes * 60 if minutes else None
    try:
        while True:
            if deadline is not None and time.monotonic() >= deadline:
                raise subprocess.TimeoutExpired(command, minutes * 60)
            try:
                line = lines.get(timeout=POLL_SECONDS)
            except queue.Empty:
                continue
            if line is None:
                break
            take(line)
        code = process.wait(timeout=None if deadline is None else max(deadline - time.monotonic(), 0))
    except subprocess.TimeoutExpired:
        stop(process)
        raise TimeoutError from None
    except KeyboardInterrupt:
        stop(process)
        raise
    readers[1].join(timeout=10)
    return code, "".join(line for line in errors if line)


def hour(seconds: float) -> str:
    return time.strftime("%H:%M", time.localtime(seconds))


def stamp() -> str:
    """The time in the name of the report file."""
    return time.strftime("%Y%m%d-%H%M", time.localtime(clock()))


def duration(seconds: float) -> str:
    """A time span in whole minutes, as words."""
    minutes = round(seconds / 60)
    if not minutes:
        return "less than a minute"
    if minutes < 60:
        return plural(minutes, "minute")
    hours = plural(minutes // 60, "hour")
    return f"{hours} {plural(minutes % 60, 'minute')}" if minutes % 60 else hours


def plain(text: str) -> str:
    """A line as the run prints it: ASCII only."""
    return text.translate(SIGNS).encode("ascii", "backslashreplace").decode("ascii")


def plural(count: int, word: str, many: str | None = None) -> str:
    return f"{count} {word if count == 1 else many or word + 's'}"


def sentence(text: str) -> str:
    """A text with a point at its end, unless it ends with a sign already."""
    text = text.rstrip()
    return text if not text or text[-1] in ".!?:;" else text + "."


def amount(value) -> float:
    """A number of a session's result. A missing number counts as 0."""
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) else 0


def units(result: dict) -> int:
    """What a session cost in units, from the `usage` numbers of its result."""
    usage = result.get("usage")
    usage = usage if isinstance(usage, dict) else {}
    return round(sum(weight * amount(usage.get(name)) for name, weight in WEIGHTS.items()))


def split_status(status: str) -> tuple[list[str], list[str]]:
    """The lines of `git status --short` as two lists of names: tracked files with changes, untracked files."""
    lines = [line for line in status.split("\n") if line.strip()]
    tracked = [line[3:] for line in lines if not line.startswith("??")]
    return tracked, [line[3:] for line in lines if line.startswith("??")]


class Window(NamedTuple):
    """The latest numbers of one plan limit window, from a session's `rate_limit_event` lines."""

    use: float  # 0 to 1
    resets: float | None  # Unix seconds
    status: str  # `allowed`, `allowed_warning`, `rejected` and the like


def window_order(name: str) -> tuple[int, str]:
    """The 5-hour window first, then the weekly one, then the others by name."""
    return (0 if name == FIVE_HOUR else 1 if name == "seven_day" else 2), name


def limit_name(name: str) -> str:
    return {FIVE_HOUR: "the 5-hour limit", "seven_day": "the weekly limit"}.get(name, f"the {name.replace('_', ' ')} limit")


def percent(use: float) -> int:
    return round(use * 100)


class Item(NamedTuple):
    """An open item of `## Now`: its first line names it; the text is all its lines, line breaks as spaces."""

    head: str
    text: str


def open_items(todo: str) -> list[Item]:
    """The open items under the heading line "## Now", without their boxes."""
    items: list[list[str]] = []
    inside = False
    for line in todo.split("\n"):
        if not inside:
            inside = line.rstrip() == "## Now"
        elif line.startswith("## "):
            break
        elif line.startswith("- ["):
            items.append([line[5:].strip()] if line.startswith("- [ ]") else [])
        elif items and items[-1]:
            items[-1].append(line)
    return [Item(lines[0], judge.collapse(" ".join(lines))) for lines in items if lines]


def marks(entry: str) -> str:
    """The marks that an entry starts with."""
    found = judge.MARKS.match(entry)
    return found.group(0) if found else ""


def unmarked(entry: str) -> str:
    return judge.MARKS.sub("", entry)


def fresh(entries: list[str]) -> list[str]:
    """The entries no triage has seen: those without `[owner]`, earliest phase first."""
    return sorted((entry for entry in entries if "[owner]" not in marks(entry)), key=phase_number)


def phase_number(entry: str) -> float:
    """The number in an entry's `[phase N]` mark. An entry without such a number goes last."""
    found = PHASE_NUMBER.search(marks(entry))
    return int(found.group(1)) if found else float("inf")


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


def choose_step(todo: str, skipped: set[str], drafts: list[str], blocked: set[str] = frozenset()) -> tuple[str, str]:
    """The next step, and for a design its entry: the first line of the step choice that holds.

    `blocked` holds the full texts of the items that a build of this run could not do. ("end", why) when nothing
    is left that the run may do.
    """
    entries = judge.read_marked_entries(todo)
    items = open_items(todo)
    if fresh(entries):
        return "triage", ""
    if any(item.text not in blocked for item in items):
        return "build", ""
    waiting = [entry for entry in entries if "[draft]" not in marks(entry) and unmarked(entry) not in skipped]
    if waiting:
        return "design", min(waiting, key=phase_number)  # among equals the first in the file
    if entries:
        return "end", "only entries that wait for you are left"
    if items:
        return "end", "only work that waits for you is left"
    if drafts:
        return "end", "a phase design waits for you as a draft"
    return "phase", ""


def session_command(claude: str, prompt: str, effort: str) -> list[str]:
    """One headless session: it may edit files, use the shell and read two folders outside the project.

    It prints its events as JSON lines, and the appended rule asks it for `PROGRESS:` lines.
    """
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
        "--effort",
        effort,
        "--output-format",
        "stream-json",
        "--verbose",
        "--append-system-prompt",
        PROGRESS_RULE,
    ]


class State(NamedTuple):
    """What the script reads before and after each session, and compares."""

    head: str
    items: list[Item]  # the open items of `## Now`
    entries: list[str]  # the entries of `## Discovered`, with their marks
    decisions: list[str]  # the `### ` lines of the decision log
    parts: dict[str, int | None]  # the sections of HANDOVER.md: each cleaned heading and its part


def read_state() -> State:
    todo = judge.read_text("TODO.md")
    log = judge.read_text(DECISION_LOG)
    decisions = [line.rstrip() for line in log.split("\n") if line.startswith("### ")]
    head = git("rev-parse", "--short", "HEAD") or ""
    parts = handover_parts(judge.read_text(HANDOVER))
    return State(head, open_items(todo), judge.read_marked_entries(todo), decisions, parts)


def handover_parts(text: str) -> dict[str, int | None]:
    """Each section of HANDOVER.md: its heading, cleaned as at the close, and the N of its first line
    "Part N of this item."; None without such a line."""
    parts: dict[str, int | None] = {}
    heading = None
    for line in text.split("\n"):
        if line.startswith("## "):
            heading = move_done.clean(line[3:])
            parts[heading] = None
        elif heading is not None and parts[heading] is None:
            found = PART.match(line.strip())
            if found:
                parts[heading] = int(found.group(1))
    return parts


def new_part(before: State, after: State) -> tuple[str, int] | str:
    """The section of HANDOVER.md that a build wrote as one part of an open item: its heading and its part.

    Exactly one section is new with part 1, or has a part one higher, and its heading names exactly one open
    item. Otherwise why not, as words.
    """
    changed = [(heading, part) for heading, part in after.parts.items() if before.parts.get(heading, 0) != part]
    if not changed:
        return f"{HANDOVER} holds no new part"
    if len(changed) > 1:
        return f"{HANDOVER} changed {len(changed)} sections: {', '.join(heading for heading, _ in changed)}"
    heading, part = changed[0]
    want = (before.parts.get(heading) or 0) + 1
    if part is None:
        return f'its {HANDOVER} section "{heading}" gives no part number'
    if part != want:
        return f'its {HANDOVER} section "{heading}" is at part {part}, not part {want}'
    named = sum(move_done.names(heading, item.head) for item in after.items)
    if named != 1:
        return f'its {HANDOVER} section "{heading}" names {plural(named, "open item") if named else "no open item"}'
    return heading, part


def long_item(todo: str, blocked: set[str]) -> tuple[str, int] | None:
    """The first section of HANDOVER.md at part PART_LIMIT or more whose heading names exactly one open item, and
    that item is not blocked: its heading and its part. None without one."""
    items = open_items(todo)
    for heading, part in handover_parts(judge.read_text(HANDOVER)).items():
        named = [item for item in items if move_done.names(heading, item.head)]
        if part is not None and part >= PART_LIMIT and len(named) == 1 and named[0].text not in blocked:
            return heading, part
    return None


def orphans(todo: str) -> list[str]:
    """The headings of the HANDOVER.md sections that name no open item, cleaned as at the close."""
    items = open_items(todo)
    return [
        heading
        for heading in handover_parts(judge.read_text(HANDOVER))
        if not any(move_done.names(heading, item.head) for item in items)
    ]


def log_context(session: str) -> int | None:
    """The largest context size in a session's log, each line read as the hook reads it; None without one."""
    if not session.replace("-", "").isalnum():
        return None
    sizes: list[int] = []
    for path in PROJECTS.glob(f"*/{session}.jsonl"):
        try:
            with open(path, "rb") as log:
                for raw in log:
                    if b'"assistant"' not in raw:
                        continue
                    try:
                        size = context_line.size_of(json.loads(raw))
                    except ValueError:  # a broken line
                        continue
                    if size is not None:
                        sizes.append(size)
        except OSError:
            continue
    return max(sizes, default=None)


def new_entries(before: State, after: State) -> list[str]:
    """The entries that a session added to `## Discovered`, with their marks."""
    old = [unmarked(entry) for entry in before.entries]
    # A draft keeps its entry and adds two sentences to it: that is no new entry.
    return [entry for entry in after.entries if not any(unmarked(entry).startswith(start) for start in old)]


def changes(before: State, after: State) -> list[str]:
    """What a session changed, for the summary: its items, decisions and new entries, each in full."""
    heads = {item.head for item in before.items}, {item.head for item in after.items}
    lines = [f"Closed item: {item.text}" for item in before.items if item.head not in heads[1]]
    lines += [f"New item: {item.text}" for item in after.items if item.head not in heads[0]]
    lines += [f"New decision: {line[4:]}" for line in after.decisions if line not in before.decisions]
    return lines + [f"New entry: {entry}" for entry in new_entries(before, after)]


def reply_lines(result: dict) -> list[str]:
    """The lines of a session's final reply that are not empty, without `PROGRESS:` lines: no such line hides its end."""
    lines = (line.strip() for line in str(result.get("result") or "").split("\n"))
    return [line for line in lines if line and not line.startswith(PROGRESS)]


def step_word(step: str) -> str:
    return {"build": "build", "triage": "triage", "design": "design session", "phase": "phase session"}[step]


class Run:
    """One run of the loop: its sessions, every line it printed and what waits for the owner."""

    def __init__(
        self,
        limit: int | None,
        until: str,
        week_line: int,
        efforts: dict[str, str],
        pass_line: str | None,
        review_line: str,
        claude: str,
        goal: str,
        untracked: list[str],
    ):
        self.limit = limit  # the cap on the sessions of the run; None without one
        self.until = until
        self.week_line = week_line
        self.efforts = efforts  # by step: a build's effort, or that of the brainstorming sessions
        self.pass_line = pass_line
        self.review_line = review_line
        self.claude = claude
        self.goal = goal
        self.untracked = set(untracked)  # the untracked files that the run started with
        self.first = git("rev-parse", "--short", "HEAD") or ""  # the commit before the run
        self.began = clock()
        self.report, self.jev = name_report()
        self.unsaved = ""  # why the report could not be written; empty while it can
        self.lines: list[str] = []  # every line the run printed
        self.done: list[tuple[str, list[str]]] = []  # each session's end sentence, and what the session changed
        self.units = 0
        self.skipped: set[str] = set()  # the entries that a design session left as they were
        self.blocked: set[str] = set()  # the full texts of the open items that a build of this run could not do
        self.handover: list[str] = []  # the entries, without marks, that that build added for the owner
        self.waits: list[tuple[str, list[str]]] = []  # what the sessions of this run left for the owner
        self.next = ""  # the step that the limit of sessions kept the run from
        self.result: dict | None = None  # the `result` line of the session that runs
        self.other: list[str] = []  # what the session printed that is no JSON object
        self.session_id = ""  # of the session that runs, from its stream
        self.context: int | None = None  # its largest context size in the stream; None while no event gave one
        self.windows: dict[str, Window] = {}  # the latest numbers of every plan limit window
        self.rises: dict[str, dict[str, float]] = {}  # by kind of step and window: the biggest rise of one session
        self.uses: dict[str, list[float]] = {}  # by window: the use at the first and the last event of this session
        self.warned: set[tuple[str, str]] = set()  # the windows and states that this session warned of

    def say(self, text: str, indent: str = "", hang: str = "") -> None:
        """One sentence, as lines of at most 100 characters: the first with the time, the others with `      |  `.

        Each line goes to the console and to the report at once. A word longer than a line stays whole.
        """
        rows = textwrap.wrap(
            plain(judge.collapse(text)),
            WIDTH - len(MORE),
            initial_indent=indent,
            subsequent_indent=indent + hang,
            break_long_words=False,
            break_on_hyphens=False,
        )
        for number, row in enumerate(rows):
            line = (f"{hour(clock())} |  " if number == 0 else MORE) + row
            print(line, flush=True)
            self.lines.append(line)
            self.save(line)

    def save(self, line: str) -> None:
        if self.unsaved:
            return
        try:
            with open(self.report, "ab") as report:
                report.write(f"{line}\n".encode("utf-8"))
        except OSError as problem:
            self.unsaved = problem.strerror or str(problem)

    def limits(self, event: dict, live: bool) -> None:
        """Keep the numbers of every window of a `rate_limit_event`; a session warns once of a window near its end."""
        info = event.get("rate_limit_info")
        windows = info.get("unifiedWindows") if isinstance(info, dict) else None
        for name, data in windows.items() if isinstance(windows, dict) else ():
            use = data.get("utilization") if isinstance(data, dict) else None
            if isinstance(use, bool) or not isinstance(use, (int, float)):
                continue
            resets = data.get("resetsAt")
            resets = resets if isinstance(resets, (int, float)) and not isinstance(resets, bool) else None
            status = str(data.get("status") or "")
            self.windows[name] = Window(float(use), resets, status)
            self.uses.setdefault(name, [float(use)])[1:] = [float(use)]
            if live and status not in ("", "allowed") and (name, status) not in self.warned:
                self.warned.add((name, status))
                state = {"rejected": "is reached", "allowed_warning": f"is {percent(use)}% used and close to its end"}
                self.say(f"Warning: {limit_name(name)} {state.get(status, f'is {percent(use)}% used: {status}')}.")

    def plan_use(self) -> str:
        """The plan use as words: "5-hour 12%, week 31%"; empty without numbers."""
        names = sorted(self.windows, key=window_order)
        return ", ".join(f"{WINDOW_NAMES.get(name, name.replace('_', ' '))} {percent(self.windows[name].use)}%" for name in names)

    def plan_part(self) -> str:
        use = self.plan_use()
        return f" Plan used: {use}." if use else ""

    def keep_rises(self, step: str) -> None:
        """How much the session that ended raised each window: the biggest such rise per kind of step. A drop is 0."""
        rises = self.rises.setdefault(step, {})
        for name, (first, *last) in self.uses.items():
            rises[name] = max(rises.get(name, 0.0), (last or [first])[0] - first, 0.0)

    def headroom(self, step: str, name: str) -> float:
        """The biggest rise of one session of this kind; a kind with no session yet takes that of any kind."""
        if step in self.rises:
            return self.rises[step].get(name, 0.0)
        return max((rises.get(name, 0.0) for rises in self.rises.values()), default=0.0)

    def check(self, step: str) -> tuple[str, str] | None:
        """Before a session: ("stop", why) or ("wait", why) when a plan limit holds; None when the session may start."""
        for name in sorted(self.windows, key=window_order):
            window = self.windows[name]
            if name == FIVE_HOUR:
                continue
            use, head = window.use * 100, self.headroom(step, name) * 100
            if window.status == "rejected":
                return "stop", f"{limit_name(name)} is reached"
            if use >= self.week_line:
                return "stop", f"{limit_name(name)} is {percent(window.use)}% used, at or above your line of {self.week_line}%"
            if use + head >= self.week_line:
                return "stop", (
                    f"{limit_name(name)} is {percent(window.use)}% used, and the next {step_word(step)} would likely"
                    f" bring it to your line of {self.week_line}%"
                )
        five = self.windows.get(FIVE_HOUR)
        if five is None:
            return None
        use, head = five.use * 100, self.headroom(step, FIVE_HOUR) * 100
        if five.status == "rejected":
            why = "the 5-hour limit is reached"
        elif use >= FIVE_HOUR_LINE:
            why = f"the 5-hour limit is {percent(five.use)}% used"
        elif use + head >= 100:
            why = f"the 5-hour limit is {percent(five.use)}% used, and the next {step_word(step)} would likely reach it"
        else:
            return None
        if self.until == "5h":
            return "stop", why
        if five.resets is None:
            return "stop", f"{why}, and its reset time is unknown"
        return "wait", why

    def wait(self, why: str) -> None:
        """Sleep until the reset of the 5-hour limit plus one minute, in steps of one minute; then forget its use."""
        end = self.windows[FIVE_HOUR].resets + 60
        self.say(f"{why[0].upper()}{why[1:]}. The run waits for its reset at {hour(end - 60)}.")
        while clock() < end:
            sleep(min(60, end - clock()))
        self.windows.pop(FIVE_HOUR)
        self.say("The 5-hour limit is reset. The run goes on.")

    def take(self, line: str) -> None:
        """One line of a session's stream: a `PROGRESS:` line of its own text prints at once; its result, its id
        and its largest context size are kept."""
        try:
            event = json.loads(line)
        except ValueError:
            event = None
        if not isinstance(event, dict):
            if line.strip():
                self.other.append(line.strip())
            return
        if not self.session_id and isinstance(event.get("session_id"), str):
            self.session_id = event["session_id"]
        if event.get("type") == "result":
            self.result = event
        elif event.get("type") == "rate_limit_event":
            self.limits(event, live=True)
        elif event.get("type") == "assistant" and not event.get("parent_tool_use_id"):  # a helper's text has one
            size = context_line.size_of(event)
            if size is not None:
                self.context = max(self.context or 0, size)
            message = event.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") == "text":
                    for text in str(block.get("text") or "").split("\n"):
                        text = text.strip()
                        if text.startswith(PROGRESS) and text[len(PROGRESS) :].strip():
                            self.say(text[len(PROGRESS) :].strip())

    def probe(self) -> None:
        """One tiny session on haiku before session 1: its `rate_limit_event` lines bring the first plan numbers."""

        def take(line: str) -> None:
            try:
                event = json.loads(line)
            except ValueError:
                return
            if isinstance(event, dict) and event.get("type") == "rate_limit_event":
                self.limits(event, live=False)
            elif isinstance(event, dict) and event.get("type") == "result":
                self.units += units(event)

        env = dict(os.environ)
        env.pop(judge.KEY_VAR, None)
        env.pop(judge.COST_LOG_VAR, None)
        try:
            start_session([self.claude, *PROBE], env, PROBE_MINUTES, take)
        except (TimeoutError, OSError):
            pass  # no numbers, or the few that came before it ended
        self.uses = {}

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

    def announce(self, number: int, step: str, entry: str, before: State) -> None:
        """The session's start line, then its work in full."""
        minutes = MINUTES[step]
        limit = f"up to {plural(minutes, 'minute')}" if minutes else "no time limit"
        new = fresh(before.entries)[:TRIAGE_ENTRIES]
        words = {
            "build": f"build of {plural(len(before.items), 'open item')}",
            "triage": f"triage of {plural(len(new), 'new queue entry', 'new queue entries')}",
            "design": "design of one queue entry",
            "phase": "phase session",
        }[step]
        more = ""
        if step == "build":
            first = next(item for item in before.items if item.text not in self.blocked)
            parts = (part for heading, part in before.parts.items() if part and move_done.names(heading, first.head))
            done = next(parts, 0)
            more = f" It continues the item after part {done}." if done else ""
        self.say(f"Session {number} started: {words}. Effort {self.efforts[step]}, {limit}.{more}")
        if step == "build":
            self.say(f"First in line: {first.text}")
        elif step == "triage":
            for count, text in enumerate(new, 1):
                self.say(f"Entry {count}: {text}")
        elif step == "design":
            self.say(f"Entry: {entry}")
        else:
            self.say("It designs the next phase of PLAN.md.")

    def finish(
        self, number: int, step: str, began: float, outcome: str, before: State, result: dict | None = None
    ) -> None:
        """Print a session's end sentence with the plan use, add its units and rises, keep what the session changed."""
        if result is not None:
            self.units += units(result)
        self.keep_rises(step)
        line = sentence(f"Session {number} finished after {duration(clock() - began)}: {outcome}") + self.plan_part()
        self.say(line)
        self.done.append((line, changes(before, read_state())))
        if step == "build":
            self.check_hook(number)

    def context_size(self) -> int | None:
        """The session's largest context: from its stream; without usage there, from its log, as the hook reads it."""
        return self.context if self.context is not None else log_context(self.session_id)

    def check_hook(self, number: int) -> None:
        """After a build: a line for the owner when its context passed the line, but the hook left no marker file
        for its session id."""
        if not self.session_id.replace("-", "").isalnum():
            return
        size = self.context_size()
        if size is None or size < context_line.line():
            return
        if not os.path.exists(os.path.join(context_line.marker_dir(), self.session_id)):
            self.waits.append((f"Session {number} passed the context line, but the hook did not fire.", []))

    def part(self, before: State, after: State) -> tuple[str, int] | str:
        """The four checks of a build that ended with PART DONE: the section and the part it wrote, or why not."""
        if after.head == before.head:
            return "it made no commit"
        size, line = self.context_size(), context_line.line()
        if size is None:
            return "its context size is unknown: neither its stream nor its session log gives one"
        if size < line:
            return f"its context stayed under the line: at most {size:,} of {line:,} tokens"
        files = git("diff", "--name-only", before.head, "HEAD")
        if files is None:
            return "git could not list the files that its commits changed"
        if not [name for name in files.split("\n") if name.strip() and name not in (HANDOVER, "TODO.md")]:
            return f"its commits changed no file besides {HANDOVER} and TODO.md"
        return new_part(before, after)

    def session(self, number: int, step: str, entry: str) -> str:
        """Run one session and report it: "ok", "failed", "waits", "no progress" or "unchanged"."""
        before = read_state()
        self.announce(number, step, entry, before)
        env = dict(os.environ)
        env.pop(judge.COST_LOG_VAR, None)
        if step == "build":
            env.pop(judge.KEY_VAR, None)  # the key is Jev's, and a project must not spend from it
        else:
            env[judge.COST_LOG_VAR] = str(self.jev)  # judge.py adds a line per answer of Jev
        command = session_command(self.claude, self.prompt(step, entry, before.entries), self.efforts[step])
        self.result, self.other, self.uses, self.warned = None, [], {}, set()
        self.session_id, self.context = "", None
        began = clock()
        try:
            code, err = start_session(command, env, MINUTES[step], self.take)
        except TimeoutError:
            tracked, untracked = split_status(git(*STATUS) or "")
            left = f". Files with changes: {', '.join(tracked + untracked)}" if tracked or untracked else ""
            why = f"it ran over its time limit of {plural(MINUTES[step], 'minute')}{left}"
            self.finish(number, step, began, why, before)
            return "failed"
        except OSError as problem:
            self.finish(number, step, began, f"it could not start: {problem}", before)
            return "failed"
        except KeyboardInterrupt:
            self.keep_rises(step)
            line = f"Session {number} stopped by Ctrl+C after {duration(clock() - began)}.{self.plan_part()}"
            self.say(line)
            self.done.append((line, changes(before, read_state())))
            raise

        result = self.result
        if result is None or code or result.get("is_error"):
            said = "" if result is None else str(result.get("result") or "")
            words = judge.collapse(said or err or " ".join(self.other))[:RESULT_CHARACTERS]
            why = (
                "it ended without a result" if result is None
                else f"it failed with exit code {code}" if code
                else "it failed with an error"
            )  # fmt: skip
            self.finish(number, step, began, f"{why}: {words}" if words else why, before, result)
            return "failed"
        status = git(*STATUS)
        tracked, untracked = split_status(status or "")
        new = sorted(set(untracked) - self.untracked)
        if status is None or tracked:
            why = "it left uncommitted changes in " + ", ".join(tracked or ["files"])
            self.finish(number, step, began, why, before, result)
            return "failed"
        if new:
            self.finish(number, step, began, f"it left new untracked files: {', '.join(new)}", before, result)
            return "failed"

        after = read_state()
        reply = reply_lines(result)
        report = next((line for line in reversed(reply) if line.startswith(AUTO_DESIGN)), "")
        said = report[len(AUTO_DESIGN) :].strip()  # its sentence: "decided D70: ..." and the like
        verdict, word = "ok", ""
        if step == "build":
            closed = len(before.items) - len(after.items)
            if reply and reply[-1] == WAITS:
                outcome, verdict = "it waits for you", "waits"
                self.waits.append((f"Build in session {number} waits for you. Its reply:", reply[:-1]))
            elif closed > 0:
                outcome = f"{plural(closed, 'item')} closed"
            elif reply and reply[-1] == PART_DONE:
                part = self.part(before, after)
                if isinstance(part, str):
                    outcome, verdict = f"it ended with {PART_DONE}, but {part}", "failed"
                else:
                    outcome = f"part {part[1]} of {part[0]} done"
            else:
                outcome, verdict = "no item closed", "no progress"
        elif step == "triage":
            handled = len(fresh(before.entries)) - len(fresh(after.entries))
            if handled > 0:
                outcome = f"{plural(handled, 'entry', 'entries')} handled"
            else:
                outcome, verdict = "no entry handled", "no progress"
        elif step == "design":
            mine = unmarked(entry)
            now = next((other for other in after.entries if unmarked(other).startswith(mine)), None)
            if now is None:
                word = "parked" if said.startswith("parked") else "decided"
            elif "[draft]" in marks(now):
                word = "draft"
            else:
                word, verdict = "the entry is unchanged", "unchanged"
                self.skipped.add(mine)
            outcome = said if verdict == "ok" and said.split(" ")[0] == word else f"{word}. {said}" if said else word
        else:
            if (said.split() or [""])[0].rstrip(":") in PHASE_WORDS:
                outcome = said
                self.waits.append((f"Phase session {number}: {said}", []))
            else:
                outcome, verdict = "it gave no AUTO DESIGN line at the end of its reply", "failed"
        self.finish(number, step, began, outcome, before, result)
        if verdict == "waits":
            self.blocked = {item.text for item in after.items}
            self.handover = [unmarked(entry) for entry in new_entries(before, after)]
        elif self.blocked:
            old = {item.text for item in before.items}
            mine = unmarked(entry)
            if any(item.text not in old for item in after.items) or (
                word == "decided" and any(mine.startswith(text) or text.startswith(mine) for text in self.handover)
            ):
                self.blocked, self.handover = set(), []
        return verdict

    def sessions(self) -> tuple[int, str]:
        """Sessions in turn until a stop rule holds: the exit code, and why the run stopped."""
        unchanged = 0  # design sessions in a row that left their entries as they were
        while True:
            todo = judge.read_text("TODO.md")
            step, entry = choose_step(todo, self.skipped, draft_files(), self.blocked)
            if step == "end":
                return 0, entry
            why = self.too_long(todo) if step == "build" else None
            if why:
                return 0, why
            held = self.check(step)
            if held and held[0] == "wait":
                self.wait(held[1])
                continue
            if held:
                return 0, held[1]
            number = len(self.done) + 1
            verdict = self.session(number, step, entry)
            if verdict == "failed":
                return 1, f"session {number} failed"
            unchanged = unchanged + 1 if verdict == "unchanged" else 0
            if verdict == "no progress" or unchanged == 2:
                return 1, "no progress"
            if step == "phase":
                return 0, "a phase session ran"
            if len(self.done) == self.limit:
                self.next = self.next_step()
                return 0, f"it started {plural(self.limit, 'session')}, the most you allowed"

    def too_long(self, todo: str) -> str | None:
        """Before a build: why an item at part PART_LIMIT or more stops the run, and its line for the owner; None
        while no such item is open."""
        found = long_item(todo, self.blocked)
        if found is None:
            return None
        heading, part = found
        line = (
            f"The item {heading} is still open after {part} parts. {HANDOVER} tells what is done."
            " Split it in brainstorming, or build it by hand with /goal."
        )
        self.waits.append((line, []))
        return f"an item is still open after {part} parts"

    def next_step(self) -> str:
        """The step that the run would take now, as a sentence, with its work in full."""
        todo = judge.read_text("TODO.md")
        step, entry = choose_step(todo, self.skipped, draft_files(), self.blocked)
        why = self.too_long(todo) if step == "build" else None
        if step == "end" or why:
            return f"Nothing is left for a next step: {why or entry}."
        if step == "build":
            items = open_items(todo)
            first = next(item.text for item in items if item.text not in self.blocked)
            step = f"a build of {plural(len(items), 'open item')}. First in line: {first}"
        elif step == "triage":
            new = len(fresh(judge.read_marked_entries(todo)))
            step = f"a triage of {plural(new, 'new queue entry', 'new queue entries')}"
        elif step == "design":
            step = f"the design of this entry: {entry}"
        else:
            step = "a phase session: it designs the next phase of PLAN.md"
        return sentence(f"The next step would be {step}")

    def waiting(self) -> list[tuple[str, list[str]]]:
        """What the owner must look at: the drafts and the HANDOVER.md sections of no open item on disk, then what the
        sessions of this run left."""
        found: list[tuple[str, list[str]]] = []
        named: set[str] = set()
        todo = judge.read_text("TODO.md")
        for entry in judge.read_marked_entries(todo):
            if "[draft]" in marks(entry):
                file = DRAFT_FILE.search(entry)
                named.update(file.groups() if file else ())
                found.append((f"A draft: {entry}", []))
        found += [(f"A phase draft: {path}", []) for path in draft_files() if path not in named]
        found += [(f"{HANDOVER} holds a section for no open item: {heading}.", []) for heading in orphans(todo)]
        return found + self.waits

    def jev_line(self) -> str:
        """Jev's checks of this run and their cost, from the file that judge.py wrote; the file goes. Empty without one."""
        try:
            lines = self.jev.read_bytes().decode("ascii", "replace").split("\n")
        except OSError:
            return ""
        try:
            self.jev.unlink()
        except OSError:
            pass
        costs: list[float | None] = []
        for line in filter(str.strip, lines):
            try:
                cost = json.loads(line).get("cost")
            except (ValueError, AttributeError):
                cost = None
            costs.append(cost if isinstance(cost, (int, float)) and not isinstance(cost, bool) else None)
        if not costs:
            return ""
        checks = plural(len(costs), "check")
        if None in costs:
            return f"Jev on OpenRouter: {checks}, cost not reported."
        total = sum(costs)
        money = "less than $0.01" if 0 < total < 0.01 else f"${total:.2f}"
        return f"Jev on OpenRouter: {money} for {checks}."

    def start_lines(self) -> None:
        """The project, the mode and the week line, the cap if any, both efforts, then the plan use from the probe."""
        line = f"{self.week_line}%"
        if self.until == "week":
            mode = f"It runs until the weekly limit reaches {line}, and it waits for each reset of the 5-hour limit."
        else:
            mode = f"It stops at the 5-hour limit, or when the weekly limit reaches {line}."
        cap = f" It starts at most {plural(self.limit, 'session')}." if self.limit else ""
        self.say(f"Run started in {Path.cwd().name}. {mode}{cap}")
        self.say(f"Builds use effort {self.efforts['build']}. Brainstorming sessions use effort {self.efforts['design']}.")
        use = self.plan_use()
        self.say(f"Plan used now: {use}." if use else "Plan used now: unknown. The start probe found no plan numbers.")

    def loop(self) -> int:
        """The whole run: the start lines, the sessions, then the report's end and the summary. The exit code."""
        self.start_lines()
        try:
            code, reason = self.sessions()
        except KeyboardInterrupt:
            code, reason = 1, "you pressed Ctrl+C"
        self.say(f"Run stopped: {reason}.")
        if self.next:
            self.say(self.next)
        self.say(
            f"Total: {plural(len(self.done), 'session')} in {duration(clock() - self.began)}."
            f" Tokens: {self.units:,} units, a weighted count of tokens.{self.plan_part()}"
        )
        jev = self.jev_line()
        if jev:
            self.say(jev)
        waiting = self.waiting()
        self.say("Waits for you:" if waiting else "Nothing waits for you.")
        for head, lines in waiting:
            self.say(f"- {head}", hang="  ")
            for line in lines:
                self.say(line, indent="    ", hang="  ")
        self.say("What the run did:" if self.done else "What the run did: no session ran.")
        for line, changed in self.done:
            self.say(line)
            for change in changed:
                self.say(f"- {change}", hang="  ")
        last = git("rev-parse", "--short", "HEAD") or ""
        if last and last != self.first:
            self.say(f"Its commits: git log {self.first}..{last}" if self.first else f"Its commits: git log {last}")
        else:
            self.say("No commit in this run.")
        if self.unsaved:
            self.say(f"The report could not be saved in {self.report}: {self.unsaved}")
        else:
            self.say(f"The report is saved in {self.report}")
        return code


def name_report() -> tuple[Path, Path]:
    """The report file of a run, and its Jev log beside it: a name that no file of another run has."""
    name = f"{Path.cwd().name}-{stamp()}"
    path, number = REPORTS / f"{name}.txt", 1
    while path.exists() or path.with_suffix(".jev").exists():  # another run of this minute: its files stay
        number += 1
        path = REPORTS / f"{name}-{number}.txt"
    return path, path.with_suffix(".jev")


def given(text: str | None, name: str) -> str | None:
    """A pass line or a review line as the owner gave it, with a point; BadInput when it is no such line."""
    if text is None:
        return None
    judge.parse_line(text, name, 0)
    return text.replace(",", ".")


def effort(text: str, option: str) -> str:
    """An effort level as the owner gave it; BadInput when it is no such level."""
    if text not in EFFORTS:
        raise judge.BadInput(f"bad {option}: {text} (use {', '.join(EFFORTS)})")
    return text


def start(args: argparse.Namespace) -> Run:
    """The start checks, then a run that has started no session. BadInput names the first problem in one line."""
    limit = None
    if args.sessions is not None:
        if not (args.sessions.isascii() and args.sessions.isdigit() and int(args.sessions) >= 1):
            raise judge.BadInput(f"bad number of sessions: {args.sessions}")
        limit = int(args.sessions)
    if args.until not in UNTIL:
        raise judge.BadInput(f"bad --until: {args.until} (use week or 5h)")
    line = args.week_line
    if not (line.isascii() and line.isdigit() and 1 <= int(line) <= 100):
        raise judge.BadInput(f"bad --week-line: {line} (use a whole number from 1 to 100)")
    brainstorming, build = effort(args.b_effort, "--b-effort"), effort(args.g_effort, "--g-effort")
    efforts = {"build": build, "triage": brainstorming, "design": brainstorming, "phase": brainstorming}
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
    return Run(limit, args.until, int(line), efforts, pass_line, review_line, claude, goal, untracked)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run triage, build, design and phase sessions in turn, each new and headless, until a plan limit."
    )
    parser.add_argument(
        "sessions",
        nargs="?",
        help="the most sessions this run may start (default: no cap; then the run needs the plan numbers)",
    )
    parser.add_argument(
        "--until",
        default="week",
        metavar="week|5h",
        help="near the 5-hour limit: wait for its reset and go on (week), or stop (5h) (default: week)",
    )
    parser.add_argument(
        "--week-line",
        default=str(WEEK_LINE),
        metavar="N",
        help="stop before a session that would likely bring the weekly use to N%% or more: 1 to 100"
        f" (default: {WEEK_LINE})",
    )
    levels = ", ".join(EFFORTS)
    parser.add_argument(
        "--b-effort",
        default=B_EFFORT,
        metavar="LEVEL",
        help=f"the effort of triage, design and phase sessions: {levels} (default: {B_EFFORT})",
    )
    parser.add_argument(
        "--g-effort", default=G_EFFORT, metavar="LEVEL", help=f"the effort of builds: {levels} (default: {G_EFFORT})"
    )
    parser.add_argument(
        "--pass",
        dest="pass_line",
        metavar="LINE",
        help=f"the pass line of an auto triage (default: {judge.DEFAULT_PASS}, the one of judge.py)",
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
    try:
        run.probe()
    except KeyboardInterrupt:
        print("stopped by Ctrl+C before the first session", file=sys.stderr)
        return 1
    if not run.windows and run.limit is None:
        print(NO_PLAN, file=sys.stderr)
        return 2
    try:
        REPORTS.mkdir(parents=True, exist_ok=True)
        run.report.write_bytes(b"")  # the file is there from the start, so another run of this minute takes another name
    except OSError as problem:
        run.unsaved = problem.strerror or str(problem)
    keep_awake(True)
    try:
        return run.loop()
    finally:
        keep_awake(False)


if __name__ == "__main__":
    sys.exit(main())
