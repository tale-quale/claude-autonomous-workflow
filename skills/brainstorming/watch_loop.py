"""Shows live, in a second terminal, what a running auto_loop.py does. It reads files only, and uses no tokens.

    python ~/.claude/skills/brainstorming/watch_loop.py [project]

The project is the name of the current folder, or the argument. Ctrl+C closes the viewer, never the loop.
Design: docs/epics/loop-viewer.md.
"""

import argparse
import json
import re
import shutil
import sys
import textwrap
import time
from datetime import datetime
from pathlib import Path

REPORTS = Path.home() / ".claude" / "auto-loop-reports"
PROJECTS = Path.home() / ".claude" / "projects"

FIRST = re.compile(r"(\d\d:\d\d) \|  (.*)")  # a report line that starts a sentence
MORE = "      |  "  # the start of a report line that goes on with the sentence above
STARTED = re.compile(r"Session (\d+) started: (\w+) of ")
SESSION_ID = re.compile(r"Session (\d+) id: ([\w-]+)")
PART_ENDED = re.compile(r"Session (\d+) (?:finished after |was cut |stopped by Ctrl\+C)")
GOES_ON = re.compile(r"Session (\d+) goes on ")  # after a reset or an answer; a kept id is not printed again
PROCESS = re.compile(r"Process id: (\d+)\.")
PLAN = re.compile(r"Plan used(?: now)?: ([^.]*)\.")
STOPPED = "Run stopped: "
REPORT_ENDS = ("The report is saved in ", "The report could not be saved in ")
WARNING = re.compile(
    r"Warning:|Run stopped:|Waits for you:"
    r"|Session \d+ (?:was cut|stopped by Ctrl\+C|asks:)"
    # the outcomes with which auto_loop.py ends a session as failed
    r"|Session \d+ finished after [^:]*: (?:it failed|it ran over|it ended without|it left |it asked for its review twice"
    r"|its session id is unknown|its reset time |a session may be cut |the [^:.]* limit is )"
)
COMMITTED = re.compile(r"\[.+ [0-9a-f]{7,40}\] (.+)")  # git's line `[<branch> <hash>] <subject>`
ESCAPES = re.compile(r"\x1b(?:\[[0-?]*[ -/]*[@-~]|\][^\x07\x1b]*(?:\x07|\x1b\\)?)|[\x00-\x08\x0b-\x1f\x7f-\x9f]")

PROGRESS = "PROGRESS:"  # the report shows these lines of the worker
WAITS = "AWAITING USER DECISION"
SHELLS = ("Bash", "PowerShell")
LABELS = ("description", "file_path", "pattern", "skill", "command", "prompt")
ERROR_CHARACTERS = 200
NO_FILE_SECONDS = 60  # without a transcript, until the viewer says so
BLIND_LINES = 20  # of a transcript, none of them understood, until the viewer says so
END_SECONDS = 5  # without a new line after the report's end line, until the run counts as ended

BAR = "|"
TIME_WIDTH = 8  # of `HH:MM:SS`
TEXT, TOOL = 2, 4  # how far the worker's text and a tool call are moved in


def clean(text: str) -> str:
    """A text without terminal codes and control characters; line ends and tabs stay."""
    return ESCAPES.sub("", text.replace("\r\n", "\n"))


def one_row(text: str) -> str:
    return " ".join(clean(text).split())


def cut(text: str, width: int) -> str:
    return text if len(text) <= width else text[: max(width - 1, 0)] + "…"


def is_warning(sentence: str) -> bool:
    """Whether a report sentence is a warning."""
    return WARNING.match(sentence) is not None


def newest_report(project: str) -> Path | None:
    """The project's newest report: by the stamp in its name, then by its number."""
    name = re.compile(re.escape(project) + r"-(\d{8}-\d{4})(?:-(\d+))?\.txt")
    try:
        found = [(match[1], int(match[2] or 1), path) for path in REPORTS.iterdir() if (match := name.fullmatch(path.name))]
    except OSError:
        return None
    return max(found)[2] if found else None


def find_transcript(session: str) -> Path | None:
    try:
        return next(PROJECTS.glob(f"*/{session}.jsonl"), None)
    except OSError:
        return None


