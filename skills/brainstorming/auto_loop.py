"""Run the owner's loop without him: one new headless session per step.

A step is a build, an auto triage or the design of one queue entry. The script is
the loop: it holds no model and uses no tokens. Run it from the project root:

    python auto_loop.py [sessions] [--until week|5h] [--week-line N] [--b-effort LEVEL] [--g-effort LEVEL]
                        [--r-effort LEVEL] [--pass LINE] [--review LINE] [--ask] [--watch]

`sessions` is an optional cap on the sessions of the run. The run goes on until a
plan limit: at the 5-hour limit it waits for the reset and goes on, also in the middle
of a session (`--until week`), or it stops before the limit (`--until 5h`); it stops
before the weekly use would reach the week line. Each
line the run prints starts with the time: what a session does, what it finished
while it runs and how it ended; at the end why the run stopped, the totals, what the
run did and a short list of what waits for the owner. Each line goes at once to a file
outside the project. With `--watch` the terminal shows the screen of watch_loop.py in place of these lines.

On Windows in a console, Ctrl+X stops the run after the session that runs; Ctrl+C stops it at once.

Exit codes: 0 the run ended by its rules or by Ctrl+X; 1 a session failed, left files behind
or made no progress; 2 a start check failed, and no session started.
Design: docs/epics/auto-loop.md, docs/epics/auto-loop-unattended.md, docs/epics/loop-order.md, docs/epics/limit-resume.md,
docs/epics/review-effort.md, docs/epics/short-report.md, docs/epics/waits-list.md, docs/epics/fable-designs.md,
docs/epics/soft-stop.md, docs/epics/roles-in-loop.md, docs/epics/loop-lock.md and docs/epics/loop-viewer.md in the
workflow repo.
"""

import argparse
import contextlib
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
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import NamedTuple

import judge

MINUTES = {"build": None, "triage": 30, "design": 90}  # a build has no time limit
EFFORTS = ("low", "medium", "high", "xhigh", "max")
G_EFFORT = "medium"  # the default effort of builds: they run /goal
# By plan, Max or not: the model of each step, and the default effort of the steps that run /brainstorming (D152, D153).
# A design's review runs in the design's own session, so on its model.
MODELS = {
    False: {"build": "opus", "triage": "opus", "design": "opus"},
    True: {"build": "opus", "triage": "opus", "design": "fable"},
}
DEFAULTS = {
    False: {"triage": "medium", "design": "high", "review": "xhigh"},
    True: {"triage": "medium", "design": "medium", "review": "high"},
}
CONFIG = Path.home() / ".claude.json"  # Claude Code's own config file: it holds the plan tier (D155)
UNTIL = ("week", "5h")  # what the run does near the 5-hour limit: wait for its reset, or stop
WEEK_LINE = 100  # the default week line, in percent
FIVE_HOUR = "five_hour"  # the 5-hour window; every other window counts like the weekly one
FIVE_HOUR_LINE = 90  # the 5-hour use, in percent, at which `--until 5h` stops
CUTS = 3  # the most times the 5-hour limit may cut one session with `--until week`
LATE_CUTS = 3  # the most cuts in a row whose reset time is past; they wait LATE_MINUTES and do not count toward CUTS
LATE_MINUTES = 5
WINDOW_NAMES = {FIVE_HOUR: "5-hour", "seven_day": "week"}
PROBE = ["-p", "Reply with the word ok.", "--model", "haiku", "--output-format", "stream-json", "--verbose"]
PROBE_MINUTES = 2
ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001  # SetThreadExecutionState: the computer stays awake
NO_PLAN = (
    "cannot watch the plan limits: the start probe found no plan numbers (a login with an API key has none,"
    " and it bills real dollars); give a number of sessions to run anyway"
)
FIRST_WORDS = 12  # of an entry in a prompt
WAITED_WORDS = 4  # of an entry, without its marks: an open item that holds them waits for the entry
TRIAGE_ENTRIES = 10  # the most entries one triage takes
RESULT_CHARACTERS = 200  # of a failed session's text
POLL_SECONDS = 1  # how often the reader of a session looks at the clock and the keys and lets Ctrl+C through
LOCK_FILE = "auto-loop.lock"  # in the folder .git: loop_lock.sh holds manual sessions off while it is fresh
LOCK_SECONDS = 10  # how often the run touches it; loop_lock.py takes one of 30 seconds as left by a killed loop
WORKER_VAR = "AUTO_LOOP_WORKER"  # set for every `claude` process of the run, so that the hook lets it work
NO_LOCK = "No lock for manual sessions: this project has no .git folder of its own. Do not change files here by hand."
CTRL_X = "\x18"  # the key that stops the run after the session that runs
SPECIAL_KEYS = ("\x00", "\xe0")  # the first code of a key that gives two
KEY_LINE = "Ctrl+X stops the run after the current session. Ctrl+C stops it at once."  # the last start line when the key is on
ASK_MINUTES = 50  # how long `--ask` waits for an answer: it stays inside the hour of the cache
READ_LINE = [sys.executable, "-I", "-X", "utf8", "-c", "print(input())"]  # reads one line of the console
# One unit is one input token: the weights of docs/epics/cheaper-sessions.md.
WEIGHTS = {"input_tokens": 1, "cache_read_input_tokens": 0.1, "cache_creation_input_tokens": 2, "output_tokens": 5}
# The same weights by the names of `modelUsage`, which holds the main agent and its helpers (D176).
MODEL_WEIGHTS = {"inputTokens": 1, "cacheReadInputTokens": 0.1, "cacheCreationInputTokens": 2, "outputTokens": 5}

WIDTH = 100  # of a printed line, its time included
MORE = "      |  "  # the start of a line that goes on with the text of the line above
# What the console cannot show: the signs that a model writes most, as plain ASCII.
SIGNS = str.maketrans(
    {"—": "-", "–": "-", "·": "-", "‘": "'", "’": "'", "“": '"', "”": '"', "…": "..."}
)

FOLDER = Path(__file__).absolute().parent
SKILL_FILE = FOLDER.parent / "autonomous-development" / "SKILL.md"  # it holds the /goal line
REPORTS = Path.home() / ".claude" / "auto-loop-reports"
DECISION_LOG = "docs/epics/decision-log.md"
STATUS = ("status", "--short", "--untracked-files=all")
TOOLS = "Bash,PowerShell,Read"
MCP_FILE = ".mcp.json"  # in the project root; each server in it gets an allow rule
MCP_NAME = re.compile(r"[A-Za-z0-9_-]+")  # what Claude Code surely keeps as it is in a rule

