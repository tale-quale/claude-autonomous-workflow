"""Shows live, in a second terminal, what a running auto_loop.py does. It reads files only, and uses no tokens.

    python ~/.claude/skills/brainstorming/watch_loop.py [project]

The project is the name of the current folder, or the argument. Ctrl+C closes the viewer, never the loop.
`auto_loop.py --watch` shows the same screen in the loop's own terminal.
Design: docs/epics/loop-viewer.md.
"""

import argparse
import csv
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import textwrap
import time
from datetime import datetime, timedelta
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
NOW = re.compile(r"^## Now[ \t]*$(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)  # the section of a TODO.md
OPEN_ITEM = re.compile(r"^- \[ \] (.*(?:\n[ \t]+\S.*)*)", re.MULTILINE)  # with the lines that go on with it
TITLE = re.compile(r"(?:\[[^\]]*\] )*\*\*(.+?)\*\*")  # after tags such as `[phase 2]`

PROGRESS = "PROGRESS:"  # the report shows these lines of the worker
WAITS = "AWAITING USER DECISION"
SHELLS = ("Bash", "PowerShell")
LABELS = ("description", "file_path", "pattern", "skill", "command", "prompt")
ERROR_CHARACTERS = 200
NO_FILE_SECONDS = 60  # without a transcript, until the viewer says so
BLIND_LINES = 75  # of a transcript, none of them understood, until the viewer says so
END_SECONDS = 5  # without a new line after the report's end line, until the run counts as ended
CHECK_SECONDS = 15  # between two looks at the loop's process
CHECK_LIMIT = 10  # seconds that one such look may take
RUNNING_SECONDS = 120  # without a result, until a tool call is named as still running
REPEAT_SECONDS = 300  # between two such lines without a terminal
STATUS_CHARACTERS = 40  # of an item, an entry or a label in the status line

BAR, COLOUR_BAR = "|", "│"
TIME_WIDTH = 8  # of `HH:MM:SS`
TEXT, TOOL = 2, 4  # how far the worker's text and a tool call are moved in

# ANSI codes. Red, green and yellow belong to the marks alone.
SESSIONS = ("96", "95", "94")  # bright cyan, magenta and blue, in turn by the session's number
GREY, BOLD, WHITE = "90", "1", "97"
ALERT, FAILED, COMMIT, GONE = "1;93", "91", "92", "1;91"
LOOKS = ("Read", "Grep", "Glob")  # their whole line is grey
TOOLS = dict.fromkeys(SHELLS, "1;97")  # the colour of the tool's name
TOOLS |= dict.fromkeys(("Edit", "Write", "NotebookEdit"), "38;5;208")
TOOLS |= dict.fromkeys(("Skill", "Agent"), "38;5;141")


def clean(text: str) -> str:
    """A text without terminal codes and control characters; line ends and tabs stay."""
    return ESCAPES.sub("", text.replace("\r\n", "\n"))


def one_row(text: str) -> str:
    return " ".join(clean(text).split())


def cut(text: str, width: int) -> str:
    return text if len(text) <= width else text[: max(width - 1, 0)] + "…"


def paint(text: str, code: str) -> str:
    return f"\x1b[{code}m{text}\x1b[0m" if text and code else text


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


def likely_item(folder: str) -> str:
    """The title of the first open item under `## Now` in the project's TODO.md: a guess at what a build works on."""
    try:
        section = NOW.search(Path(folder, "TODO.md").read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return ""
    item = OPEN_ITEM.search(section[1]) if section else None
    if not item:
        return ""
    text = one_row(item[1])
    title = TITLE.match(text)
    return title[1] if title else text[:STATUS_CHARACTERS]


def process_there(process: int) -> bool | None:
    """Whether the loop's process is there; None when the check gives no answer."""
    if sys.platform != "win32":
        try:
            os.kill(process, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            return True
        except (OSError, OverflowError):
            return None
        return True
    command = ["tasklist", "/FI", f"PID eq {process}", "/FO", "CSV", "/NH"]
    try:
        done = subprocess.run(command, capture_output=True, timeout=CHECK_LIMIT)
    except (OSError, subprocess.SubprocessError):
        return None
    if done.returncode or not done.stdout.strip():
        return None
    rows = csv.reader(done.stdout.decode("utf-8", "replace").splitlines())
    return any(len(row) > 1 and row[1] == str(process) and row[0].lower().startswith("python") for row in rows)


def turn_on_ansi(stream) -> bool:
    """Whether the output is a terminal that understands ANSI codes; the Windows console must be told to."""
    if not stream.isatty():
        return False
    if sys.platform != "win32":
        return True
    try:
        kernel = ctypes.WinDLL("kernel32")
        kernel.GetStdHandle.restype = ctypes.c_void_p
        output, mode = ctypes.c_void_p(kernel.GetStdHandle(-11)), ctypes.c_ulong()
        return bool(kernel.GetConsoleMode(output, ctypes.byref(mode)) and kernel.SetConsoleMode(output, mode.value | 4))
    except (OSError, AttributeError):
        return False


def terminal_width() -> int:
    return shutil.get_terminal_size().columns


class Screen:
    """A terminal with a status line in its last row."""

    CLEAR = "\r\x1b[0m\x1b[2K"

    def __init__(self, stream, width=terminal_width):
        self.stream = stream
        self.width = width
        self.text = self.code = ""

    def line(self, text: str) -> None:
        """Print a normal line above the status line."""
        self.stream.write(f"{self.CLEAR}{text}\n{self.drawn()}")
        self.stream.flush()

    def status(self, text: str, code: str = "") -> None:
        self.text, self.code = text, code
        self.stream.write(self.CLEAR + self.drawn())
        self.stream.flush()

    def drawn(self) -> str:
        """The status line, cut to the width. Line wrap is off for it: some characters are two columns wide."""
        text = paint(cut(self.text, self.width() - 1), self.code)
        return f"\x1b[?7l{text}\x1b[?7h" if text else ""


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
    """Follows the newest report of a project and the transcript of the session that runs. `tick` runs once a second.

    `status` draws the status line. Without it the output is no terminal: no status line and no colours.
    With `path` it follows only that report, and the loop that writes the report calls it: no `RUN ENDED`."""

    def __init__(
        self,
        project: str,
        out=None,
        clock=time.time,
        width=terminal_width,
        status=None,
        there=process_there,
        path: Path | None = None,
    ):
        self.project = project
        self.path = path
        self.out = out or (lambda line: print(line, flush=True))
        self.clock = clock
        self.width = width
        self.status = status
        self.there = there
        self.report: Report | None = None
        self.told = False  # whether the viewer said that it waits for a first run
        self.reset()

    def reset(self) -> None:
        """Forget the last run."""
        self.over = False  # whether `RUN ENDED` or `LOOP PROCESS IS GONE` is printed
        self.end_line = False  # whether the report has its end line
        self.replay = False  # whether the run had ended when the viewer came: no transcript then
        self.process: int | None = None
        self.checked = float("-inf")  # the time of the last look at the process
        self.missing = 0  # how many looks in a row did not find it
        self.heard = 0.0  # the time of the newest transcript line that counted
        self.plan = self.plan_time = ""
        self.forget_session()

    def forget_session(self) -> None:
        self.session: int | None = None
        self.step = self.entry = ""
        self.start = ""  # the time of the session's start sentence
        self.first: datetime | None = None  # the first time in its transcript
        self.item: str | None = None  # what a build likely works on; None until TODO.md was read
        self.named = float("-inf")  # the time of the last `still running` line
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

    def paint(self, text: str, code: str) -> str:
        return paint(text, code) if self.status else text

    def colour(self) -> str:
        """The colour of the session."""
        return SESSIONS[(self.session - 1) % len(SESSIONS)] if self.session is not None else ""

    def line(self, text: str, when: str = "", indent: int = 0, code: str = "", word: str = "") -> None:
        """One text at its level, wrapped to the width: a session's lines have a bar, and further rows keep the indent.

        The colour is that of the text, or only of the word at its start."""
        bar = "" if self.session is None else self.paint(COLOUR_BAR if self.status else BAR, self.colour()) + " "
        lead = " " * (len(text) - len(text.lstrip()))
        room = self.width() - 1 - (2 if bar else 0) - TIME_WIDTH - 2 - indent
        for row in textwrap.wrap(text, max(room, 20), subsequent_indent=lead, break_on_hyphens=False) or [""]:
            start = f"{bar}{self.paint(when, GREY)}{' ' * (TIME_WIDTH - len(when) + 2 + indent)}"
            if word:
                row = self.paint(row[: len(word)], code) + row[len(word) :]
            else:
                row = self.paint(row, code)
            self.out((start + row).rstrip())
            when = word = ""

    def header(self) -> None:
        """The line that opens a session."""
        name = f"Session {self.session} · {self.step}"
        if self.status:
            self.out(paint(f"━━ {name} ".ljust(self.width() - 1, "━"), self.colour()))
        else:
            self.out(f"== {name} ==")

    def room(self, indent: int) -> int:
        """The characters of one row of a session after its bar, its time and this indent."""
        return max(self.width() - 1 - len(BAR) - 1 - TIME_WIDTH - 2 - indent, 20)

    def notice(self, text: str) -> None:
        """A line of the viewer itself."""
        self.line(text, datetime.fromtimestamp(self.clock()).strftime("%H:%M"), code=ALERT)

    # --- the status line ---

    def draw(self) -> None:
        """Draw the status line; without a terminal, say from time to time which tool call still runs."""
        if self.status:
            shown = self.report is not None and not self.over
            self.status(self.status_line() if shown else "", self.colour())
            return
        running = self.still_running()
        if not running:
            self.named = float("-inf")
        elif self.clock() - self.named >= REPEAT_SECONDS:
            self.named = self.clock()
            self.line(running, datetime.fromtimestamp(self.clock()).strftime("%H:%M"))

    def status_line(self) -> str:
        parts = ["between sessions"]
        if self.live:
            parts = [f"Session {self.session}", self.step]
            if self.step == "build" and self.item:
                parts.append(f"likely: {self.item}")
            elif self.step == "design" and self.entry:
                parts.append(self.entry[:STATUS_CHARACTERS])
            begun = self.begun()
            if begun is not None:
                parts.append(f"{max(int(self.clock() - begun), 0) // 60} min")
        quiet = max(int(self.clock() - max(self.heard, self.report.changed() or 0)), 0)
        parts.append(f"quiet {quiet // 60}:{quiet % 60:02}")
        if self.plan:
            parts.append(f"plan: {self.plan} ({self.plan_time})")
        return " · ".join(filter(None, [*parts, self.still_running()]))

    def begun(self) -> float | None:
        """When the session began: by its transcript, else by the time of its start sentence, today or yesterday."""
        if self.first:
            return self.first.timestamp()
        if not self.start:
            return None
        now = datetime.fromtimestamp(self.clock())
        hour, minute = map(int, self.start.split(":"))
        begun = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        return (begun if begun <= now else begun - timedelta(days=1)).timestamp()

    def still_running(self) -> str:
        """The newest tool call that has had no result for a long time."""
        late = [call for call in self.calls.values() if self.clock() - call[3].timestamp() > RUNNING_SECONDS]
        if not late:
            return ""
        tool, label, _, when = max(late, key=lambda call: call[3])
        minutes = int(self.clock() - when.timestamp()) // 60
        return f"still running: {cut(label or tool, STATUS_CHARACTERS)}, {minutes} min"

    # --- the report ---

    def tick(self) -> None:
        self.look()
        self.draw()

    def show(self) -> None:
        """One look that prints the newest sentence too: the loop calls it after it wrote the sentence whole."""
        self.look()
        if self.report:
            for when, text in self.report.flush():
                self.sentence(when, text)
        self.draw()

    def clear(self) -> None:
        """Take the status line away until the next call."""
        if self.status:
            self.status("")

    def look(self) -> None:
        """One look at the files: a newer report, then the transcript, then the report."""
        newest = self.path or newest_report(self.project)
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
            self.start = when
            self.header()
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
        self.line(text, when, code=ALERT if is_warning(text) else BOLD)

    def check_end(self) -> None:
        """The normal end: the end line is there, and the report is quiet. Without an end line, the process is asked."""
        if not self.end_line or self.path:
            self.check_process()
            return
        changed = self.report.changed()
        if not self.report.open and changed is not None and self.clock() - changed >= END_SECONDS:
            self.over, self.session = True, None
            self.out(self.paint(f"RUN ENDED  {datetime.fromtimestamp(changed):%Y-%m-%d %H:%M}", BOLD))

    def check_process(self) -> None:
        """The loop died when two looks in a row do not find its process, and a last read brings no end line."""
        if self.process is None or self.clock() - self.checked < CHECK_SECONDS:
            return
        self.checked = self.clock()
        self.missing = self.missing + 1 if self.there(self.process) is False else 0
        if self.missing < 2:
            return
        self.read_transcript()
        for when, text in self.report.read() + self.report.flush():
            self.sentence(when, text)
        if not self.end_line:
            self.over, self.session = True, None
            self.out(self.paint(f"LOOP PROCESS IS GONE  The run died. Its report: {self.report.path}", GONE))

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
                if self.item is None and self.step == "build":
                    self.item = likely_item(self.folder)
            if when is None:
                continue
            self.counted += 1
            self.first = self.first or when
            self.heard = max(self.heard, when.timestamp())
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
                said = cut(f"{name:<7} {label}".rstrip(), self.room(TOOL))
                looks = name in LOOKS
                self.line(said, f"{when:%H:%M:%S}", TOOL, GREY if looks else TOOLS.get(name, ""), "" if looks else name)
        elif role == "user" and kind == "tool_result" and isinstance(block.get("tool_use_id"), str):
            call = self.calls.pop(block["tool_use_id"], None)
            if call:
                self.result(call, block.get("is_error") is True, result_text(block.get("content")), when)

    def worker_text(self, text: str, when: datetime) -> None:
        said = [line.rstrip() for line in text.split("\n") if not line.strip().startswith(PROGRESS)]
        rows = "\n".join(said).strip("\n").split("\n")
        if any(rows):
            for number, row in enumerate(rows):
                self.line(row, "" if number else f"{when:%H:%M:%S}", TEXT, WHITE)
        last = next((line for line in reversed(text.split("\n")) if line.strip()), "")
        if WAITS in last:
            self.line("WAITS FOR YOU", f"{when:%H:%M:%S}", TOOL, ALERT)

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
            self.line(f"{head}: {error}" if error else head, f"{when:%H:%M:%S}", TOOL, FAILED)
        elif tool in SHELLS and "git commit" in command:
            for line in text.split("\n"):
                commit = COMMITTED.fullmatch(line.strip())
                if commit:
                    self.line(f"COMMIT  {commit[1]}", f"{when:%H:%M:%S}", TOOL, COMMIT)


def main(args: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Shows live what a running auto_loop.py does. It only reads.")
    parser.add_argument("project", nargs="?", default=Path.cwd().name, help="the project's name; else the current folder's")
    project = parser.parse_args(args).project
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    screen = Screen(sys.stdout) if turn_on_ansi(sys.stdout) else None
    viewer = Viewer(project, screen.line, status=screen.status) if screen else Viewer(project)
    try:
        while True:
            viewer.tick()
            time.sleep(1)
    except KeyboardInterrupt:
        if screen:
            screen.status("")
        print("The viewer is closed. It did not touch the loop.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