class Tail:
    """The new whole lines of a growing file. A last line without its line end stays for the next read."""

    def __init__(self, path: Path):
        self.path = path
        self.place = 0

    def read(self) -> list[str]:
        try:
            with open(self.path, "rb") as file:
                file.seek(self.place)
                data = file.read()
        except OSError:
            return []
        data = data[: data.rfind(b"\n") + 1]
        self.place += len(data)
        return [line.decode("utf-8", "replace").rstrip("\r") for line in data.split(b"\n")[:-1]]


class Report:
    """The complete sentences of a report, each as its time and its text."""

    def __init__(self, path: Path):
        self.path = path
        self.tail = Tail(path)
        self.open: tuple[str, str] | None = None  # the newest sentence: a line that goes on with it may still come

    def read(self) -> list[tuple[str, str]]:
        lines = self.tail.read()
        if not lines:  # one quiet read completes the newest sentence
            return self.flush()
        done = []
        for line in lines:
            first = FIRST.match(line)
            if first:
                done += self.flush()
                self.open = (first[1], clean(first[2]))
            else:
                more = one_row(line.removeprefix(MORE))
                self.open = (self.open[0], f"{self.open[1]} {more}") if self.open else ("", more)
        return done

    def flush(self) -> list[tuple[str, str]]:
        done, self.open = [self.open] if self.open else [], None
        return done

    def changed(self) -> float | None:
        """The time of the file's last change."""
        try:
            return self.path.stat().st_mtime
        except OSError:
            return None


def read_line(line: str) -> tuple[dict | None, datetime | None, list]:
    """A transcript line: its JSON object, and its local time and its blocks when the line counts."""
    try:
        data = json.loads(line)
    except (ValueError, RecursionError):
        return None, None, []
    if not isinstance(data, dict):
        return None, None, []
    message = data.get("message")
    blocks = message.get("content") if isinstance(message, dict) else None
    if data.get("type") not in ("assistant", "user") or data.get("isSidechain") is True or not isinstance(blocks, list):
        return data, None, []
    try:
        when = datetime.fromisoformat(data["timestamp"]).astimezone()
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        return data, None, []
    return data, when, [block for block in blocks if isinstance(block, dict)]


def result_text(content) -> str:
    """The text of a tool result: a text, or the texts of a list of blocks."""
    if isinstance(content, list):
        content = "\n".join(
            block["text"] for block in content if isinstance(block, dict) and isinstance(block.get("text"), str)
        )
    return clean(content) if isinstance(content, str) else ""