WAITS = "AWAITING USER DECISION"
AUTO_DESIGN = "AUTO DESIGN"
PROGRESS = "PROGRESS:"
# What a resumed triage or design session gets: the prompt that Claude Code sends a session run by hand.
RESUME_PROMPT = (
    "Your claude.ai usage limit has reset. Continue the task you were working on when the limit was reached;"
    " do not repeat work that is already complete."
)
# What resumes a build that waits, with the owner's `--ask` answer in it: the answer is the decision (D148).
ANSWER_PROMPT = (
    "The owner answers your question: {answer} If you wait for a `[design]` entry and this answer settles it: find"
    f" the last ID in `{DECISION_LOG}` with a search; do not read the whole log. Append the next ID in the same style"
    " as a heading (`D1` in a new log), and under it one paragraph: `**Short:** <the decision>. The owner chose it"
    ' through --ask: "<the answer, word for word>".` Delete the entry. In `## Now`, replace each note that waits for'
    " it with the new ID. Commit, then go on with the item. If the answer does not settle it: add the answer word for"
    " word to the entry, commit, and ask again."
)
PROGRESS_RULE = (
    "A script runs this session and shows the owner your progress. Each time you finish a piece of work the owner"
    " would care about, write one line on its own: `PROGRESS: <what is done, in plain words, at most 15 words>`."
    " Write none for reading, testing or committing, and none in your final reply."
)
REVIEW_WORD = "review"  # after "AUTO DESIGN": a design session pauses before its review
REVIEW_PROMPT = "review it"  # what resumes it at the review effort, as the owner asks by hand
DESIGN_ENDS = ("decided", "parked", "draft")  # after "AUTO DESIGN": the end lines of a design that counts for the roles
ROLES_LIST = "docs/business/roles.md"  # the project's role skills; with no such file the run prints no roles line
# A role line of a design session, after `PROGRESS:`: the role's name, and directly after it the result, if any.
ROLE_LINE = re.compile(r"Role /([\w-]+)(?:\s+(no change|changed|waits)\b)?")
NO_ROLE_FITS = "Roles: none fits"  # the line of a design session that found no fitting role
HELPER_TOOL = "Agent"  # the tool that starts a helper, such as the Skeptic of a review
NO_CONSOLE = "--ask needs a console for your answers, and standard input is not a terminal"
NO_PLAN_WORK = "The loop starts no new plan work: that needs your /brainstorming."  # under the stop line of lines 5-7
PHASE_NUMBER = re.compile(r"\[phase (\d+)([a-zA-Z]?)")
NOT_YET = re.compile(r"(?:\*\*)?\[phase 999\]")  # an item that waits until the owner says so
TODO_DONE = "TODO_DONE.md"
BOXES = {"- [ ]": False, "- [x]": True, "- [X]": True}  # whether an item with this box is ticked
BOLD_KEY = re.compile(r"\*\*(.+?)\*\*")  # at the start of an item's first line, right after its box
GROUP = re.compile(r"\s*(\([^)]*\))")  # the group in parentheses right after a bold key: its decision numbers
SENTENCE_END = re.compile(r"\.(?= [A-Z])")  # `v2.1` and `e.g. the` end no sentence
KEY_CHARACTERS = 120  # of a key that is a first sentence
DONE_LINE = re.compile(r"(?:[-*] )?[*_]*Done[*_]*:[*_]*(.*)")  # a line of a build's report: `**Done:** X` and the like
ASKS_LINE = re.compile(r"(?:[-*] )?[*_]*Asks[*_]*:[*_]*(.*)")  # the same for what a build that waits needs from the owner
QUESTION_CHARACTERS = 200  # of a question that is the last line of a reply
# A heading line and the ID of a decision heading, as cut_log.py reads them.
HEADING = re.compile(r"(#{1,6})[ \t]+(.*)")
DECISION_ID = re.compile(r"(D|ADR-)(\d+)(?![A-Za-z0-9])")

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


def lock_path() -> Path | None:
    """The lock file of this project, found the way loop_lock.sh finds it; None with no folder .git on the way up."""
    for folder in (Path.cwd(), *Path.cwd().parents):
        found = folder / ".git"
        if found.is_dir():
            return found / LOCK_FILE
        if found.exists():  # a worktree or a submodule
            return None
    return None


@contextlib.contextmanager
def hold_lock(path: Path | None):
    """Keep the lock file fresh while the block runs, also while the run waits for a plan limit; then delete it."""
    if path is None:
        yield
        return
    ended = threading.Event()

    def touch() -> None:
        try:
            path.touch()
        except OSError:
            pass  # the next touch tries again

    def keep() -> None:
        while not ended.wait(LOCK_SECONDS):
            touch()

    touch()
    keeper = threading.Thread(target=keep, daemon=True)
    keeper.start()
    try:
        yield
    finally:
        ended.set()
        keeper.join(timeout=10)  # so that no late touch brings the file back
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass  # it is stale after 30 seconds


def worker_env() -> dict[str, str]:
    """The environment of a `claude` process of the run."""
    return {**os.environ, WORKER_VAR: "1"}


def read_lines(stream, put) -> None:
    """Every line of a pipe to `put` as it comes, then None when the pipe ends."""
    for line in stream:
        put(line)
    put(None)


def start_session(
    command: list[str], env: dict[str, str], minutes: float | None, take, tick: Callable[[], None] | None = None
) -> tuple[int, str]:
    """One headless session in the project root, standard input closed: its exit code and its standard error.

    Each line of its standard output goes to `take` as it comes; a thread reads each pipe, so neither fills up.
    `tick` runs at each pass of the read loop, so at least once per POLL_SECONDS: Ctrl+X and the viewer.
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
            if tick is not None:
                tick()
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


def key_on() -> bool:
    """Whether Ctrl+X can stop the run: on Windows, with a console as standard input. The tests replace this function."""
    return os.name == "nt" and sys.stdin.isatty()


def stop_key() -> bool:
    """Read and drop every key that waits in the console: whether one of them was Ctrl+X. Windows only.

    A special key gives two codes; both go. Dropping keys loses nothing: forget_typed drops them before a question too.
    The tests replace this function.
    """
    import msvcrt

    pressed = False
    while msvcrt.kbhit():
        key = msvcrt.getwch()
        if key in SPECIAL_KEYS:
            msvcrt.getwch()
        elif key == CTRL_X:
            pressed = True
    return pressed


def forget_typed() -> None:
    """Drop what was typed while the sessions ran: an old Enter must not answer a new question."""
    if os.name == "nt":
        import msvcrt

        while msvcrt.kbhit():
            msvcrt.getwch()
    else:
        import termios

        termios.tcflush(sys.stdin, termios.TCIFLUSH)


def read_answer(minutes: float) -> str:
    """One line of the console, stripped; empty after a plain Enter or when the time is over. Ctrl+C goes through.

    A child process reads it, because a read in this process cannot be given up at the limit. The tests replace this
    function.
    """
    forget_typed()
    end = clock() + minutes * 60
    with subprocess.Popen(
        READ_LINE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, encoding="utf-8", errors="replace"
    ) as child:
        try:
            while child.poll() is None:
                if clock() >= end:
                    child.kill()
                    return ""
                sleep(POLL_SECONDS)
        except KeyboardInterrupt:
            child.kill()
            raise
        return child.stdout.read().strip()


def make_viewer(report: Path):
    """The viewer of `--watch`: the screen of watch_loop.py on this report, in this process. The tests replace this
    function."""
    import watch_loop  # only here: a run without the option does not load it

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    screen = watch_loop.Screen(sys.stdout) if watch_loop.turn_on_ansi(sys.stdout) else None
    return watch_loop.Viewer(
        Path.cwd().name,
        screen and screen.line,
        status=screen and screen.status,
        there=lambda process: True,  # the loop is the process
        path=report,
    )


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


def model_usage(result: dict) -> list[dict]:
    """The numbers per model of a result's `modelUsage`; empty when it holds no model."""
    models = result.get("modelUsage")
    return [numbers for numbers in models.values() if isinstance(numbers, dict)] if isinstance(models, dict) else []


def units(result: dict) -> int:
    """What a session cost in units. With `modelUsage`: the session's running total over all models, helpers
    included (D176). Without it: the `usage` numbers of this result alone."""
    models = model_usage(result)
    if models:
        return round(sum(weight * amount(numbers.get(name)) for numbers in models for name, weight in MODEL_WEIGHTS.items()))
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


class Wait(NamedTuple):
    """A build that ended waiting for the owner."""

    number: int  # its session
    session_id: str  # the id that resumes it; empty when unknown
    question: str
    reply: list[str]  # its final reply, without the last line
    handed: list[str]  # the `[design]` entries it added, without marks, that no design session has decided yet (D178)
    idle: bool  # it made no commit: it found nothing that it could do (D181)
    answered: int = 0  # the design session that decided the last of them; 0 while the build waits


class Item(NamedTuple):
    """An item of `## Now` or TODO_DONE.md, without its box: the text is all its lines, line breaks as spaces."""

    text: str
    key: str  # what matches the item before and after a session
    title: str  # what the summary prints: the key, and after a bold key its group in parentheses


def cut_text(text: str, characters: int) -> str:
    return text[:characters].rstrip() + "..." if len(text) > characters else text


def first_sentence(text: str) -> str:
    """The first sentence of a text, without bold, cut to the length of a key."""
    words = judge.collapse(text.replace("**", ""))
    end = SENTENCE_END.search(words)
    return cut_text(words[: end.end()] if end else words, KEY_CHARACTERS)


def item(lines: list[str]) -> Item:
    """An item from its lines. The key is the bold text at the start of its first line, or else its first sentence."""
    text = judge.collapse(" ".join(lines))
    bold = BOLD_KEY.match(lines[0])
    if bold and not judge.MARKS.fullmatch(bold.group(1).strip()):  # bold that holds only marks is no key
        key = judge.collapse(bold.group(1))
        group = GROUP.match(lines[0][bold.end() :])
        return Item(text, key, f"{key} {group.group(1)}" if group else key)
    key = first_sentence(text)
    return Item(text, key, key)


def boxed_items(text: str, now: bool = True) -> list[tuple[bool, Item]]:
    """The items with a box under the heading line "## Now", or with `now` False in the whole text: whether each is
    ticked, and the item. A heading line ends an item."""
    found: list[tuple[bool, list[str]]] = []
    inside, lines = not now, None
    for line in text.split("\n"):
        if not inside:
            inside = line.rstrip() == "## Now"
        elif now and line.startswith("## "):
            break
        elif line.startswith("- ["):
            ticked = BOXES.get(line[:5])
            lines = None if ticked is None else [line[5:].strip()]
            if lines is not None:
                found.append((ticked, lines))
        elif HEADING.match(line):
            lines = None
        elif lines is not None:
            lines.append(line)
    return [(ticked, item(lines)) for ticked, lines in found]


def open_items(todo: str) -> list[Item]:
    """The open items under the heading line "## Now"."""
    return [found for ticked, found in boxed_items(todo) if not ticked]


def marks(entry: str) -> str:
    """The marks that an entry starts with."""
    found = judge.MARKS.match(entry)
    return found.group(0) if found else ""


def unmarked(entry: str) -> str:
    return judge.MARKS.sub("", entry)


def fresh(entries: list[str]) -> list[str]:
    """The entries no triage has seen: those without `[owner]`, earliest phase first."""
    return sorted((entry for entry in entries if "[owner]" not in marks(entry)), key=phase_number)


def phase_number(entry: str) -> tuple[float, str]:
    """The number and letter in an entry's `[phase N]` mark: 4, then 4b, then 4c, then 5 (D169).

    An entry without such a number goes last."""
    found = PHASE_NUMBER.search(marks(entry))
    return (int(found.group(1)), found.group(2).lower()) if found else (float("inf"), "")


def first_words(text: str, texts: list[str]) -> str:
    """The first 12 words of an entry without its marks; more while another entry starts with the same words."""
    words = text.split()
    for count in range(FIRST_WORDS, len(words)):
        start = " ".join(words[:count])
        if sum(other.startswith(start) for other in texts) == 1:
            return start
    return text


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


def same_entry(one: str, other: str) -> bool:
    """Whether two texts without marks are one entry: it may have got more words at its end."""
    return one.startswith(other) or other.startswith(one)


def waited_for(entry: str, items: list[Item]) -> bool:
    """Whether the text of an open item holds the first words of the entry, without its marks."""
    start = " ".join(unmarked(entry).split()[:WAITED_WORDS])
    return any(start in found.text for found in items)


def next_design(entries: list[str], items: list[Item], skipped: set[str]) -> str | None:
    """The entry to design: one that an open item waits for, then the earliest phase, then the first in the file."""
    waiting = [entry for entry in entries if "[draft]" not in marks(entry) and unmarked(entry) not in skipped]
    return min(waiting, key=lambda entry: (not waited_for(entry, items), phase_number(entry)), default=None)


def choose_step(
    todo: str, skipped: set[str], blocked: set[str] = frozenset(), held: set[str] = frozenset()
) -> tuple[str, str]:
    """The next step, and for a design its entry: the first line of the step choice that holds.

    `blocked` holds the keys of the items that a build of this run could not do, `held` the entries, without
    marks, that a design session of this run added. ("end", why) when nothing is left that the run may do.
    """
    entries = judge.read_marked_entries(todo)
    items = open_items(todo)
    free = [entry for entry in entries if unmarked(entry) not in held]
    if fresh(free):
        return "triage", ""
    if any(item.key not in blocked and not NOT_YET.match(item.text) for item in items):
        return "build", ""
    entry = next_design(free, items, skipped)
    if entry:
        return "design", entry
    if fresh(entries):  # nothing else can run: the held entries get their turn
        return "triage", ""
    entry = next_design(entries, items, skipped)
    if entry:
        return "design", entry
    if entries:
        return "end", "only entries that wait for you are left"
    if items:
        return "end", "only work that waits for you is left"
    return "end", "nothing is left to do"


def mcp_rules() -> tuple[list[str], list[str]]:
    """The allow rule of each usable server in the project's `.mcp.json`, and one warning line for each problem."""
    try:
        data = json.loads(Path(MCP_FILE).read_text(encoding="utf-8-sig"))  # PowerShell 5.1 often writes a BOM
    except FileNotFoundError:
        return [], []
    except (OSError, ValueError):  # no JSON, or no UTF-8
        data = None
    servers = data.get("mcpServers") if isinstance(data, dict) else None
    if not isinstance(servers, dict):
        return [], [f"{MCP_FILE} unreadable: MCP tools not allowed"]
    usable = [name for name in servers if MCP_NAME.fullmatch(name) and "__" not in name]
    warnings = [f'{MCP_FILE} server "{name}" skipped: name not usable in a rule' for name in servers if name not in usable]
    return [f"mcp__{name}" for name in usable], warnings


def read_tier(path: Path) -> str | None:
    """The plan tier in Claude Code's config file; None when the file, its JSON or the key is missing, or no text."""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return None
    account = data.get("oauthAccount") if isinstance(data, dict) else None
    tier = account.get("organizationRateLimitTier") if isinstance(account, dict) else None
    return tier if isinstance(tier, str) and tier.strip() else None


def is_max(tier: str | None) -> bool:
    return tier is not None and "max" in tier.lower()