class Viewer:
    """Follows the newest report of a project and the transcript of the session that runs. `tick` runs once a second."""

    def __init__(self, project: str, out=None, clock=time.time, width=None):
        self.project = project
        self.out = out or (lambda line: print(line, flush=True))
        self.clock = clock
        self.width = width or (lambda: shutil.get_terminal_size().columns)
        self.report: Report | None = None
        self.told = False  # whether the viewer said that it waits for a first run
        self.reset()

    def reset(self) -> None:
        """Forget the last run."""
        self.over = False  # whether `RUN ENDED` is printed
        self.end_line = False  # whether the report has its end line
        self.replay = False  # whether the run had ended when the viewer came: no transcript then
        self.process: int | None = None
        self.plan = self.plan_time = ""
        self.forget_session()

    def forget_session(self) -> None:
        self.session: int | None = None
        self.step = self.entry = ""
        self.live = False  # whether a part of the session runs
        self.warned: set[str] = set()  # the "blind viewer" lines that this session printed
        self.follow("")

    def follow(self, session_id: str) -> None:
        """Take the transcript of this id as the one to read."""
        self.id = session_id
        self.id_time = self.clock()
        self.transcript: Tail | None = None
        self.lines = self.counted = 0  # the whole lines of the transcript, and those of them that count
        self.folder = ""  # the project folder, as the transcript names it first
        self.calls: dict[str, tuple[str, str, str, datetime]] = {}  # by id: tool, label, command, time; no result yet

    # --- what is printed ---

    def line(self, text: str, when: str = "", indent: int = 0) -> None:
        """One text at its level, wrapped to the width: a session's lines have a bar, and further rows keep the indent."""
        bar = f"{BAR} " if self.session is not None else ""
        lead = " " * (len(text) - len(text.lstrip()))
        start = f"{bar}{when:<{TIME_WIDTH}}  {' ' * indent}"
        rows = textwrap.wrap(text, max(self.width() - 1 - len(start), 20), subsequent_indent=lead, break_on_hyphens=False)
        for row in rows or [""]:
            self.out((start + row).rstrip())
            start = f"{bar}{'':<{TIME_WIDTH}}  {' ' * indent}"

    def room(self, indent: int) -> int:
        """The characters of one row of a session after its bar, its time and this indent."""
        return max(self.width() - 1 - len(BAR) - 1 - TIME_WIDTH - 2 - indent, 20)

    def notice(self, text: str) -> None:
        """A line of the viewer itself."""
        self.line(text, datetime.fromtimestamp(self.clock()).strftime("%H:%M"))

    # --- the report ---

    def tick(self) -> None:
        """One look at the files: a newer report, then the transcript, then the report."""
        newest = newest_report(self.project)
        if newest and (self.report is None or newest != self.report.path):
            self.open(newest)
        elif self.report is None:
            if not self.told:
                self.told = True
                self.out(f"Waiting for a run of {self.project}.")
        elif not self.over:
            self.read_transcript()
            for when, text in self.report.read():
                self.sentence(when, text)
            self.check_end()

    def open(self, path: Path) -> None:
        """Start with a report: print it from its last session on, or whole when no session started yet."""
        if self.report or self.told:
            if self.report and not self.over:
                self.read_transcript()
                for when, text in self.report.read() + self.report.flush():
                    self.sentence(when, text)
            self.session = None
            self.out("New run")
        self.reset()
        self.report = Report(path)
        said = self.report.read()
        every = said + ([self.report.open] if self.report.open else [])
        self.replay = any(text.startswith(REPORT_ENDS) for _, text in every)
        last = max((place for place, (_, text) in enumerate(every) if STARTED.match(text)), default=0)
        for when, text in said[:last]:
            self.keep(when, text)
        for when, text in said[last:]:
            self.sentence(when, text)
        self.read_transcript()

    def keep(self, when: str, text: str) -> None:
        """Keep the facts that a sentence gives of the run."""
        process, plan = PROCESS.match(text), PLAN.search(text)
        if process:
            self.process = int(process[1])
        if plan:
            self.plan, self.plan_time = plan[1], when
        if text.startswith(REPORT_ENDS):
            self.end_line = True

    def sentence(self, when: str, text: str) -> None:
        """Print a report sentence and do what it says. A session's last text stands above its end sentence."""
        self.keep(when, text)
        started, named = STARTED.match(text), SESSION_ID.match(text)
        ended, goes_on = PART_ENDED.match(text), GOES_ON.match(text)
        if started and int(started[1]) != self.session:
            self.leave_transcript()
            self.forget_session()
            self.session, self.step, self.live = int(started[1]), started[2], True
            self.out(f"== Session {self.session} · {self.step} ==")
        elif text.startswith(STOPPED):
            self.leave_transcript()
            self.forget_session()
        elif ended and int(ended[1]) == self.session:
            self.leave_transcript()
            self.live = False
        elif goes_on and int(goes_on[1]) == self.session:
            self.live, self.id_time = True, self.clock()
        elif named and int(named[1]) == self.session and named[2] != self.id:
            self.leave_transcript()
            self.follow(named[2])
        elif self.session is not None and text.startswith("Entry: "):
            self.entry = text.removeprefix("Entry: ")
        self.line(text, when)

    def check_end(self) -> None:
        """The normal end: the end line is there, and the report is quiet."""
        changed = self.report.changed()
        if self.end_line and not self.report.open and changed is not None and self.clock() - changed >= END_SECONDS:
            self.over, self.session = True, None
            self.out(f"RUN ENDED  {datetime.fromtimestamp(changed):%Y-%m-%d %H:%M}")

    # --- the transcript ---

    def leave_transcript(self) -> None:
        """Read the transcript one last time; the calls that still wait for a result are dropped."""
        self.read_transcript()
        self.calls.clear()

    def read_transcript(self) -> None:
        if not self.live or not self.id or self.replay:
            return
        if self.transcript is None:
            path = find_transcript(self.id)
            if path is None:
                if self.clock() - self.id_time >= NO_FILE_SECONDS:
                    self.warn(f"The viewer finds no transcript for the id {self.id}. It shows only the report.")
                return
            self.transcript = Tail(path)
        for line in self.transcript.read():
            self.lines += 1
            data, when, blocks = read_line(line)
            if data and not self.folder and isinstance(data.get("cwd"), str):
                self.folder = data["cwd"]
            if when is None:
                continue
            self.counted += 1
            for block in blocks:
                self.block(data["type"], block, when)
        if self.lines >= BLIND_LINES and not self.counted:
            self.warn("The viewer understands no line of the transcript. Claude Code may have changed its format.")

    def warn(self, text: str) -> None:
        """Say that the viewer is blind, once per session."""
        kind = text.partition(" the id ")[0]
        if kind not in self.warned:
            self.warned.add(kind)
            self.notice(text)

    def block(self, role: str, block: dict, when: datetime) -> None:
        """Print one block of a message. A block of an unknown type, or without its fields, prints nothing."""
        kind = block.get("type")
        if role == "assistant" and kind == "text" and isinstance(block.get("text"), str):
            self.worker_text(clean(block["text"]), when)
        elif role == "assistant" and kind == "tool_use":
            name, given = block.get("name"), block.get("input")
            if isinstance(name, str) and isinstance(block.get("id"), str) and isinstance(given, dict):
                name, label = one_row(name), self.label(given)
                self.calls[block["id"]] = (name, label, str(given.get("command") or ""), when)
                self.line(cut(f"{name:<7} {label}".rstrip(), self.room(TOOL)), f"{when:%H:%M:%S}", TOOL)
        elif role == "user" and kind == "tool_result" and isinstance(block.get("tool_use_id"), str):
            call = self.calls.pop(block["tool_use_id"], None)
            if call:
                self.result(call, block.get("is_error") is True, result_text(block.get("content")), when)

    def worker_text(self, text: str, when: datetime) -> None:
        said = [line.rstrip() for line in text.split("\n") if not line.strip().startswith(PROGRESS)]
        rows = "\n".join(said).strip("\n").split("\n")
        if any(rows):
            for number, row in enumerate(rows):
                self.line(row, "" if number else f"{when:%H:%M:%S}", TEXT)
        last = next((line for line in reversed(text.split("\n")) if line.strip()), "")
        if WAITS in last:
            self.line("WAITS FOR YOU", f"{when:%H:%M:%S}", TOOL)

    def label(self, given: dict) -> str:
        """What a tool call does, on one row."""
        texts = {key: value for key, value in given.items() if isinstance(value, str) and value.strip()}
        key = next((key for key in LABELS if key in texts), next(iter(texts), None))
        if key is None:
            return ""
        value = texts[key]
        if key == "file_path" and self.folder:
            try:
                value = Path(value).relative_to(self.folder).as_posix()
            except ValueError:
                pass  # a file outside the project
        return one_row(value)

    def result(self, call: tuple[str, str, str, datetime], failed: bool, text: str, when: datetime) -> None:
        """The marks of a call that ended: `FAILED`, or `COMMIT` for each commit that git reports."""
        tool, label, command, _ = call
        if failed:
            head = cut(f"FAILED  {tool}  {label}".rstrip(), self.room(TOOL))
            error = one_row(text)[:ERROR_CHARACTERS]
            self.line(f"{head}: {error}" if error else head, f"{when:%H:%M:%S}", TOOL)
        elif tool in SHELLS and "git commit" in command:
            for line in text.split("\n"):
                commit = COMMITTED.fullmatch(line.strip())
                if commit:
                    self.line(f"COMMIT  {commit[1]}", f"{when:%H:%M:%S}", TOOL)


def main(args: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Shows live what a running auto_loop.py does. It only reads.")
    parser.add_argument("project", nargs="?", default=Path.cwd().name, help="the project's name; else the current folder's")
    project = parser.parse_args(args).project
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    viewer = Viewer(project)
    try:
        while True:
            viewer.tick()
            time.sleep(1)
    except KeyboardInterrupt:
        print("The viewer is closed. It did not touch the loop.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