def session_command(claude: str, prompt: str, model: str, effort: str, warn: Callable[[str], None]) -> list[str]:
    """One headless session: it may edit files, use the shell, call the project's MCP servers and read two folders
    outside the project.

    It prints its events as JSON lines, and the appended rule asks it for `PROGRESS:` lines.
    """
    rules, warnings = mcp_rules()
    for line in warnings:
        warn(line)
    return [
        claude,
        "-p",
        prompt,
        "--permission-mode",
        "acceptEdits",
        "--allowedTools",
        ",".join([TOOLS, *rules]),
        "--add-dir",
        FOLDER.as_posix(),
        "--model",
        model,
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
    ticked: list[Item]  # the ticked items of `## Now`
    moved: list[Item]  # the ticked items of TODO_DONE.md
    entries: list[str]  # the entries of `## Discovered`, with their marks
    decisions: dict[tuple[str, int], str]  # the text of each decision heading of the decision log, by its ID


def decision_headings(log: str) -> dict[tuple[str, int], str]:
    """The decision headings of any level outside a code fence, by ID: the first heading of each ID."""
    found: dict[tuple[str, int], str] = {}
    fence = None
    for line in log.split("\n"):
        mark = line.lstrip()[:3]
        if mark in ("```", "~~~"):
            fence = mark if fence is None else None if fence == mark else fence
            continue
        heading = None if fence else HEADING.match(line)
        number = heading and DECISION_ID.match(heading.group(2))
        if number:
            found.setdefault((number.group(1), int(number.group(2))), heading.group(2).strip())
    return found


def read_state() -> State:
    todo = judge.read_text("TODO.md")
    now = boxed_items(todo)
    moved = [found for ticked, found in boxed_items(judge.read_text(TODO_DONE), now=False) if ticked]
    head = git("rev-parse", "--short", "HEAD") or ""
    return State(
        head,
        [found for ticked, found in now if not ticked],
        [found for ticked, found in now if ticked],
        moved,
        judge.read_marked_entries(todo),
        decision_headings(judge.read_text(DECISION_LOG)),
    )


def new_entries(before: State, after: State) -> list[str]:
    """The entries that a session added to `## Discovered`, with their marks."""
    old = [unmarked(entry) for entry in before.entries]
    # A draft keeps its entry and adds two sentences to it: that is no new entry.
    return [entry for entry in after.entries if not any(unmarked(entry).startswith(start) for start in old)]


def keys(items: list[Item]) -> Counter:
    return Counter(found.key for found in items)


def last(items: list[Item], counts: Counter) -> list[Item]:
    """The last items of each key, as many as `counts` holds for it, in their order."""
    left, found = Counter(counts), []
    for one in reversed(items):
        if left[one.key] > 0:
            left[one.key] -= 1
            found.append(one)
    return found[::-1]


def done_lines(result: dict | None) -> list[str]:
    """The `Done:` lines of a session's final reply, without their marks; a line with no text after `Done:` is none."""
    found = (DONE_LINE.match(line) for line in reply_lines(result))
    return [f"Done: {line.group(1).strip()}" for line in found if line and line.group(1).strip()]


def question(reply: list[str]) -> str:
    """What a build that waits asks: its first `Asks:` line with text, or else the last line of its reply, cut."""
    found = (ASKS_LINE.match(line) for line in reply)
    asks = [line.group(1).strip() for line in found if line and line.group(1).strip()]
    if asks:
        return asks[0]
    return cut_text(reply[-1], QUESTION_CHARACTERS) if reply else "no question found"


def resume_line(session_id: str) -> str:
    return f"claude --resume {session_id}" if session_id else "its session id is unknown"


def also_idle(numbers: list[int]) -> str:
    """The line on the builds that found nothing to do and are not listed: their session numbers rise."""
    if len(numbers) == 1:
        return f"Session {numbers[0]} also found nothing to do. Its reply is in the report."
    first = ", ".join(str(number) for number in numbers[:-1])
    return f"Sessions {first} and {numbers[-1]} also found nothing to do. Their replies are in the report."


def changes(before: State, after: State, result: dict | None = None) -> list[str]:
    """What a session changed, for the summary: its items by title, matched by key and counted, a closed item's
    `Done:` lines, its new decisions and its new entries in full."""
    opened, still = keys(before.items), keys(after.items)  # the open items before and after the session
    # A key that reached TODO_DONE.md, unless an item ticked before the session moved there.
    moves = keys(after.moved) - keys(before.moved) - (keys(before.ticked) - keys(after.ticked))
    ticks = (keys(after.ticked) - keys(before.ticked)) & opened  # ticked during the session, open before it
    closed = last(after.moved, moves) + last(after.ticked, ticks)
    lines = [f"Closed item: {one.title}" for one in closed]
    lines += done_lines(result) if closed else []  # under one closed item, or as a group after several
    lines += [f"New item: {one.title}" for one in last(after.items, still - opened)]
    for key in dict.fromkeys(one.key for one in after.items if opened[one.key]):
        edited = Counter(one.text for one in after.items if one.key == key)
        edited -= Counter(one.text for one in before.items if one.key == key)
        if sum(edited.values()) > max(0, still[key] - opened[key]):  # more new texts than new items of the key
            lines.append(next(f"Changed item: {one.title}" for one in after.items if one.text in edited))
    lines += [f"Removed item: {one.title}" for one in last(before.items, opened - still - moves - ticks)]
    lines += [f"New decision: {text}" for number, text in after.decisions.items() if number not in before.decisions]
    return lines + [f"New entry: {entry}" for entry in new_entries(before, after)]


def reply_lines(result: dict | None) -> list[str]:
    """The lines of a session's final reply that are not empty, without `PROGRESS:` lines: no such line hides its end.

    A session with no `result` line has an empty reply."""
    lines = (line.strip() for line in str((result or {}).get("result") or "").split("\n"))
    return [line for line in lines if line and not line.startswith(PROGRESS)]


def design_report(result: dict | None) -> str:
    """What the last `AUTO DESIGN` line of a session's final reply says after those words: "decided D70: ..."."""
    report = next((line for line in reversed(reply_lines(result)) if line.startswith(AUTO_DESIGN)), "")
    return report[len(AUTO_DESIGN) :].strip()


def cut_words(cuts: int) -> str:
    """What an end line says of a session's cuts: nothing for a session that was not cut."""
    return f", cut {plural(cuts, 'time')} by the 5-hour limit" if cuts else ""


def step_word(step: str) -> str:
    return {"build": "build", "triage": "triage", "design": "design session"}[step]


def roles_line(designs: list[dict[str, str] | None]) -> str:
    """The line on the roles at the run's end; empty with no design. Each design is its roles with their results, an
    empty one when no role fit, or None when it wrote no roles line."""
    if not designs:
        return ""
    answered = [roles for roles in designs if roles]
    counts = Counter(name for roles in answered for name in roles)
    names = ", ".join(f"/{name} {count}" for name, count in sorted(counts.items(), key=lambda one: (-one[1], one[0])))
    line = f"Roles in {len(answered)} of {len(designs)} designs{f': {names}' if names else ''}."
    results = Counter(result for roles in answered for result in roles.values())
    words = (
        ("changed", "changed the design"),
        ("waits", "made it wait"),
        ("no change", "changed nothing"),
        ("", "had no clear result"),
    )
    parts = ", ".join(f"{results[result]} {said}" for result, said in words if results[result])
    line += f" Answers: {parts}." if parts else ""
    none, silent = designs.count({}), designs.count(None)
    line += f" No role fit {plural(none, 'design')}." if none else ""
    line += f" {plural(silent, 'design')} wrote no roles line." if silent else ""
    return line


class Run:
    """One run of the loop: its sessions, every line it printed and what waits for the owner."""

    def __init__(
        self,
        limit: int | None,
        until: str,
        week_line: int,
        efforts: dict[str, str | None],
        pass_line: str | None,
        review_line: str,
        claude: str,
        goal: str,
        untracked: list[str],
        ask: bool = False,
    ):
        self.limit = limit  # the cap on the sessions of the run; None without one
        self.until = until
        self.week_line = week_line
        self.given = efforts  # the efforts that the owner gave: the build's, and None or that of brainstorming and review
        self.tier: str | None = None  # the plan tier of the whole run; None when unknown
        self.models: dict[str, str] = {}  # by step; the review runs on the model of its design
        self.efforts: dict[str, str] = {}  # by step, and the review's
        self.pass_line = pass_line
        self.review_line = review_line
        self.claude = claude
        self.goal = goal
        self.untracked = set(untracked)  # the untracked files that the run started with
        self.ask = ask  # whether a build that waits asks the owner at once
        self.answer = ""  # what the owner answered to the build that waits now
        self.first = git("rev-parse", "--short", "HEAD") or ""  # the commit before the run
        self.began = clock()
        self.report, self.jev = name_report()
        self.unsaved = ""  # why the report could not be written; empty while it can
        self.lines: list[str] = []  # every line the run printed
        self.viewer = None  # with `--watch`, what prints the run; None without it and after it failed
        self.done: list[tuple[str, list[str]]] = []  # each session's end sentence, and what the session changed
        self.units = 0
        self.totals: dict[str, int] = {}  # per session id, the last `modelUsage` total that counted (D176)
        self.skipped: set[str] = set()  # the entries that a design session left as they were
        self.blocked: set[str] = set()  # the keys of the open items that a build of this run could not do (D180)
        self.handover: list[str] = []  # the entries, without marks, that such builds added for the owner
        self.held: set[str] = set()  # the entries, without marks, that a design session of this run added
        self.waits: list[Wait] = []  # the builds of this run that wait for the owner
        self.next = ""  # the line under the stop line: the step that the limit of sessions kept the run from, or NO_PLAN_WORK
        self.stopping = ""  # why a failed session stops the run, when its end says more than that it failed
        self.result: dict | None = None  # the `result` line of the session that runs
        self.other: list[str] = []  # what the session printed that is no JSON object
        self.windows: dict[str, Window] = {}  # the latest numbers of every plan limit window
        self.rises: dict[str, dict[str, float]] = {}  # by kind of step and window: the biggest rise of one session
        self.uses: dict[str, list[float]] = {}  # by window: the use at the first and the last event of this session
        self.warned: set[tuple[str, str]] = set()  # the windows and states that this part of a session warned of
        self.cut = False  # whether the 5-hour window was `rejected` during this part of a session
        self.started_id: str | None = None  # the session id of this part's `init` event
        self.number = 0  # the number of the session that runs
        self.shown_id = ""  # the session id that the id line of that session printed
        self.early = ""  # the warning that a helper start before the pause prints once; empty when none may print
        self.mcp_warned: set[str] = set()  # the `.mcp.json` warnings of this session, over all its parts
        self.lock = lock_path()  # the lock file of the project; None when the run makes none
        self.key = key_on()  # whether the run checks Ctrl+X
        self.stop_asked = False  # whether the owner pressed Ctrl+X; it cannot be taken back
        self.running = 0  # the number of the session that runs, from its start line to its end line; 0 between sessions

        self.step = ""  # the kind of the session that runs
        self.roles: dict[str, str] | None = None  # what the design that runs wrote on its roles, as roles_line() takes it
        self.designs: list[dict[str, str] | None] = []  # the same for each design of this run that counts

    def warn_mcp(self, line: str) -> None:
        """Print a warning about `.mcp.json` once per session, however often a resume reads the file."""
        if line not in self.mcp_warned:
            self.mcp_warned.add(line)
            self.say(line)

    def say(self, text: str, indent: str = "", hang: str = "", console: bool = True) -> None:
        """One sentence, as lines of at most 100 characters: the first with the time, the others with `      |  `.

        Each line goes to the report at once, and with `console` to the console too. A word longer than a line stays whole.
        With a viewer the console shows what the viewer reads in the report.
        """
        rows = textwrap.wrap(
            plain(judge.collapse(text)),
            WIDTH - len(MORE),
            initial_indent=indent,
            subsequent_indent=indent + hang,
            break_long_words=False,
            break_on_hyphens=False,
        )
        watched, lines = self.viewer is not None, []
        for number, row in enumerate(rows):
            line = (f"{hour(clock())} |  " if number == 0 else MORE) + row
            lines.append(line)
            if console:
                if not watched:
                    print(line, flush=True)
                self.lines.append(line)
            self.save(line)
        if watched and lines:
            if self.unsaved:
                self.drop_viewer(self.no_report(), lines)
            else:
                self.view("show", lines)

    def watch(self) -> None:
        """Make the viewer of `--watch`. It reads the report, so without a report there is none."""
        if self.unsaved:
            self.say(self.no_report())
            return
        try:
            self.viewer = make_viewer(self.report)
        except Exception as problem:
            self.drop_viewer(self.viewer_failed(problem))

    def view(self, call: str, lines: Sequence[str] = ()) -> None:
        """Call this method of the viewer, if there is one. An error in it never stops the run: the viewer goes."""
        if self.viewer is None:
            return
        try:
            getattr(self.viewer, call)()
        except Exception as problem:
            self.drop_viewer(self.viewer_failed(problem), lines)

    def drop_viewer(self, why: str, lines: Sequence[str] = ()) -> None:
        """Go on with plain lines: first those of the sentence that the viewer may not have shown, then why."""
        viewer, self.viewer = self.viewer, None
        if viewer is not None:
            with contextlib.suppress(Exception):
                viewer.clear()
        for line in lines:
            print(line, flush=True)
        self.say(why)

    def viewer_failed(self, problem: Exception) -> str:
        return f"Warning: the viewer failed: {problem or type(problem).__name__}. The run goes on with plain lines."

    def no_report(self) -> str:
        return f"Warning: no viewer, because the report cannot be written: {self.unsaved}. The run goes on with plain lines."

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
            if live and name == FIVE_HOUR and status == "rejected":
                self.cut = True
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

    def keep_rises(self, step: str, cuts: int = 0) -> None:
        """How much the session that ended raised each window: the biggest such rise per kind of step. A drop is 0.

        A cut session keeps no 5-hour rise: that window reset in between.
        """
        rises = self.rises.setdefault(step, {})
        for name, (first, *last) in self.uses.items():
            if cuts and name == FIVE_HOUR:
                continue
            rises[name] = max(rises.get(name, 0.0), (last or [first])[0] - first, 0.0)

    def headroom(self, step: str, name: str) -> float:
        """The biggest rise of one session of this kind; a kind with no session yet takes that of any kind."""
        if step in self.rises:
            return self.rises[step].get(name, 0.0)
        return max((rises.get(name, 0.0) for rises in self.rises.values()), default=0.0)

    def weekly(self, step: str, headroom: bool = True) -> str | None:
        """Why a weekly-like window stops the run: `rejected`, at the week line, or, with the headroom, close to it."""
        for name in sorted(self.windows, key=window_order):
            window = self.windows[name]
            if name == FIVE_HOUR:
                continue
            use, head = window.use * 100, self.headroom(step, name) * 100 if headroom else 0.0
            if window.status == "rejected":
                return f"{limit_name(name)} is reached"
            if use >= self.week_line:
                return f"{limit_name(name)} is {percent(window.use)}% used, at or above your line of {self.week_line}%"
            if use + head >= self.week_line:
                return (
                    f"{limit_name(name)} is {percent(window.use)}% used, and the next {step_word(step)} would likely"
                    f" bring it to your line of {self.week_line}%"
                )
        return None

    def check(self, step: str) -> tuple[str, str] | None:
        """Before a session: ("stop", why) or ("wait", why) when a plan limit holds; None when the session may start."""
        held = self.weekly(step)
        if held:
            return "stop", held
        five = self.windows.get(FIVE_HOUR)
        if five is None:
            return None
        use, head = five.use * 100, self.headroom(step, FIVE_HOUR) * 100
        if self.until == "week" and five.status != "rejected" and use < 100:
            return None  # the run uses the window to its end; a session that the limit cuts goes on after the reset
        if five.status == "rejected":
            why = "the 5-hour limit is reached"
        elif use >= (100 if self.until == "week" else FIVE_HOUR_LINE):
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
        """Sleep until the reset of the 5-hour limit plus one minute, then forget its use. Ctrl+X ends the wait at once."""
        resets = self.windows[FIVE_HOUR].resets
        self.say(f"{why[0].upper()}{why[1:]}. The run waits for its reset at {hour(resets)}.")
        if self.sleep_until(resets + 60):
            self.say("The 5-hour limit is reset. The run goes on.")

    def sleep_until(self, end: float) -> bool:
        """Sleep until this time, in steps of POLL_SECONDS with a check of Ctrl+X and a look of the viewer; then forget
        the use of the 5-hour limit. False when Ctrl+X ended the wait early: only when no session runs; the wait of a cut goes on."""
        while clock() < end:
            self.tick()
            if self.stop_asked and not self.running:
                return False
            sleep(min(POLL_SECONDS, end - clock()))
        self.windows.pop(FIVE_HOUR, None)
        self.uses.pop(FIVE_HOUR, None)
        return True

    def tick(self) -> None:
        """What the run does once per POLL_SECONDS while it waits for a session or a reset."""
        self.check_key()
        self.view("tick")

    def check_key(self) -> None:
        """Look for Ctrl+X when the key is on and no request came yet. While a session runs, its line prints at once."""
        if not self.key or self.stop_asked or not stop_key():
            return
        self.stop_asked = True
        if self.running:
            self.say(f"Ctrl+X: the run will stop after session {self.running}. Ctrl+C stops it now.")

    def take(self, line: str) -> None:
        """One line of a session's stream: a `PROGRESS:` line of its own text prints at once; its result is kept.

        A helper that the session starts before the pause of its review prints the warning, once.
        """
        try:
            event = json.loads(line)
        except ValueError:
            event = None
        if not isinstance(event, dict):
            if line.strip():
                self.other.append(line.strip())
            return
        if event.get("type") == "result":
            self.result = event
            self.count(event)
        elif event.get("type") == "system" and event.get("subtype") == "init":
            self.started_id = str(event.get("session_id") or "") or None
            if self.started_id and self.started_id != self.shown_id:  # a resumed part prints only a new id
                self.shown_id = self.started_id
                self.say(f"Session {self.number} id: {self.started_id}")
        elif event.get("type") == "rate_limit_event":
            self.limits(event, live=True)
        elif event.get("type") == "assistant" and not event.get("parent_tool_use_id"):  # a helper's text has one
            message = event.get("message")
            content = message.get("content") if isinstance(message, dict) else None
            for block in content if isinstance(content, list) else []:
                if isinstance(block, dict) and block.get("type") == "text":
                    for text in str(block.get("text") or "").split("\n"):
                        text = text.strip()
                        if text.startswith(PROGRESS) and text[len(PROGRESS) :].strip():
                            self.say(text[len(PROGRESS) :].strip())
                            self.keep_role(text[len(PROGRESS) :].strip())
                elif isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == HELPER_TOOL:
                    if self.early:
                        self.say(self.early)
                        self.early = ""

    def keep_role(self, text: str) -> None:
        """Keep what a `PROGRESS:` line of a design session says of its roles: the first line of each role counts."""
        if self.step != "design":
            return
        role = ROLE_LINE.match(text)
        if role:
            self.roles = self.roles or {}
            self.roles.setdefault(role[1], role[2] or "")
        elif text.startswith(NO_ROLE_FITS):
            self.roles = self.roles or {}

    def count(self, result: dict) -> None:
        """Add the units of one `result` event, once. A `modelUsage` total runs on over a session and its resumes:
        only its growth over the last total of the same session id adds; a lower total adds in full (D176)."""
        total = units(result)
        if not model_usage(result):
            self.units += total
            return
        key = str(result.get("session_id") or self.started_id or "")
        kept = self.totals.get(key, 0)
        self.units += total - kept if total >= kept else total
        self.totals[key] = total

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
                self.count(event)

        env = worker_env()
        env.pop(judge.KEY_VAR, None)
        env.pop(judge.COST_LOG_VAR, None)
        try:
            start_session([self.claude, *PROBE], env, PROBE_MINUTES, take)
        except (TimeoutError, OSError):
            pass  # no numbers, or the few that came before it ended
        self.uses = {}

    def choose(self, tier: str | None) -> None:
        """The tier, the model and the effort of each step, kept to the run's end. With no plan numbers from the probe,
        the plan is unknown whatever the config file says (D156)."""
        self.tier = tier if self.windows else None
        big = is_max(self.tier)
        self.models = dict(MODELS[big])
        defaults, brainstorming = DEFAULTS[big], self.given["brainstorming"]
        self.efforts = {
            "build": self.given["build"] or G_EFFORT,
            "triage": brainstorming or defaults["triage"],
            "design": brainstorming or defaults["design"],
            "review": self.given["review"] or defaults["review"],
        }

    def model(self, step: str) -> str:
        """The model's name as the lines show it."""
        return self.models[step].capitalize()

    def prompt(self, step: str, entry: str, entries: list[str]) -> str:
        if step == "build":
            return self.goal
        if step == "triage":
            return "/brainstorming triage auto" + (f" {self.pass_line}" if self.pass_line else "")
        design = (
            f'/brainstorming auto design: read "{FOLDER.as_posix()}/auto-design.md" in your first turn'
            f" and follow it. Review line: {self.review_line}."
        )
        if self.efforts["review"] != self.efforts[step]:  # the session pauses before its review
            design += f" Review effort: {self.efforts['review']}."
        return f"{design} Entry: {first_words(unmarked(entry), [unmarked(other) for other in entries])}"

    def announce(self, number: int, step: str, entry: str, before: State) -> None:
        """The session's start line, then the work of a triage or design in full."""
        minutes = MINUTES[step]
        limit = f"up to {plural(minutes, 'minute')}" if minutes else "no time limit"
        new = fresh(before.entries)[:TRIAGE_ENTRIES]
        words = {
            "build": f"build of {plural(len(before.items), 'open item')}",
            "triage": f"triage of {plural(len(new), 'new queue entry', 'new queue entries')}",
            "design": "design of one queue entry",
        }[step]
        self.say(f"Session {number} started: {words}. {self.model(step)}, effort {self.efforts[step]}, {limit}.")
        if step == "triage":
            for count, text in enumerate(new, 1):
                self.say(f"Entry {count}: {text}")
        elif step == "design":
            self.say(f"Entry: {entry}")

    def finish(
        self,
        number: int,
        step: str,
        seconds: float,
        outcome: str,
        before: State,
        result: dict | None = None,
        cuts: int = 0,
        answers: Sequence[str] = (),
    ) -> None:
        """Print a session's end sentence with the plan use, add its rises, keep what the session changed.

        `seconds` is the time of its parts, without the waits of its cuts. Its units counted as its events came.
        `answers` are the lines on the builds that it answered: they follow its changes.
        """
        self.keep_rises(step, cuts)
        line = sentence(f"Session {number} finished after {duration(seconds)}{cut_words(cuts)}: {outcome}")
        line += self.plan_part()
        self.say(line)
        self.done.append((line, changes(before, read_state(), result) + list(answers)))
        self.say_changes(self.done[-1][1])

    def interrupted(self, number: int, step: str, seconds: float, before: State, cuts: int) -> None:
        """Print the end sentence of a session that Ctrl+C stopped, in a part or in the wait of a cut."""
        self.keep_rises(step, cuts)
        line = f"Session {number} stopped by Ctrl+C after {duration(seconds)}{cut_words(cuts)}.{self.plan_part()}"
        self.say(line)
        self.done.append((line, changes(before, read_state())))
        self.say_changes(self.done[-1][1])

    def say_changes(self, changed: list[str]) -> None:
        """Print what a session changed: a bullet line per change, a `Done:` line indented under it."""
        for change in changed:
            if change.startswith("Done: "):
                self.say(change, indent="  ", hang="  ")
            else:
                self.say(f"- {change}", hang="  ")

    def is_done(self, step: str, before: State) -> bool:
        """Whether a cut build or triage is done, as at its end: a clean tree, and an item closed or an entry handled
        since `before`."""
        if step not in ("build", "triage"):
            return False  # a design session gives its outcome in its final reply
        status = git(*STATUS)
        tracked, untracked = split_status(status or "")
        if status is None or tracked or set(untracked) - self.untracked:
            return False
        after = read_state()
        if step == "build":
            return len(after.items) < len(before.items)
        return len(fresh(after.entries)) < len(fresh(before.entries))

    def session(self, number: int, step: str, entry: str) -> str:
        """Run one session and report it: "ok", "failed", "waits", "no progress" or "unchanged"."""
        before = read_state()
        self.announce(number, step, entry, before)
        env = worker_env()
        env.pop(judge.COST_LOG_VAR, None)
        if step == "build":
            env.pop(judge.KEY_VAR, None)  # the key is Jev's, and a project must not spend from it
        else:
            env[judge.COST_LOG_VAR] = str(self.jev)  # judge.py adds a line per answer of Jev
        prompt = self.prompt(step, entry, before.entries)
        self.uses, self.mcp_warned = {}, set()  # over all parts of the session
        self.number, self.shown_id = number, ""
        self.step, self.roles = step, None  # over all parts too: the review and the part after a cut add to them
        spent, cuts, resume = 0.0, 0, ""  # the time of its parts, its cuts, the session id that the next part resumes
        since = before  # what a cut part must change to be done: the state at the session's start, or at its last answer
        late, past = 0, 0  # the cuts in a row whose reset time was past, and all such cuts
        effort, paused = self.efforts[step], False  # after the pause before its review, the review effort
        reviews = step == "design"  # only these sessions pause before their review
        named = reviews and self.efforts["review"] != effort  # their prompt names the review effort
        self.early = f"Warning: session {number} started its review without the pause, at effort {effort}." if named else ""
        while True:
            command = session_command(self.claude, prompt, self.models[step], effort, self.warn_mcp) + (["--resume", resume] if resume else [])
            self.result, self.other, self.warned, self.cut, self.started_id = None, [], set(), False, None
            minutes = MINUTES[step] and MINUTES[step] - spent / 60  # the time limit counts no wait
            began = clock()
            try:
                code, err = start_session(command, env, minutes, self.take, self.tick)
            except TimeoutError:
                spent += clock() - began
                tracked, untracked = split_status(git(*STATUS) or "")
                left = f". Files with changes: {', '.join(tracked + untracked)}" if tracked or untracked else ""
                why = f"it ran over its time limit of {plural(MINUTES[step], 'minute')}{left}"
                self.finish(number, step, spent, why, before, cuts=cuts)
                return "failed"
            except OSError as problem:
                self.finish(number, step, spent + clock() - began, f"it could not start: {problem}", before, cuts=cuts)
                return "failed"
            except KeyboardInterrupt:
                self.interrupted(number, step, spent + clock() - began, before, cuts)
                raise
            spent += clock() - began
            result = self.result
            failed = result is None or code or result.get("is_error")
            word, _, epic = design_report(result).partition(" ") if reviews and not failed else ("", "", "")
            if word.rstrip(":") == REVIEW_WORD:
                # The pause: resume the same session at the review effort, with no limit check in between.
                resume = str(result.get("session_id") or self.started_id or "")
                by_hand = f" To go on by hand: claude --resume {resume}" if resume else ""
                epic = epic.strip()
                why = (
                    f"it asked for its review twice.{by_hand}" if paused
                    else "its session id is unknown" + (f". Its epic file: {epic}" if epic else "") if not resume
                    else ""
                )  # fmt: skip
                if why:
                    self.finish(number, step, spent, why, before, result, cuts)
                    return "failed"
                paused, effort, prompt, self.early = True, self.efforts["review"], REVIEW_PROMPT, ""
                self.say(f"Session {number} starts its review on {self.model(step)} at effort {effort}.")
                continue
            cut = failed and self.cut and self.until == "week"
            cuts += 1 if cut else 0
            if not cut or self.is_done(step, since):
                verdict = self.settle(number, step, entry, before, result, code, err, spent, cuts, failed and not cut)
                if verdict != "answered":
                    return verdict  # a cut part that is done ends here, with no resume
                # The answer: resume the same session, through this same loop; it counts as one session.
                resume, since = self.waits.pop().session_id, read_state()
                prompt = ANSWER_PROMPT.format(answer=self.answer)  # its fixed first words: no option of `claude`
                self.done.pop()
                self.say(f"Session {number} goes on with your answer.")
                continue
            # The 5-hour limit cut this part: wait for its reset, then resume the latest session id.
            resume = str((result or {}).get("session_id") or self.started_id or "")
            resets = self.windows[FIVE_HOUR].resets
            is_late = resets is not None and resets <= clock()
            late, past = (late + 1, past + 1) if is_late else (0, past)
            by_hand = f" To go on by hand: claude --resume {resume}" if resume else ""
            why = (
                f"a session may be cut {plural(CUTS, 'time')}.{by_hand}" if cuts - past > CUTS
                else f"its reset time is unknown.{by_hand}" if resets is None
                else "its session id is unknown" if not resume
                else f"its reset time was past {plural(LATE_CUTS, 'time')} in a row.{by_hand}" if late >= LATE_CUTS
                else ""
            )  # fmt: skip
            if why:
                self.finish(number, step, spent, why, before, cuts=cuts)
                return "failed"
            if is_late:
                self.say(
                    f"Session {number} was cut by the 5-hour limit. Its reset time {hour(resets)} is past, so the run"
                    f" waits {plural(LATE_MINUTES, 'minute')}.{by_hand}"
                )
                end = clock() + LATE_MINUTES * 60
            else:
                self.say(f"Session {number} was cut by the 5-hour limit. The run waits for its reset at {hour(resets)}.{by_hand}")
                end = resets + 60
            try:
                self.sleep_until(end)
            except KeyboardInterrupt:
                self.interrupted(number, step, spent, before, cuts)
                raise
            held = self.weekly(step, headroom=False)
            if held:
                why = f"{held}. To go on by hand: claude --resume {resume}"
                self.finish(number, step, spent, why, before, cuts=cuts)
                self.stopping = f"session {number} failed after the wait: {why}"
                return "failed"
            self.say(f"Session {number} goes on after the reset.")
            prompt = self.goal if step == "build" else RESUME_PROMPT  # a build sets its goal again

    def settle(
        self,
        number: int,
        step: str,
        entry: str,
        before: State,
        result: dict | None,
        code: int,
        err: str,
        spent: float,
        cuts: int,
        failed: bool,
    ) -> str:
        """The end of a session, or of a part that may end it: its checks and report, against the state before the
        session. With `--ask`, the question to the owner: "answered" when `self.answer` holds a reply to send."""
        if failed:
            said = "" if result is None else str(result.get("result") or "")
            words = judge.collapse(said or err or " ".join(self.other))[:RESULT_CHARACTERS]
            why = (
                "it ended without a result" if result is None
                else f"it failed with exit code {code}" if code
                else "it failed with an error"
            )  # fmt: skip
            self.finish(number, step, spent, f"{why}: {words}" if words else why, before, result, cuts)
            return "failed"
        status = git(*STATUS)
        tracked, untracked = split_status(status or "")
        new = sorted(set(untracked) - self.untracked)
        if status is None or tracked:
            why = "it left uncommitted changes in " + ", ".join(tracked or ["files"])
            self.finish(number, step, spent, why, before, result, cuts)
            return "failed"
        if new:
            self.finish(number, step, spent, f"it left new untracked files: {', '.join(new)}", before, result, cuts)
            return "failed"

        after = read_state()
        reply = reply_lines(result)
        said = design_report(result)  # its sentence: "decided D70: ..." and the like
        mine = unmarked(entry)
        added = new_entries(before, after)
        verdict, word = "ok", ""
        if step == "build":
            closed = len(before.items) - len(after.items)
            if reply and reply[-1] == WAITS:
                outcome, verdict = "it waits for you", "waits"
                resume = str(result.get("session_id") or self.started_id or "")
                handed = [unmarked(one) for one in added if "[design]" in marks(one) and unmarked(one)]
                self.waits.append(Wait(number, resume, question(reply[:-1]), reply[:-1], handed, before.head == after.head))
            elif closed > 0:
                outcome = f"{plural(closed, 'item')} closed"
            else:
                outcome, verdict = "no item closed", "no progress"
        elif step == "triage":
            handled = len(fresh(before.entries)) - len(fresh(after.entries))
            if handled > 0:
                outcome = f"{plural(handled, 'entry', 'entries')} handled"
            else:
                outcome, verdict = "no entry handled", "no progress"
        else:
            now = next((other for other in after.entries if unmarked(other).startswith(mine)), None)
            if now is None:
                word = "parked" if said.startswith("parked") else "decided"
            elif "[draft]" in marks(now):
                word = "draft"
            else:
                word, verdict = "the entry is unchanged", "unchanged"
                self.skipped.add(mine)
            outcome = said if verdict == "ok" and said.split(" ")[0] == word else f"{word}. {said}" if said else word
        answers = self.answer_waits(number, mine) if word == "decided" else []
        self.finish(number, step, spent, outcome, before, result, cuts, answers)
        if verdict == "waits" and self.ask and self.waits[-1].session_id:
            self.answer = self.pause(self.waits[-1])
            if self.answer:
                return "answered"
        texts_added = [unmarked(one) for one in added]
        if step == "design":
            self.held.update(texts_added)
            if said.partition(" ")[0].rstrip(":") in DESIGN_ENDS:
                self.designs.append(self.roles)
        if verdict == "waits":
            old = {item.text for item in before.items}
            changed = {item.key for item in after.items if item.text not in old}
            self.blocked |= changed or {item.key for item in after.items}  # if none, it could do nothing in any of them
            self.handover += texts_added
        elif word == "decided" and any(same_entry(mine, text) for text in self.handover):
            self.blocked, self.handover = set(), []
        elif word == "decided":  # the items that name the entry can go on (D182)
            self.blocked -= {item.key for item in before.items if waited_for(entry, [item])}
        return verdict

    def answer_waits(self, number: int, entry: str) -> list[str]:
        """Take an entry that design session `number` decided off the builds that handed it over. A build with none left
        is answered (D178). One line for each such build."""
        lines = []
        for place, wait in enumerate(self.waits):
            left = [text for text in wait.handed if not same_entry(entry, text)]
            if wait.handed and not left:
                wait = wait._replace(answered=number)
                lines.append(f"Session {wait.number} no longer waits: session {number} decided what it handed over.")
            self.waits[place] = wait._replace(handed=left)
        return lines

    def pause(self, wait: Wait) -> str:
        """Ask the owner what a build asks, and stand still: the answer, or nothing after Enter or at the time limit."""
        self.say(f"Session {wait.number} asks: {wait.question}")
        self.say(f"Answer, or Enter to go on ({ASK_MINUTES} minutes):")
        self.view("clear")  # the owner types on the row of the status line
        answer = read_answer(ASK_MINUTES)
        if answer:
            self.say(f"You answered: {answer}", console=False)
        return answer

    def sessions(self) -> tuple[int, str]:
        """Sessions in turn until a stop rule holds: the exit code, and why the run stopped."""
        unchanged = 0  # design sessions in a row that left their entries as they were
        while True:
            self.check_key()
            if self.stop_asked:  # after a session, or with none yet: the other stop rules of a session came first
                self.next = self.next_step()
                return 0, "you pressed Ctrl+X"
            step, entry = choose_step(judge.read_text("TODO.md"), self.skipped, self.blocked, self.held)
            if step == "end":
                self.next = NO_PLAN_WORK
                return 0, entry
            held = self.check(step)
            if held and held[0] == "wait":
                self.wait(held[1])
                continue
            if held:
                return 0, held[1]
            number = len(self.done) + 1
            self.running = number
            try:
                verdict = self.session(number, step, entry)
            finally:
                self.running = 0
            if verdict == "failed":
                return 1, self.stopping or f"session {number} failed"
            unchanged = unchanged + 1 if verdict == "unchanged" else 0
            if verdict == "no progress" or unchanged == 2:
                return 1, "no progress"
            if len(self.done) == self.limit:
                self.next = self.next_step()
                return 0, f"it started {plural(self.limit, 'session')}, the most you allowed"

    def next_step(self) -> str:
        """The step that the run would take now, as a sentence, with the entry of a design in full."""
        todo = judge.read_text("TODO.md")
        step, entry = choose_step(todo, self.skipped, self.blocked, self.held)
        if step == "end":
            return f"Nothing is left for a next step: {entry}."
        if step == "build":
            step = f"a build of {plural(len(open_items(todo)), 'open item')}"
        elif step == "triage":
            new = len(fresh(judge.read_marked_entries(todo)))
            step = f"a triage of {plural(new, 'new queue entry', 'new queue entries')}"
        else:
            step = f"the design of this entry: {entry}"
        return sentence(f"The next step would be {step}")

    def say_waiting(self) -> None:
        """The list at the very end of the run: the builds that wait, the drafts, then the items that wait for his word.

        Of the builds that found nothing to do, only the latest is listed, with a line that names the others (D181)."""
        todo = judge.read_text("TODO.md")
        waits = [wait for wait in self.waits if not wait.answered]
        *hidden, latest = [wait.number for wait in waits if wait.idle] or [0]
        waiting = [
            (
                f"Session {wait.number}: {wait.question}",
                [resume_line(wait.session_id)] + ([also_idle(hidden)] if hidden and wait.number == latest else []),
            )
            for wait in waits
            if wait.number not in hidden
        ] + [
            (f"Draft: {first_sentence(unmarked(entry))}", ["/brainstorming"])
            for entry in judge.read_marked_entries(todo)
            if "[draft]" in marks(entry)
        ]
        later = sum(1 for found in open_items(todo) if NOT_YET.match(found.text))
        self.say("Waits for you:" if waiting or later else "Nothing waits for you.")
        for head, lines in waiting:
            self.say(f"- {head}", hang="  ")
            for line in lines:
                self.say(line, indent="  ")
        if later:
            self.say(f"{plural(later, 'item waits', 'items wait')} until you say so. No session asks about them.")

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
        """The project, the mode and the week line, the cap if any, the plan tier, the four models and efforts, then the
        plan use from the probe, a line when the run makes no lock, and the line of Ctrl+X when the key is on."""
        line = f"{self.week_line}%"
        if self.until == "week":
            mode = f"It runs until the weekly limit reaches {line}, and it waits for each reset of the 5-hour limit."
        else:
            mode = f"It stops at the 5-hour limit, or when the weekly limit reaches {line}."
        cap = f" It starts at most {plural(self.limit, 'session')}." if self.limit else ""
        self.say(f"Run started in {Path.cwd().name}. {mode}{cap}")
        so = "designs use Fable" if is_max(self.tier) else "all sessions use Opus"
        self.say(f"Plan tier: {self.tier or 'unknown'}, so {so}.")
        model = {**self.models, "review": self.models["design"]}
        self.say(
            " ".join(
                f"{label} {model[step].capitalize()} at effort {self.efforts[step]}."
                for label, step in (
                    ("Builds use", "build"), ("Triage uses", "triage"), ("Designs use", "design"), ("Reviews use", "review")
                )
            )
        )
        use = self.plan_use()
        self.say(f"Plan used now: {use}." if use else "Plan used now: unknown. The start probe found no plan numbers.")
        if self.lock is None:
            self.say(NO_LOCK)
        if self.key:
            self.say(KEY_LINE)
        self.say(f"Process id: {os.getpid()}.", console=False)  # watch_loop.py reads it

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
        roles = roles_line(self.designs) if Path(ROLES_LIST).is_file() else ""
        if roles:
            self.say(roles)
        if self.waits:
            self.say("Full replies:", console=False)
        for wait in self.waits:
            state = (
                f"no longer waits: session {wait.answered} decided what it handed over" if wait.answered
                else "waits for you"
            )  # fmt: skip
            self.say(f"- Build in session {wait.number} {state}. Its reply:", hang="  ", console=False)
            for line in wait.reply:
                self.say(line, indent="    ", hang="  ", console=False)
        self.say("What the run did:" if self.done else "What the run did: no session ran.")
        for line, changed in self.done:
            self.say(line)
            self.say_changes(changed)
        last = git("rev-parse", "--short", "HEAD") or ""
        if last and last != self.first:
            self.say(f"Its commits: git log {self.first}..{last}" if self.first else f"Its commits: git log {last}")
        else:
            self.say("No commit in this run.")
        if self.unsaved:
            self.say(f"The report could not be saved in {self.report}: {self.unsaved}")
        else:
            self.say(f"The report is saved in {self.report}")
        self.say_waiting()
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
    if args.ask and not sys.stdin.isatty():
        raise judge.BadInput(NO_CONSOLE)
    efforts: dict[str, str | None] = {"build": effort(args.g_effort, "--g-effort")}
    for name, text, option in (("brainstorming", args.b_effort, "--b-effort"), ("review", args.r_effort, "--r-effort")):
        efforts[name] = None if text is None else effort(text, option)  # None: the plan's default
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
    return Run(limit, args.until, int(line), efforts, pass_line, review_line, claude, goal, untracked, args.ask)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run triage, build and design sessions in turn, each new and headless, until a plan limit."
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
        help="near the 5-hour limit: wait for its reset and go on, also in the middle of a session (week),"
        " or stop before it (5h) (default: week)",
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
        metavar="LEVEL",
        help=f"the effort of triage and design sessions: {levels} (default: triage medium; designs high, on a Max plan"
        " medium)",
    )
    parser.add_argument(
        "--g-effort", default=G_EFFORT, metavar="LEVEL", help=f"the effort of builds: {levels} (default: {G_EFFORT})"
    )
    parser.add_argument(
        "--r-effort",
        metavar="LEVEL",
        help=f"the effort of the review in design sessions: {levels} (default: xhigh, on a Max plan high)",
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
    parser.add_argument(
        "--ask",
        action="store_true",
        help=f"when a build waits, ask you at once and pause up to {ASK_MINUTES} minutes for a one-line answer",
    )
    parser.add_argument(
        "-w",
        "--watch",
        action="store_true",
        help="show live what each session does: the screen of watch_loop.py in this terminal, in place of the plain lines",
    )
    args = parser.parse_args(argv)
    try:
        run = start(args)
    except judge.BadInput as problem:
        print(problem, file=sys.stderr)
        return 2
    tier = read_tier(CONFIG)  # before the probe: no model call
    try:
        run.probe()
    except KeyboardInterrupt:
        print("stopped by Ctrl+C before the first session", file=sys.stderr)
        return 1
    run.choose(tier)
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
        with hold_lock(run.lock):
            if args.watch:
                run.watch()
            return run.loop()
    finally:
        keep_awake(False)
        run.view("clear")


if __name__ == "__main__":
    sys.exit(main())
