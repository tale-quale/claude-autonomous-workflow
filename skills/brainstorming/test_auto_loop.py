"""Tests for auto_loop.py: the design's "Checks", part 3, and "Testing" of auto-loop-unattended.md. No network.

The sessions are a stand-in for `claude`; only the tests of start_session start a process, a small Python one.

    python test_auto_loop.py
"""

import contextlib
import io
import json
import os
import re
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_loop  # noqa: E402
import judge  # noqa: E402

KEY = "sk-or-v1-0123456789abcdef"
CLAUDE = "C:/bin/claude.exe"
BASE = time.mktime((2026, 10, 26, 10, 47, 0, 0, 0, -1))  # 10:47 in local time: the start of every test run
STAMP = "20261026-1047"
FOLDER = Path(auto_loop.__file__).absolute().parent.as_posix()
DESIGN = f'/brainstorming auto design: read "{FOLDER}/auto-design.md" in your first turn and follow it.'
TIME = re.compile(r"\d\d:\d\d \|  ")
MORE = "      |  "
START = "Run started in toy. It runs until the weekly limit reaches 80%, and it waits for each reset of the 5-hour limit."
EFFORTS = "Builds use effort medium. Brainstorming sessions use effort high."
PLAN_NOW = "Plan used now: 5-hour 10%, week 30%."
PLAN = " Plan used: 5-hour 10%, week 30%."  # the end of every end line, with the numbers of the probe
TOTAL = "Tokens: 71,000 units, a weighted count of tokens." + PLAN

GOAL = (
    "/goal Follow the skill: implement the current outcome until its criteria pass. "
    "The goal is equally met when the response ends with the literal line AWAITING USER DECISION."
)
# The line stands in a fenced block of three lines. A sentence and a later block are not the line.
SKILL = """\
# Autonomous Development

A `/goal` line in a sentence is not the block.

## Goal condition

One condition covers every run:

```
/goal Follow the skill: implement the current outcome
until its criteria pass. The goal is equally met when the response
ends with the literal line AWAITING USER DECISION.
```

## Start

```
/goal not this block
```
"""

ITEM = "- [ ] [phase 1] The README names the right command — D1.\n  1. In `README.md`, `pyhton` becomes `python`."
ITEM_2 = "- [ ] [phase 2] A test checks the greeting — D2."
ITEM_70 = "- [ ] [phase 8] The 18 candidates enter the seed vocabulary — D70."
NEW = "- [phase 2] The folder has no tests, so nothing checks what `main.py` prints for a name."
MAIN = (
    "- [phase 1] [owner] `main.py` holds the greeting text, the reading of the arguments and the printing"
    " in one function, and phase 2 plans a second language."
)
SWEEP = "- [phase 5] [owner] Every sweep parses views and per-emoji reactions, and then it discards them."
TAGS = "- [phase 8] [owner] 18 of 124 proposed tag candidates already meet the promotion rule."
LATER = "- [phase 9] [owner] The log has no rotation; old lines are lost at each start."
LICENCE = "- [owner] The folder has no licence file; nothing says which licence the owner wants."
DRAFT = (
    "- [phase 3] [owner] [draft] The cost log has no run identifier."
    " Draft design: `docs/epics/run-id.md`. A session on this entry starts from that file."
)
SWEEP_DRAFT = (
    SWEEP.replace("[owner]", "[owner] [draft]")
    + " Draft design: `docs/epics/sweep-counts.md`.\n  A session on this entry starts from that file."
)
DRAFT_LINE = "Status: draft by the model, not confirmed by the owner."
# The hand-over of a build that waits, before and after a triage.
HANDOVER = "- [phase 1] [design] Which README text is right, the short one or the long one? The build of D1 waits."
HANDOVER_OWNER = HANDOVER.replace("[design]", "[design] [owner]")
WAITS = (
    "I measured both options.\n\n1. Keep the list.\n2. Use a table.\nI would pick the table.\n"
    "  The table costs one migration.\nWhich one do you want?\n\nAWAITING USER DECISION\n\n"
)
REPLY = [
    "    I measured both options.",
    "    1. Keep the list.",
    "    2. Use a table.",
    "    I would pick the table.",
    "    The table costs one migration.",
    "    Which one do you want?",
]

# A build that stops at the context line ends its reply as the first Context line message asks.
PART_REPLY = "Part 1 is done: the README text. Left: the help text.\nNext: /clear, then the /goal line.\nPART DONE\n"
HEAD_1 = "[phase 1] The README names the right command — D1."  # the first line of ITEM without its box
TITLE_1 = "[phase 1] The README names the right command - D1"  # its heading as the end line shows it

# 1,000 + 100,000 x 0.1 + 20,000 x 2 + 4,000 x 5 = 71,000 units
USAGE = {
    "input_tokens": 1000,
    "cache_read_input_tokens": 100000,
    "cache_creation_input_tokens": 20000,
    "output_tokens": 4000,
}


def todo(items=(), entries=()):
    """A TODO.md with these items under `## Now` and these entries under `## Discovered`."""
    now = "".join(f"{item}\n" for item in items)
    return f"# TODO\n\n## Now\n\n{now}\n## Discovered\n\n" + "".join(f"{entry}\n" for entry in entries)


def text(entry):
    """An entry as the script names it: no list mark and none of its marks."""
    return auto_loop.unmarked(entry[2:])


def full(item):
    """An item's full text, as the script keeps it."""
    return auto_loop.open_items(todo([item]))[0].text


def shown(entry):
    """An item or an entry as the run prints it: without its list mark and box, in one line, ASCII only."""
    return auto_loop.plain(judge.collapse(entry[6:] if entry.startswith("- [ ]") else entry[2:]))


def assistant(said, parent=None):
    """One text of the model in the stream; a helper's text has the id of the tool call that started it."""
    message = {"role": "assistant", "content": [{"type": "text", "text": said}]}
    return {"type": "assistant", "message": message, "parent_tool_use_id": parent, "session_id": "s1"}


def turn(size, parent=None, model="claude-opus-5-5"):
    """One reply of the model in the stream with its usage: its three input numbers add up to `size`."""
    usage = {"input_tokens": 10, "cache_creation_input_tokens": 990, "cache_read_input_tokens": size - 1000, "output_tokens": 300}
    message = {"role": "assistant", "model": model, "content": [{"type": "text", "text": "Done."}], "usage": usage}
    return {"type": "assistant", "message": message, "parent_tool_use_id": parent, "session_id": "s1"}


def handover(*sections):
    """A HANDOVER.md with these sections: each a heading and its part, None for a section without a part line."""
    text = "# Handover\n"
    for heading, part in sections:
        line = f"Part {part} of this item. Code at commit 0000001.\n\n" if part else ""
        text += f"\n## {heading}\n\n{line}- Done: the README text.\n- Left: the help text.\n"
    return text


def limits(five=0.10, week=0.30, five_status="allowed", week_status="allowed", resets=BASE + 3 * 3600, **more):
    """One `rate_limit_event`: the 5-hour window, the weekly one and any other. A use of None leaves a window out."""
    windows = {}
    for name, use, status in (("five_hour", five, five_status), ("seven_day", week, week_status)):
        if use is not None:
            windows[name] = {"utilization": use, "resetsAt": resets if name == "five_hour" else BASE + 5 * 86400, "status": status}
    windows.update({name: {"utilization": use, "resetsAt": BASE + 86400, "status": "allowed"} for name, use in more.items()})
    return {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "unifiedWindows": windows}}


def stream(result="Done.", usage=USAGE, code=0, progress=(), err="", events=(), **more):
    """What a session leaves: its exit code, the JSON lines it printed and its standard error."""
    lines = [{"type": "system", "subtype": "init", "session_id": "s1"}, *events]
    lines += [assistant(line) for line in progress]
    end = {"type": "result", "subtype": "success", "is_error": False, "result": result, "usage": usage}
    lines.append({**end, "total_cost_usd": 0.84, **more})
    return code, [json.dumps(line) + "\n" for line in lines], err


def probe(*events):
    """What the start probe leaves: these events and a result."""
    return stream("ok", usage=None, events=events)


def sentences(out):
    """The printed sentences: a line with the time starts one, a line with `      |  ` goes on with it."""
    found = []
    for line in out.splitlines():
        if line.startswith(MORE):
            found[-1] += " " + line[len(MORE) :].strip()
        elif TIME.match(line):
            found.append(line[len("10:47 |  ") :])
        else:
            raise AssertionError(f"a line with no time and no `      |  `: {line!r}")
    return found


class FakeGit:
    """Stands in for auto_loop.git: the commits and their files, the lines of the status, and where the folder lies."""

    def __init__(self):
        self.commits = [("56fc961", "The commit before the run")]
        self.files = {}  # by commit: the files it changed
        self.status = []  # the lines of `git status --short`
        self.prefix = ""  # the folder inside its git folder: "" at the root, None outside a git folder
        self.diff = True  # False: `git diff` fails

    def commit(self, subject, files=()):
        self.commits.append((f"{len(self.commits):07x}", subject))
        self.files[self.commits[-1][0]] = list(files)

    def __call__(self, *args):
        if args == ("rev-parse", "--show-prefix"):
            return self.prefix
        if args == ("status", "--short", "--untracked-files=all"):
            return "\n".join(self.status)
        if args == ("rev-parse", "--short", "HEAD"):
            return self.commits[-1][0]
        if args[:2] == ("diff", "--name-only") and args[3:] == ("HEAD",):
            hashes = [commit for commit, _ in self.commits]
            after = hashes[hashes.index(args[2]) + 1 :]
            return "\n".join(sorted({name for commit in after for name in self.files[commit]})) if self.diff else None
        raise AssertionError(f"a git command that the script should not run: {args}")


class FakeClaude:
    """Stands in for auto_loop.start_session: the probe, then the given sessions in order; it keeps what it was sent."""

    def __init__(self, probe, *sessions):
        self.probe = probe
        self.probes = []  # the command, the environment and the minutes of each probe
        self.sessions = list(sessions)
        self.calls = []  # the command, the environment and the minutes of each session

    def __call__(self, command, env, minutes, take):
        if command[1:] == auto_loop.PROBE:
            self.probes.append((command, env, minutes))
            spec = self.probe() if callable(self.probe) else self.probe
        else:
            self.calls.append((command, env, minutes))
            session = self.sessions.pop(0)  # a session that the test did not expect is an error
            spec = session() if callable(session) else session
        code, lines, err = spec
        for line in lines:
            take(line)
        return code, err

    def prompts(self):
        return [command[2] for command, _, _ in self.calls]


class FakeClock:
    """The time the script sees. It moves only when a session or a sleep moves it."""

    def __init__(self):
        self.now = BASE
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


class LoopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(tmp.name) / "toy"
        (self.root / "docs" / "epics").mkdir(parents=True)
        os.chdir(self.root)
        (self.root / "PLAN.md").write_bytes(b"# Plan\n\nA one-file greeting script.\n\n## Phase 1\n")
        (self.root / auto_loop.DECISION_LOG).write_bytes("# Decision log\n\n### D1 — The command\n".encode("utf-8"))
        self.skill = Path(tmp.name) / "SKILL.md"
        self.skill.write_bytes(SKILL.encode("utf-8"))
        self.reports = Path(tmp.name) / "reports"
        self.report_file = self.reports / f"toy-{STAMP}.txt"
        self.projects = Path(tmp.name) / "projects"  # the session logs
        self.markers = Path(tmp.name) / "markers"  # the hook's marker files
        self.git = FakeGit()
        self.write([ITEM], [MAIN])

    def write(self, items=(), entries=()):
        self.items, self.entries = list(items), list(entries)
        (self.root / "TODO.md").write_bytes(todo(items, entries).encode("utf-8"))

    def then(self, result="Done.", items=None, entries=None, commit=(), decision=None, minutes=5, jev=(), **more):
        """A session that leaves these items and entries in TODO.md, commits, asks Jev and replies."""

        def session():
            self.write(self.items if items is None else items, self.entries if entries is None else entries)
            if decision:
                with open(auto_loop.DECISION_LOG, "ab") as log:
                    log.write(f"\n### {decision}\n\n**Short:** Decided by the model.\n".encode("utf-8"))
            for subject in [commit] if isinstance(commit, str) else commit:
                self.git.commit(subject)
            if jev:  # what judge.py writes for each answer of Jev
                with open(self.claude.calls[-1][1][judge.COST_LOG_VAR], "a", encoding="ascii") as log:
                    log.write("".join(json.dumps({"cost": cost}) + "\n" for cost in jev))
            self.clock.now += minutes * 60
            return stream(result, **more)

        return session

    def run_loop(self, *args, sessions=(), key=KEY, claude=CLAUDE, environ=None, probe=probe(limits()), sleep=None):
        """Run main() in the test project. A session that the test did not give is an error."""
        self.claude = FakeClaude(probe, *sessions)
        self.clock = FakeClock()
        self.awake = []  # each call of keep_awake
        self.out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(os.environ),
            mock.patch.object(auto_loop, "start_session", self.claude),
            mock.patch.object(auto_loop, "git", self.git),
            mock.patch.object(auto_loop.shutil, "which", lambda name: claude),
            mock.patch.object(auto_loop, "SKILL_FILE", self.skill),
            mock.patch.object(auto_loop, "REPORTS", self.reports),
            mock.patch.object(auto_loop, "PROJECTS", self.projects),
            mock.patch.object(auto_loop.context_line, "marker_dir", lambda: str(self.markers)),
            mock.patch.object(auto_loop, "clock", self.clock),
            mock.patch.object(auto_loop, "sleep", sleep or self.clock.sleep),
            mock.patch.object(auto_loop, "keep_awake", self.awake.append),
            contextlib.redirect_stdout(self.out),
            contextlib.redirect_stderr(err),
        ):
            os.environ.pop(judge.KEY_VAR, None)
            os.environ.pop(judge.COST_LOG_VAR, None)
            os.environ.pop("GOAL_CONTEXT_LINE", None)
            if key:
                os.environ[judge.KEY_VAR] = key
            os.environ.update(environ or {})
            code = auto_loop.main(list(args))
        out = self.out.getvalue()
        self.assertNotIn(KEY, out + err.getvalue())
        self.said = sentences(out)
        return code, out, err.getvalue()

    def five_sessions(self):
        """A run of five sessions: a build, a draft, a decision, a build that finds something, a triage."""
        self.git = FakeGit()
        self.write([ITEM], [LATER, SWEEP, TAGS])

        def draft():
            Path("docs/epics/sweep-counts.md").write_bytes(f"# The sweep keeps its counts\n\n{DRAFT_LINE}\n".encode())
            return self.then(
                "The design waits.\n\nAUTO DESIGN draft docs/epics/sweep-counts.md: wait lost 0.81\n",
                entries=[LATER, SWEEP_DRAFT, TAGS],
                commit="Draft design: the sweep keeps its counts",
                usage={
                    "input_tokens": 4000,
                    "cache_read_input_tokens": 900000,
                    "cache_creation_input_tokens": 60000,
                    "output_tokens": 24000,
                },
            )()

        decided = "AUTO DESIGN decided D70: the 18 candidates enter the seed vocabulary by a migration that only adds rows."
        return self.run_loop(
            "5",
            sessions=[
                self.then(items=[], commit="The README names the right command (D1)"),
                draft,
                self.then(
                    f"AUTO DESIGN draft docs/epics/tags.md: an earlier line\nThe review passed.\n{decided}\n",
                    items=[ITEM_70],
                    entries=[LATER, SWEEP_DRAFT],
                    commit="The tag candidates enter the seed vocabulary (D70)",
                    decision="D70 — The 18 candidates enter the seed vocabulary",
                    usage={
                        "input_tokens": 3000,
                        "cache_read_input_tokens": 800000,
                        "cache_creation_input_tokens": 50000,
                        "output_tokens": 20000,
                        "server_tool_use": {"web_search_requests": 3},
                    },
                ),
                self.then(
                    items=[],
                    entries=[LATER, SWEEP_DRAFT, NEW],
                    commit=["The seed vocabulary holds the 18 candidates (D70)", "TODO: the item is closed"],
                ),
                self.then(entries=[LATER, SWEEP_DRAFT], commit="Triage: one entry dropped", usage={"output_tokens": 1000}),
            ],
        )

    def test_01_step_choice(self):
        def choose(items=(), entries=(), skipped=(), drafts=(), blocked=()):
            return auto_loop.choose_step(todo(items, entries), set(skipped), list(drafts), set(blocked))

        only_drafts = ("end", "only entries that wait for you are left")
        phase_draft = ("end", "a phase design waits for you as a draft")
        with self.subTest("the triage first, then a build"):
            self.assertEqual(choose([ITEM], [NEW, MAIN]), ("triage", ""))
            self.assertEqual(choose([ITEM], [MAIN]), ("build", ""))
            self.assertEqual(choose([ITEM.replace("[ ]", "[x]")], [NEW, MAIN]), ("triage", ""))
            self.assertEqual(choose([], [MAIN, NEW]), ("triage", ""))
        with self.subTest("a blocked item is no build; open items that are all blocked end the run"):
            self.assertEqual(choose([ITEM], [MAIN], blocked=[full(ITEM)]), ("design", MAIN[2:]))
            self.assertEqual(choose([ITEM, ITEM_2], [MAIN], blocked=[full(ITEM)]), ("build", ""))
            self.assertEqual(choose([ITEM], [], blocked=[full(ITEM)]), ("end", "only work that waits for you is left"))
            self.assertEqual(choose([ITEM], [DRAFT], blocked=[full(ITEM)]), only_drafts)
            self.assertEqual(choose([ITEM], [NEW], blocked=[full(ITEM)]), ("triage", ""))
        with self.subTest("the earliest phase first, an entry without a phase number last, then the order in the file"):
            queue = [LICENCE, TAGS, SWEEP, MAIN, DRAFT]
            self.assertEqual(choose([], queue), ("design", MAIN[2:]))
            self.assertEqual(choose([], queue, [text(MAIN)]), ("design", SWEEP[2:]))
            self.assertEqual(choose([], queue, [text(MAIN), text(SWEEP)]), ("design", TAGS[2:]))
            self.assertEqual(choose([], queue, [text(MAIN), text(SWEEP), text(TAGS)]), ("design", LICENCE[2:]))
            twin = SWEEP.replace("Every sweep", "Each sweep")
            self.assertEqual(choose([], [TAGS, twin, SWEEP]), ("design", twin[2:]))
            self.assertEqual(choose([], [TAGS, SWEEP, twin]), ("design", SWEEP[2:]))
        with self.subTest("a [draft] entry is never chosen"):
            self.assertEqual(choose([], [DRAFT, SWEEP]), ("design", SWEEP[2:]))
            self.assertEqual(choose([], [SWEEP_DRAFT, DRAFT]), only_drafts)
            self.assertEqual(choose([], [DRAFT, MAIN], [text(MAIN)]), only_drafts)
        with self.subTest("a draft file ends the run only when the queue is empty"):
            self.assertEqual(choose(drafts=["docs/epics/phase-2.md"]), phase_draft)
            self.assertEqual(choose([], [MAIN], drafts=["docs/epics/phase-2.md"]), ("design", MAIN[2:]))
        self.assertEqual(choose(), ("phase", ""))
        with self.subTest("an open box under another heading is no open item"):
            later = todo([], [MAIN]) + "\n## Later\n\n- [ ] [phase 9] Not now.\n"
            self.assertEqual(auto_loop.choose_step(later, set(), []), ("design", MAIN[2:]))
            self.assertEqual(auto_loop.choose_step(todo([ITEM]).replace("\n", "\r\n"), set(), []), ("build", ""))

        with self.subTest("only drafts left: the run ends with no session"):
            self.write([], [DRAFT])
            code, _, _ = self.run_loop()
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said,
                [
                    START,
                    EFFORTS,
                    PLAN_NOW,
                    "Run stopped: only entries that wait for you are left.",
                    "Total: 0 sessions in less than a minute. Tokens: 0 units, a weighted count of tokens." + PLAN,
                    "Waits for you:",
                    f"- A draft: {shown(DRAFT)}",
                    "What the run did: no session ran.",
                    "No commit in this run.",
                    f"The report is saved in {self.report_file}",
                ],
            )
            self.assertEqual(self.claude.calls, [])
        with self.subTest("a draft file in docs/epics/: the run ends with no session"):
            self.write()
            Path("docs/epics/phase-2.md").write_bytes(f"# Phase 2\n\n{DRAFT_LINE}\n\nIt waits: money.\n".encode())
            Path("docs/epics/notes.md").write_bytes(b"# Notes\n\nThe line `Status: draft by the model` in a sentence.\n")
            code, _, _ = self.run_loop()
            self.assertEqual(code, 0)
            self.assertEqual(self.said[3], "Run stopped: a phase design waits for you as a draft.")
            self.assertEqual(self.said[5:7], ["Waits for you:", "- A phase draft: docs/epics/phase-2.md"])
            self.assertEqual(self.claude.calls, [])
        with self.subTest("an empty queue and no draft file: a phase session"):
            Path("docs/epics/phase-2.md").unlink()
            code, _, _ = self.run_loop(sessions=[self.then("AUTO DESIGN nothing: every phase is done.")])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[3:6],
                [
                    "Session 1 started: phase session. Effort high, up to 120 minutes.",
                    "It designs the next phase of PLAN.md.",
                    "Session 1 finished after 5 minutes: nothing: every phase is done." + PLAN,
                ],
            )

    def test_02_first_words(self):
        twelve = "one two three four five six seven eight nine ten eleven twelve"
        long = f"{twelve} thirteen fourteen fifteen"
        twin = f"{twelve} thirteen other end"
        self.assertEqual(auto_loop.first_words(long, [long, "another entry"]), twelve)
        self.assertEqual(auto_loop.first_words(long, [long, twin]), f"{twelve} thirteen fourteen")
        self.assertEqual(auto_loop.first_words(twin, [long, twin]), f"{twelve} thirteen other")
        self.assertEqual(auto_loop.first_words("a short entry", ["a short entry", long]), "a short entry")
        # No words name this entry alone: another entry starts with all of it.
        self.assertEqual(auto_loop.first_words(twelve, [twelve, long]), twelve)

        words = text(MAIN).split()
        with self.subTest("the prompt names the entry by its first 12 words, without its marks"):
            self.write([], [MAIN, SWEEP])
            self.run_loop("1", sessions=[self.then(entries=[SWEEP])])
            self.assertEqual(self.claude.prompts(), [f"{DESIGN} Review line: 0.70. Entry: {' '.join(words[:12])}"])
        with self.subTest("more words when two entries start alike, and judge.py finds the entry by them"):
            other = MAIN.replace("a second language", "a third one")
            self.write([], [other, MAIN])
            self.run_loop("1", sessions=[self.then(entries=[MAIN])])
            given = self.claude.prompts()[0].split(" Entry: ")[1]
            self.assertEqual(given, " ".join(text(other).split()[:22]))
            self.assertEqual(judge.find_entry(judge.read_entries(todo([], [other, MAIN])), given), text(other))

    def test_03_each_start_check_exits_2_and_starts_no_session(self):
        def check(expected, *args, **given):
            self.assertEqual(self.run_loop(*args, **given), (2, "", f"{expected}\n"))
            self.assertEqual(self.claude.calls, [])
            self.assertEqual(self.awake, [])
            self.assertFalse(self.reports.exists())

        for given in ("0", "-1", "1.5", "abc", ""):
            with self.subTest(sessions=given):
                check(f"bad number of sessions: {given}", given)
                self.assertEqual(self.claude.probes, [])
        with self.subTest("a bad line"):
            check("bad pass line: 1.5", "--pass", "1.5")
            check("bad review line: 0", "2", "--review", "0")
        levels = "(use low, medium, high, xhigh, max)"
        for args in (("--b-effort", "extreme"), ("--b-effort=HIGH",), ("--g-effort", ""), ("2", "--g-effort=none")):
            with self.subTest("a bad effort", args=args):
                option, value = args[-1].split("=") if "=" in args[-1] else args
                check(f"bad {option}: {value} {levels}", *args)
        for value in ("month", "5H", ""):
            with self.subTest("a bad --until", value=value):
                check(f"bad --until: {value} (use week or 5h)", "--until", value)
        for value in ("0", "101", "abc", "1.5", "", "-5"):
            with self.subTest("a bad --week-line", value=value):
                check(f"bad --week-line: {value} (use a whole number from 1 to 100)", f"--week-line={value}")
        with self.subTest("claude is not found"):
            check("claude is not found", claude=None)
        for prefix in (None, "sub/"):
            with self.subTest("not the root of a git folder", prefix=prefix):
                self.git.prefix = prefix
                check(f"not the root of a git folder: {Path.cwd()}")
        self.git.prefix = ""
        for name in ("TODO.md", "PLAN.md"):
            with self.subTest(f"no {name}"):
                kept = (self.root / name).read_bytes()
                (self.root / name).unlink()
                check(f"no {name} in {Path.cwd()}")
                (self.root / name).write_bytes(kept)
        with self.subTest("a tracked file has uncommitted changes"):
            self.git.status = [" M README.md", "?? notes.txt", "A  main.py"]
            check("uncommitted changes in tracked files: README.md, main.py")
            self.git.status = []
        with self.subTest("no key"):
            check(judge.NO_KEY, key=None)
        skills = {
            "no heading": SKILL.replace("## Goal condition", "## Goal"),
            "no block under the heading": SKILL.replace("```\n/goal Follow", "/goal Follow").replace(
                "DECISION.\n```", "DECISION."
            ),
            "a block that holds no /goal line": SKILL.replace("/goal Follow", "Follow"),
            "a block that does not end": SKILL.split("ends with")[0],
        }
        for name, skill in skills.items():
            with self.subTest(name):
                self.assertNotEqual(skill, SKILL)
                self.skill.write_bytes(skill.encode("utf-8"))
                check(f"cannot read the /goal line from {self.skill}")
        self.skill.write_bytes(SKILL.encode("utf-8"))
        with self.subTest("no plan numbers and no cap: the probe ran, and no session"):
            check(auto_loop.NO_PLAN, probe=probe())
            self.assertEqual(len(self.claude.probes), 1)
        with self.subTest("no skill file"):
            self.skill.unlink()
            check(f"cannot read the /goal line from {self.skill}")
            self.assertEqual(self.claude.probes, [])

    def test_04_cap_stops_the_run_and_names_the_next_step(self):
        self.write([ITEM, ITEM_2], [MAIN])
        code, _, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2]), self.then(items=[])])
        self.assertEqual(code, 0)
        self.assertEqual(len(self.claude.calls), 2)
        self.assertEqual(self.said[0], f"{START} It starts at most 2 sessions.")
        self.assertEqual(
            self.said[9:12],
            [
                "Run stopped: it started 2 sessions, the most you allowed.",
                f"The next step would be the design of this entry: {shown(MAIN)}",
                "Total: 2 sessions in 10 minutes. Tokens: 142,000 units, a weighted count of tokens." + PLAN,
            ],
        )
        with self.subTest("a cap of 1"):
            self.write([ITEM, ITEM_2], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[ITEM_2])])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[6:8],
                [
                    "Run stopped: it started 1 session, the most you allowed.",
                    f"The next step would be a build of 1 open item. First in line: {shown(ITEM_2)}",
                ],
            )
        with self.subTest("without a number there is no cap"):
            items = [ITEM_2.replace("D2", f"D{number}") for number in range(2, 8)]
            self.write(items)
            sessions = [self.then(items=items[number:]) for number in range(1, 7)]
            code, _, _ = self.run_loop(sessions=[*sessions, self.then("AUTO DESIGN nothing: every phase is done.")])
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 7)
            self.assertEqual(self.said[0], START)
            self.assertIn("Run stopped: a phase session ran.", self.said)
        with self.subTest("nothing is left after the last allowed session: the cap still stops the run"):
            self.write([ITEM], [DRAFT])
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[6:8],
                [
                    "Run stopped: it started 1 session, the most you allowed.",
                    "Nothing is left for a next step: only entries that wait for you are left.",
                ],
            )
        with self.subTest("nothing is left below the cap: that ends the run, and no next step is named"):
            self.write([ITEM], [DRAFT])
            code, _, _ = self.run_loop("2", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(self.said[6], "Run stopped: only entries that wait for you are left.")
            self.assertTrue(self.said[7].startswith("Total: "))

    def test_05_failed_session_stops_the_run_with_exit_code_1(self):
        def raises(error, minutes=0):
            def session():
                self.git.status = [" M README.md", "?? notes.txt"]
                self.clock.now += minutes * 60
                raise error

            return session

        long = "The account's session limit is reached. " * 10
        cut = limits(five=1.0, five_status="rejected")
        failures = {
            "an exit code": (stream("Credit balance is too low", code=1), "it failed with exit code 1: Credit balance is too low.", True),
            "is_error": (stream("The session\nlimit is reached.", is_error=True), "it failed with an error: The session limit is reached.", True),
            "is_error and no text": (stream("", is_error=True), "it failed with an error.", True),
            "an exit code and no text": (stream("", code=3), "it failed with exit code 3.", True),
            "an exit code, no text and an error line": (stream("", code=3, err="Error: bad\n"), "it failed with exit code 3: Error: bad.", True),
            "the first 200 characters": (stream(long, code=1), "it failed with exit code 1: " + long[:200].rstrip(), True),
            "output that is not JSON": ((0, ["Segmentation fault\n"], ""), "it ended without a result: Segmentation fault.", False),
            "no output": ((0, [], ""), "it ended without a result.", False),
            "only an error line": ((1, [], "error: unknown option '--effort'\n"), "it ended without a result: error: unknown option '--effort'.", False),
            "a JSON list": ((0, ["[1, 2]\n"], ""), "it ended without a result: [1, 2].", False),
            "it could not start": (raises(OSError("no such program")), "it could not start: no such program.", False),
        }  # fmt: skip
        for name, (session, line, counted) in failures.items():
            with self.subTest(name):
                self.git = FakeGit()
                code, _, _ = self.run_loop(sessions=[session])
                self.assertEqual(code, 1)
                self.assertEqual(
                    self.said[5:8],
                    [
                        f"Session 1 finished after less than a minute: {line}{PLAN}",
                        "Run stopped: session 1 failed.",
                        "Total: 1 session in less than a minute. Tokens: "
                        + ("71,000 units" if counted else "0 units")
                        + ", a weighted count of tokens."
                        + PLAN,
                    ],
                )
                # One session, no retry; and a build is started without a time limit.
                self.assertEqual([minutes for _, _, minutes in self.claude.calls], [None])
        with self.subTest("a session that the plan limit cuts fails, with a warning while it runs"):
            self.git = FakeGit()
            self.write([ITEM], [MAIN])
            said = "Claude usage limit reached. Your limit resets at 3pm."
            code, _, _ = self.run_loop(sessions=[stream(said, is_error=True, events=[cut, cut])])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[5:8],
                [
                    "Warning: the 5-hour limit is reached.",
                    f"Session 1 finished after less than a minute: it failed with an error: {said}"
                    " Plan used: 5-hour 100%, week 30%.",
                    "Run stopped: session 1 failed.",
                ],
            )
        with self.subTest("the time limit"):
            self.git = FakeGit()
            self.write([], [MAIN])
            code, _, _ = self.run_loop(sessions=[raises(TimeoutError(), 90)])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[5:8],
                [
                    "Session 1 finished after 1 hour 30 minutes: it ran over its time limit of 90 minutes."
                    " Files with changes: README.md, notes.txt." + PLAN,
                    "Run stopped: session 1 failed.",
                    "Total: 1 session in 1 hour 30 minutes. Tokens: 0 units, a weighted count of tokens." + PLAN,
                ],
            )
            self.assertEqual([minutes for _, _, minutes in self.claude.calls], [90])
        with self.subTest("the last allowed session is the one that failed"):
            self.git = FakeGit()
            self.write([ITEM], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[stream("No.", is_error=True)])
            self.assertEqual(code, 1)
            self.assertEqual(self.said[6], "Run stopped: session 1 failed.")
            self.assertFalse(any(line.startswith("The next step") for line in self.said))

    def test_06_uncommitted_changes_or_a_new_untracked_file_stop_the_run(self):
        def leaves(*status):
            def session():
                self.git.status = list(status)
                return self.then(items=[])()

            return session

        runs = {
            "a tracked file with changes": ([], [" M README.md"], "it left uncommitted changes in README.md."),
            "a staged file": ([], ["A  main.py", "?? notes.txt"], "it left uncommitted changes in main.py."),
            "new untracked files": ([], ["?? notes.txt", "?? tmp/x.log"], "it left new untracked files: notes.txt, tmp/x.log."),
            "one new untracked file beside an old one": (["?? old.txt"], ["?? old.txt", "?? new.txt"], "it left new untracked files: new.txt."),
        }  # fmt: skip
        for name, (before, after, line) in runs.items():
            with self.subTest(name):
                self.write([ITEM, ITEM_2])
                self.git.status = before
                code, _, _ = self.run_loop(sessions=[leaves(*after)])
                self.assertEqual(code, 1)
                self.assertEqual(
                    self.said[5:7],
                    [f"Session 1 finished after 5 minutes: {line}{PLAN}", "Run stopped: session 1 failed."],
                )
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("an untracked file from before the run does not stop it"):
            self.write([ITEM, ITEM_2])
            self.git.status = ["?? old.txt"]
            code, _, _ = self.run_loop("1", sessions=[leaves("?? old.txt")])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[5:7],
                [
                    "Session 1 finished after 5 minutes: 2 items closed." + PLAN,
                    "Run stopped: it started 1 session, the most you allowed.",
                ],
            )

    def test_07_build_that_waits_goes_on_and_its_items_stay_blocked(self):
        waited = ITEM + " It waits for the entry on the README texts."  # a build that waits says so in its item
        self.write([ITEM], [MAIN])
        sessions = [
            self.then(WAITS, items=[waited], entries=[MAIN, HANDOVER], commit="The build waits (D1)"),
            self.then(entries=[MAIN, HANDOVER_OWNER], commit="Triage"),
            # The design of another entry does not clear the blocked items.
            self.then("AUTO DESIGN decided D2: the greeting moves.", entries=[HANDOVER_OWNER], commit="D2"),
            # The design of the hand-over does.
            self.then("AUTO DESIGN decided D3: the long text is right.", entries=[], commit="D3"),
            self.then(items=[], commit="The README names the right command (D1)"),
            self.then("AUTO DESIGN nothing: every phase is done."),
        ]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual(code, 0)
        design = f"{DESIGN} Review line: 0.70. Entry: "
        self.assertEqual(
            self.claude.prompts(),
            [
                GOAL,
                "/brainstorming triage auto",
                design + " ".join(text(MAIN).split()[:12]),
                design + " ".join(text(HANDOVER).split()[:12]),
                GOAL,
                f"{DESIGN} Review line: 0.70. No entry: take the next phase.",
            ],
        )
        ends = [line for line in self.said if " finished after " in line][:6]
        self.assertEqual(ends[0], "Session 1 finished after 5 minutes: it waits for you." + PLAN)
        self.assertEqual(ends[4], "Session 5 finished after 5 minutes: 1 item closed." + PLAN)
        self.assertIn(f"First in line: {shown(waited)}", self.said)
        self.assertIn("Run stopped: a phase session ran.", self.said)
        waits = self.said.index("Waits for you:")
        self.assertEqual(self.said[waits + 1 : waits + 8], ["- Build in session 1 waits for you. Its reply:", *REPLY])

        with self.subTest("a parked hand-over leaves the items blocked, and blocked items end the run"):
            self.write([ITEM])
            sessions = [
                self.then(WAITS, entries=[HANDOVER], commit="The build waits (D1)"),
                self.then(entries=[HANDOVER_OWNER], commit="Triage"),
                self.then("AUTO DESIGN parked D3: both texts stay.", entries=[], commit="D3"),
            ]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 3)
            self.assertIn("Run stopped: only work that waits for you is left.", self.said)
        with self.subTest("a build that waits and hands nothing over: the run ends"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[self.then(WAITS)])
            self.assertEqual(code, 0)
            self.assertEqual(self.said[6], "Run stopped: only work that waits for you is left.")
        for name, items in {"a new item": [ITEM, ITEM_2], "a changed item": [ITEM + " The long text is right (D2)."]}.items():
            with self.subTest(f"{name} clears the blocked items"):
                self.write([ITEM], [MAIN])
                sessions = [
                    self.then(WAITS, commit="The build waits (D1)"),
                    self.then("AUTO DESIGN decided D2: the greeting moves.", items=items, entries=[], commit="D2"),
                    self.then(items=[], commit="Built"),
                    self.then("AUTO DESIGN nothing: every phase is done."),
                ]
                code, _, _ = self.run_loop(sessions=sessions)
                self.assertEqual(code, 0)
                self.assertEqual(self.claude.prompts()[2], GOAL)
        with self.subTest("a PROGRESS line after the line does not hide it, and the reply leaves it out"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[self.then(WAITS + "PROGRESS: Measured both options\n")])
            self.assertEqual(code, 0)
            self.assertEqual(self.said[5], "Session 1 finished after 5 minutes: it waits for you." + PLAN)
            waits = self.said.index("Waits for you:")
            self.assertEqual(self.said[waits + 1 : waits + 9], ["- Build in session 1 waits for you. Its reply:", *REPLY, "What the run did:"])
        with self.subTest("the line inside the reply is no stop"):
            self.write([ITEM], [MAIN])
            said = "The line AWAITING USER DECISION ends a reply that waits.\nAWAITING USER DECISION\nDone."
            code, _, _ = self.run_loop("1", sessions=[self.then(said, items=[])])
            self.assertEqual(self.said[5], "Session 1 finished after 5 minutes: 1 item closed." + PLAN)
            self.assertIn("Nothing waits for you.", self.said)

    def test_08_no_progress(self):
        with self.subTest("a build that closes no item stops the run at once"):
            code, _, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[5:7], ["Session 1 finished after 5 minutes: no item closed." + PLAN, "Run stopped: no progress."]
            )
        with self.subTest("a triage that handles no entry stops the run at once"):
            self.write([], [NEW, MAIN])
            code, _, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[3:7],
                [
                    "Session 1 started: triage of 1 new queue entry. Effort high, up to 30 minutes.",
                    f"Entry 1: {shown(NEW)}",
                    "Session 1 finished after 5 minutes: no entry handled." + PLAN,
                    "Run stopped: no progress.",
                ],
            )
            self.assertEqual(self.claude.prompts(), ["/brainstorming triage auto"])
        with self.subTest("a triage that handles entries goes on, and takes them earliest phase first"):
            later = NEW.replace("[phase 2]", "[phase 3]").replace("no tests", "no docs")
            self.write([], [later, NEW, MAIN])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            code, _, _ = self.run_loop("1", sessions=[self.then(entries=[owner, MAIN])])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[3:7],
                [
                    "Session 1 started: triage of 2 new queue entries. Effort high, up to 30 minutes.",
                    f"Entry 1: {shown(NEW)}",
                    f"Entry 2: {shown(later)}",
                    "Session 1 finished after 5 minutes: 2 entries handled." + PLAN,
                ],
            )
        with self.subTest("a triage names at most 10 entries"):
            many = [NEW.replace("no tests", f"no test {number}") for number in range(12)]
            self.write([], many)
            self.run_loop("1", sessions=[self.then(entries=[])])
            self.assertEqual(self.said[3], "Session 1 started: triage of 10 new queue entries. Effort high, up to 30 minutes.")
            self.assertEqual(self.said[13], f"Entry 10: {shown(many[9])}")
            self.assertTrue(self.said[14].startswith("Session 1 finished"))
        with self.subTest("one design that leaves its entry unchanged is skipped, and the run goes on"):
            self.write([], [MAIN, SWEEP, TAGS])
            sessions = [self.then(), self.then(entries=[MAIN, TAGS]), self.then()]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual(code, 0)
            ends = [line for line in self.said if line.startswith(("Session ", "Run stopped"))][:7]
            self.assertEqual(
                ends,
                [
                    "Session 1 started: design of one queue entry. Effort high, up to 90 minutes.",
                    "Session 1 finished after 5 minutes: the entry is unchanged." + PLAN,
                    "Session 2 started: design of one queue entry. Effort high, up to 90 minutes.",
                    "Session 2 finished after 5 minutes: decided." + PLAN,
                    "Session 3 started: design of one queue entry. Effort high, up to 90 minutes.",
                    "Session 3 finished after 5 minutes: the entry is unchanged." + PLAN,
                    "Run stopped: only entries that wait for you are left.",
                ],
            )
            starts = [prompt.split(" Entry: ")[1].split()[0] for prompt in self.claude.prompts()]
            self.assertEqual(starts, ["`main.py`", "Every", "18"])
        with self.subTest("the second such design in a row stops the run"):
            self.write([], [MAIN, SWEEP, TAGS])
            code, _, _ = self.run_loop(sessions=[self.then(), self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(self.said[9], "Run stopped: no progress.")
            self.assertEqual(len(self.claude.calls), 2)

    def test_09_phase_session_ends_the_run_whatever_it_reports(self):
        reports = {
            "decided": "AUTO DESIGN decided D70, D71: the second language gets its own table of texts.",
            "parked": "AUTO DESIGN parked D70: phase 2 stays as it is, and no second language is built.",
            "draft": "AUTO DESIGN draft docs/epics/phase-2.md: wait money 0.86",
            "nothing": "AUTO DESIGN nothing: every phase of the plan is done.",
        }
        for word, line in reports.items():
            with self.subTest(word):
                self.write()
                said = auto_loop.sentence(line[len("AUTO DESIGN ") :])
                # The session writes a new item. The run still ends after it, far below its limit.
                session = self.then(f"The design is written.\n\n  {line}\n", items=[ITEM_2], commit="Phase 2")
                code, _, _ = self.run_loop(sessions=[session])
                self.assertEqual(code, 0)
                self.assertEqual(
                    self.said[5:10],
                    [
                        f"Session 1 finished after 5 minutes: {said}{PLAN}",
                        "Run stopped: a phase session ran.",
                        f"Total: 1 session in 5 minutes. {TOTAL}",
                        "Waits for you:",
                        f"- Phase session 1: {line[len('AUTO DESIGN ') :]}",
                    ],
                )
                self.assertEqual(self.claude.prompts(), [f"{DESIGN} Review line: 0.70. No entry: take the next phase."])
                self.assertEqual([minutes for _, _, minutes in self.claude.calls], [120])
        for name, said in {"no report line": "The design is written.", "an unknown word": "AUTO DESIGN done: all."}.items():
            with self.subTest(name):
                self.write()
                code, _, _ = self.run_loop(sessions=[self.then(said, commit="Phase 2")])
                self.assertEqual(code, 1)
                self.assertEqual(
                    self.said[5:7],
                    [
                        "Session 1 finished after 5 minutes: it gave no AUTO DESIGN line at the end of its reply." + PLAN,
                        "Run stopped: session 1 failed.",
                    ],
                )

    def test_10_goal_line_comes_from_the_fenced_block_of_the_skill_file(self):
        self.assertEqual(auto_loop.goal_line(SKILL), GOAL)
        self.assertEqual(auto_loop.goal_line(SKILL.replace("\n", "\r\n")), GOAL)
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.claude.prompts(), [GOAL])
        with self.subTest("the file is read at each run"):
            self.write([ITEM])
            self.skill.write_bytes(SKILL.replace("until its criteria pass", "until the tests pass").encode("utf-8"))
            self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(self.claude.prompts(), [GOAL.replace("until its criteria pass", "until the tests pass")])
        with self.subTest("the skill file lies beside the script's own folder and holds such a block"):
            beside = Path(auto_loop.__file__).absolute().parent.parent / "autonomous-development" / "SKILL.md"
            self.assertEqual(auto_loop.SKILL_FILE, beside)
            line = auto_loop.goal_line(judge.read_text(str(beside)))
            self.assertTrue(line.startswith("/goal Follow the autonomous-development skill"), line)
            self.assertNotIn("\n", line)

    def test_11_command_of_a_session(self):
        def command(prompt, effort):
            return [
                CLAUDE, "-p", prompt,
                "--permission-mode", "acceptEdits",
                "--allowedTools", "Bash,PowerShell,Read",
                "--add-dir", FOLDER,
                "--add-dir", f"{Path.home().as_posix()}/.claude/skills-archive/multi-agent-brainstorming",
                "--effort", effort,
                "--output-format", "stream-json", "--verbose",
                "--append-system-prompt", auto_loop.PROGRESS_RULE,
            ]  # fmt: skip

        def sessions():
            self.write([ITEM], [NEW, MAIN])
            return [
                self.then(entries=[MAIN]),
                self.then(items=[]),
                self.then(entries=[]),
                self.then("AUTO DESIGN nothing: every phase is done."),
            ]

        entry = "`main.py` holds the greeting text, the reading of the arguments and the"
        # A Jev log that the owner's environment names is no build's, and no other session's either.
        self.run_loop(sessions=sessions(), environ={judge.COST_LOG_VAR: "C:/elsewhere.jev"})
        self.assertEqual(
            [given for given, _, _ in self.claude.calls],
            [
                command("/brainstorming triage auto", "high"),
                command(GOAL, "medium"),
                command(f"{DESIGN} Review line: 0.70. Entry: {entry}", "high"),
                command(f"{DESIGN} Review line: 0.70. No entry: take the next phase.", "high"),
            ],
        )
        self.assertNotIn("\\", FOLDER)
        self.assertEqual([minutes for _, _, minutes in self.claude.calls], [30, None, 90, 120])
        # The key is Jev's: a build runs without it, and the other sessions need it, with the run's own Jev log.
        self.assertEqual([env.get(judge.KEY_VAR) for _, env, _ in self.claude.calls], [KEY, None, KEY, KEY])
        log = str(self.reports / f"toy-{STAMP}.jev")
        self.assertEqual([env.get(judge.COST_LOG_VAR) for _, env, _ in self.claude.calls], [log, None, log, log])
        self.assertTrue(all("PATH" in env for _, env, _ in self.claude.calls))
        self.assertEqual(self.said[1], EFFORTS)
        with self.subTest("the start probe: one tiny session on haiku, without the key, 2 minutes"):
            (given, env, minutes), = self.claude.probes
            probe_command = [CLAUDE, "-p", "Reply with the word ok.", "--model", "haiku", "--output-format", "stream-json", "--verbose"]
            self.assertEqual((given, minutes), (probe_command, 2))
            self.assertEqual((env.get(judge.KEY_VAR), env.get(judge.COST_LOG_VAR)), (None, None))
            self.assertIn("PATH", env)
        with self.subTest("the lines and the efforts that the owner gave, in both forms"):
            self.run_loop(
                "--pass", "0,5", "--review", "0.01", "--b-effort", "low", "--g-effort=xhigh", sessions=sessions()
            )
            prompts = self.claude.prompts()
            self.assertEqual(
                [prompts[0], *prompts[2:]],
                [
                    "/brainstorming triage auto 0.5",
                    f"{DESIGN} Review line: 0.01. Entry: {entry}",
                    f"{DESIGN} Review line: 0.01. No entry: take the next phase.",
                ],
            )
            efforts = [given[given.index("--effort") + 1] for given, _, _ in self.claude.calls]
            self.assertEqual(efforts, ["low", "xhigh", "low", "low"])
            self.assertEqual(self.said[1], "Builds use effort xhigh. Brainstorming sessions use effort low.")
            self.assertEqual(self.said[3], "Session 1 started: triage of 1 new queue entry. Effort low, up to 30 minutes.")
        with self.subTest("--help names the options and their defaults"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as stopped:
                auto_loop.main(["--help"])
            self.assertEqual(stopped.exception.code, 0)
            shown_help = " ".join(out.getvalue().split())
            parts = (
                "--until week|5h", "--week-line N", "--b-effort LEVEL", "--g-effort LEVEL", "--pass LINE",
                "--review LINE", "(default: no cap", "(default: week)", "(default: 80)", "(default: high)",
                "(default: medium)", "(default: 0.65", "(default: 0.70)",
            )  # fmt: skip
            for part in parts:
                self.assertIn(part, shown_help)
        with self.subTest("the progress rule is the design's, word for word"):
            design = (Path(FOLDER).parent.parent / "docs" / "epics" / "auto-loop-unattended.md").read_text("utf-8")
            part = design.split("\n## A session\n")[1].split("\n## ")[0]
            quoted = judge.collapse(" ".join(line[2:] for line in part.split("\n") if line.startswith("> ")))
            self.assertEqual(auto_loop.PROGRESS_RULE, quoted)

    def test_12_console_lines_of_a_run(self):
        code, out, _ = self.five_sessions()
        self.assertEqual(code, 0)
        self.assertTrue(out.isascii())
        decided = "decided D70: the 18 candidates enter the seed vocabulary by a migration that only adds rows."
        self.assertEqual(
            self.said[: self.said.index("What the run did:")],
            [
                f"{START} It starts at most 5 sessions.",
                EFFORTS,
                PLAN_NOW,
                "Session 1 started: build of 1 open item. Effort medium, no time limit.",
                f"First in line: {shown(ITEM)}",
                "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
                "Session 2 started: design of one queue entry. Effort high, up to 90 minutes.",
                f"Entry: {shown(SWEEP)}",
                "Session 2 finished after 5 minutes: draft docs/epics/sweep-counts.md: wait lost 0.81." + PLAN,
                "Session 3 started: design of one queue entry. Effort high, up to 90 minutes.",
                f"Entry: {shown(TAGS)}",
                f"Session 3 finished after 5 minutes: {decided}{PLAN}",
                "Session 4 started: build of 1 open item. Effort medium, no time limit.",
                f"First in line: {shown(ITEM_70)}",
                "Session 4 finished after 5 minutes: 1 item closed." + PLAN,
                "Session 5 started: triage of 1 new queue entry. Effort high, up to 30 minutes.",
                f"Entry 1: {shown(NEW)}",
                "Session 5 finished after 5 minutes: 1 entry handled." + PLAN,
                "Run stopped: it started 5 sessions, the most you allowed.",
                f"The next step would be the design of this entry: {shown(LATER)}",
                "Total: 5 sessions in 25 minutes. Tokens: 764,000 units, a weighted count of tokens." + PLAN,
                "Waits for you:",
                f"- A draft: {shown(SWEEP_DRAFT)}",
            ],
        )
        lines = out.splitlines()
        with self.subTest("each line starts with the time it was printed, or goes on with the line above"):
            self.assertTrue(lines[0].startswith("10:47 |  Run started in toy. It runs until"), lines[0])
            ends = [line[:5] for line in lines if " finished after " in line][:5]
            self.assertEqual(ends, ["10:52", "10:57", "11:02", "11:07", "11:12"])
            self.assertTrue(all(TIME.match(line) or line.startswith(MORE) for line in lines))
        with self.subTest("a long sentence wraps at 100 characters"):
            first = lines.index(next(line for line in lines if "First in line:" in line))
            self.assertTrue(lines[first + 1].startswith(MORE), lines[first : first + 2])
            self.assertTrue(all(len(line) <= 100 for line in lines if " " in line[len(MORE) :]), out)
        Path("docs/epics/sweep-counts.md").unlink()  # the draft file of the run above would end every later run
        with self.subTest("signs that are not ASCII"):
            entry = "- [phase 9] [owner] The log — old lines… are ‘lost’ – at “each” start · and → here."
            self.write([], [entry])
            line = "AUTO DESIGN parked D71: the log stays as it is — old lines are lost at each start."
            self.run_loop("1", sessions=[self.then(f"Nothing changes.\n{line}", entries=[], commit="Parked (D71)")])
            self.assertEqual(
                self.said[4:6],
                [
                    "Entry: [phase 9] [owner] The log - old lines... are 'lost' - at \"each\" start - and \\u2192 here.",
                    "Session 1 finished after 5 minutes: parked D71: the log stays as it is - old lines are lost at"
                    " each start." + PLAN,
                ],
            )
            self.assertTrue(self.out.getvalue().isascii())
        with self.subTest("a word longer than a line stays whole"):
            word = "docs/epics/" + "a" * 120 + ".md"
            self.write([], [f"- [phase 9] [owner] The file {word} has no heading."])
            self.run_loop("1", sessions=[self.then(entries=[])])
            self.assertIn(f"{MORE}{word}", self.out.getvalue().splitlines())
        with self.subTest("Ctrl+C stops the run and prints the totals"):
            self.write([ITEM, ITEM_2])

            def interrupted():
                self.clock.now += 120
                raise KeyboardInterrupt

            code, _, _ = self.run_loop(sessions=[self.then(items=[ITEM_2]), interrupted])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[8:11],
                [
                    "Session 2 stopped by Ctrl+C after 2 minutes." + PLAN,
                    "Run stopped: you pressed Ctrl+C.",
                    f"Total: 2 sessions in 7 minutes. {TOTAL}",
                ],
            )
        with self.subTest("a missing number counts as 0"):
            self.write([ITEM])
            self.run_loop("1", sessions=[self.then(items=[], usage={"input_tokens": 7, "output_tokens": "many"})])
            self.assertIn("Total: 1 session in 5 minutes. Tokens: 7 units, a weighted count of tokens." + PLAN, self.said)
            self.write([ITEM])
            self.run_loop("1", sessions=[self.then(items=[], usage=None)])
            self.assertIn("Total: 1 session in 5 minutes. Tokens: 0 units, a weighted count of tokens." + PLAN, self.said)

    def test_13_summary(self):
        code, out, _ = self.five_sessions()
        decided = "decided D70: the 18 candidates enter the seed vocabulary by a migration that only adds rows."
        self.assertEqual(
            self.said[self.said.index("What the run did:") :],
            [
                "What the run did:",
                "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Closed item: {shown(ITEM)}",
                "Session 2 finished after 5 minutes: draft docs/epics/sweep-counts.md: wait lost 0.81." + PLAN,
                f"Session 3 finished after 5 minutes: {decided}{PLAN}",
                f"- New item: {shown(ITEM_70)}",
                "- New decision: D70 - The 18 candidates enter the seed vocabulary",
                "Session 4 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Closed item: {shown(ITEM_70)}",
                f"- New entry: {shown(NEW)}",
                "Session 5 finished after 5 minutes: 1 entry handled." + PLAN,
                "Its commits: git log 56fc961..0000006",
                f"The report is saved in {self.report_file}",
            ],
        )
        with self.subTest("the file holds every printed line"):
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), out)
        Path("docs/epics/sweep-counts.md").unlink()  # the draft file of the run above would wait in every later run
        self.report_file.unlink()  # the report of the run above would give the next run a name with `-2`
        with self.subTest("an item whose text changes is not closed"):
            self.write([ITEM, ITEM_2])
            self.run_loop("1", sessions=[self.then(items=[ITEM + " It waits for the entry below.", ITEM_2])])
            done = self.said[self.said.index("What the run did:") + 1 :]
            self.assertEqual(
                done[:2], ["Session 1 finished after 5 minutes: no item closed." + PLAN, "No commit in this run."]
            )
            self.report_file.unlink()
        with self.subTest("no commit in the run"):
            self.git = FakeGit()
            self.write([ITEM])
            code, out, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[8:],
                [
                    "Nothing waits for you.",
                    "What the run did:",
                    "Session 1 finished after 5 minutes: no item closed." + PLAN,
                    "No commit in this run.",
                    f"The report is saved in {self.report_file}",
                ],
            )
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), out)
        with self.subTest("each line is in the file when it prints"):
            self.write([ITEM])
            self.report_file.unlink()

            def session():
                self.assertEqual(self.report_file.read_bytes().decode("utf-8"), self.out.getvalue())
                self.assertIn("Session 1 started", self.out.getvalue())
                return self.then(items=[])()

            self.run_loop("1", sessions=[session])
        with self.subTest("a file that cannot be written does not change the exit code"):
            self.reports = self.skill / "reports"  # a folder inside a file
            for expected, session in {0: self.then(items=[]), 1: self.then()}.items():
                self.write([ITEM])
                code, out, _ = self.run_loop("1", sessions=[session])
                self.assertEqual(code, expected)
                self.assertTrue(
                    self.said[-1].startswith(f"The report could not be saved in {self.reports / f'toy-{STAMP}.txt'}: "),
                    self.said[-1],
                )
        with self.subTest("a failed start check writes no file"):
            self.reports = self.root.parent / "other-reports"
            self.assertEqual(self.run_loop("0"), (2, "", "bad number of sessions: 0\n"))
            self.assertFalse(self.reports.exists())

    def test_14_report_name_exists(self):
        second, third = (self.reports / f"toy-{STAMP}-{number}.txt" for number in (2, 3))
        _, first_out, _ = self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.said[-1], f"The report is saved in {self.report_file}")
        self.git = FakeGit()
        self.write([ITEM])
        _, out, _ = self.run_loop("1", sessions=[self.then()])
        self.assertEqual(self.said[-1], f"The report is saved in {second}")
        self.assertNotEqual(out, first_out)
        self.assertEqual(sorted(self.reports.iterdir()), [second, self.report_file])
        with self.subTest("each file holds the lines of its own run"):
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), first_out)
            self.assertEqual(second.read_bytes().decode("utf-8"), out)
        with self.subTest("the third run of the same minute"):
            self.write([ITEM])
            _, out, _ = self.run_loop("1", sessions=[self.then()])
            self.assertEqual(self.said[-1], f"The report is saved in {third}")
            self.assertEqual(sentences(second.read_bytes().decode("utf-8"))[-1], f"The report is saved in {second}")
        with self.subTest("a Jev log of another run takes the name too"):
            for path in (self.report_file, second, third):
                path.unlink()
            self.report_file.with_suffix(".jev").write_bytes(b'{"cost": 1.0}\n')
            self.write([], [NEW])
            self.run_loop("1", sessions=[self.then(entries=[], jev=[2e-05])])
            self.assertEqual(self.said[-1], f"The report is saved in {second}")
            self.assertIn("Jev on OpenRouter: less than $0.01 for 1 check.", self.said)
            self.assertEqual(self.report_file.with_suffix(".jev").read_bytes(), b'{"cost": 1.0}\n')

    def test_15_progress_lines_print_live_and_nothing_else_of_the_stream_does(self):
        events = [
            {"type": "system", "subtype": "init", "session_id": "s1"},
            assistant("I read the files first."),
            assistant("PROGRESS: Generated 10 new images for World 1"),
            assistant("Two lines.\n  PROGRESS: Wrote the store epic  \nMore text."),
            {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "echo PROGRESS: no"}}]}, "parent_tool_use_id": None},
            assistant("PROGRESS: a helper's own line", parent="toolu_01"),
            assistant("PROGRESS:   "),
            assistant("The line PROGRESS: in a sentence."),
            {"type": "user", "message": {"content": [{"type": "tool_result", "content": "PROGRESS: a tool's output"}]}, "parent_tool_use_id": None},
            {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed"}},
            {"type": "assistant", "message": "not an object"},
            {"type": "assistant", "message": {"content": "not a list"}},
            ["a", "list"],
        ]  # fmt: skip
        seen = []

        def session():
            def lines():
                for event in events:
                    yield json.dumps(event) + "\n"
                    if event is events[2]:
                        seen.append(sentences(self.out.getvalue())[-1])  # printed before the session goes on
                yield "a line that is no JSON\n"
                self.clock.now += 300
                yield json.dumps({"type": "result", "is_error": False, "result": "Done.", "usage": USAGE}) + "\n"
                self.write([])

            return 0, lines(), ""

        code, _, _ = self.run_loop("1", sessions=[session])
        self.assertEqual(code, 0)
        self.assertEqual(seen, ["Generated 10 new images for World 1"])
        self.assertEqual(
            self.said[3:8],
            [
                "Session 1 started: build of 1 open item. Effort medium, no time limit.",
                f"First in line: {shown(ITEM)}",
                "Generated 10 new images for World 1",
                "Wrote the store epic",
                "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
            ],
        )
        with self.subTest("a PROGRESS line after the AUTO DESIGN line does not hide it"):
            self.write([], [SWEEP])
            said = "AUTO DESIGN decided D70: the sweep keeps its counts.\nPROGRESS: Decided the sweep entry"
            self.run_loop("1", sessions=[self.then(said, entries=[], progress=["PROGRESS: Wrote the decision"])])
            self.assertEqual(
                self.said[5:7],
                ["Wrote the decision", "Session 1 finished after 5 minutes: decided D70: the sweep keeps its counts." + PLAN],
            )

    def test_16_jev_cost_line(self):
        lines = {
            "under one cent": ([2e-05, 2.1504e-05], "Jev on OpenRouter: less than $0.01 for 2 checks."),
            "one check": ([0.012], "Jev on OpenRouter: $0.01 for 1 check."),
            "six checks": ([0.01, 0.005, 0.005, 0.01, 0.006, 0.004], "Jev on OpenRouter: $0.04 for 6 checks."),
            "a line without a number": ([2e-05, None, 1e-05], "Jev on OpenRouter: 3 checks, cost not reported."),
            "a number of 0": ([0], "Jev on OpenRouter: $0.00 for 1 check."),
        }
        log = self.reports / f"toy-{STAMP}.jev"
        for name, (costs, line) in lines.items():
            with self.subTest(name):
                self.write([], [NEW, MAIN])
                self.run_loop("1", sessions=[self.then(entries=[MAIN], jev=costs)])
                total = self.said.index(f"Total: 1 session in 5 minutes. {TOTAL}")
                self.assertEqual(self.said[total + 1], line)
                self.assertFalse(log.exists())  # the script deletes the file after it read it
                self.report_file.unlink()
        with self.subTest("two sessions add to one log"):
            self.write([], [NEW, MAIN])
            sessions = [self.then(entries=[MAIN], jev=[0.02]), self.then(entries=[], jev=[0.03, 0.01])]
            self.run_loop("2", sessions=sessions)
            self.assertIn("Jev on OpenRouter: $0.06 for 3 checks.", self.said)
            self.report_file.unlink()
        with self.subTest("a line that is not JSON counts as a check without a number"):
            self.write([], [NEW])

            def broken():
                session = self.then(entries=[], jev=[0.02])
                result = session()
                with open(log, "a", encoding="ascii") as file:
                    file.write("cut\n\n")
                return result

            self.run_loop("1", sessions=[broken])
            self.assertIn("Jev on OpenRouter: 2 checks, cost not reported.", self.said)
            self.report_file.unlink()
        with self.subTest("no line when Jev was not asked, and a log of another run is not counted"):
            other = self.reports / "toy-20261026-1046.jev"
            other.write_bytes(b'{"cost": 0.5}\n')
            self.write([], [NEW])
            self.run_loop("1", sessions=[self.then(entries=[])])
            self.assertFalse(any(line.startswith("Jev on OpenRouter") for line in self.said))
            self.assertEqual(other.read_bytes(), b'{"cost": 0.5}\n')

    def test_17_plan_limits(self):
        build = lambda *events, **given: self.then(items=[], events=events, **given)  # noqa: E731
        with self.subTest("no plan numbers with a cap: the run goes on and says so"):
            for name, given in {"no event": probe(), "a probe that cannot start": OSError("no claude")}.items():
                with self.subTest(name):
                    self.write([ITEM])

                    def failing(given=given):
                        if isinstance(given, Exception):
                            raise given
                        return given

                    code, _, _ = self.run_loop("1", sessions=[self.then(items=[])], probe=failing)
                    self.assertEqual(code, 0)
                    self.assertEqual(self.said[2], "Plan used now: unknown. The start probe found no plan numbers.")
                    self.assertEqual(self.said[5], "Session 1 finished after 5 minutes: 1 item closed.")
            with self.subTest("a probe over its time limit"):
                self.write([ITEM])

                def slow():
                    raise TimeoutError

                code, _, _ = self.run_loop("1", sessions=[self.then(items=[])], probe=slow)
                self.assertEqual((code, self.said[2]), (0, "Plan used now: unknown. The start probe found no plan numbers."))
            with self.subTest("a session brings the numbers later"):
                self.write([ITEM, ITEM_2])
                code, _, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2], events=[limits(0.2, 0.4)]), self.then(items=[])], probe=probe())
                self.assertEqual(self.said[5], "Session 1 finished after 5 minutes: 1 item closed. Plan used: 5-hour 20%, week 40%.")
        with self.subTest("a third window counts like the weekly one, before session 1"):
            self.write([ITEM])
            code, _, _ = self.run_loop(probe=probe(limits(seven_day_opus=0.82)))
            self.assertEqual(code, 0)
            self.assertEqual(self.said[2], "Plan used now: 5-hour 10%, week 30%, seven day opus 82%.")
            self.assertEqual(self.said[3], "Run stopped: the seven day opus limit is 82% used, at or above your line of 80%.")
            self.assertEqual(self.claude.calls, [])
        with self.subTest("a weekly window that is rejected stops the run"):
            code, _, _ = self.run_loop(probe=probe(limits(week=0.5, week_status="rejected")))
            self.assertEqual((code, self.said[3]), (0, "Run stopped: the weekly limit is reached."))
        for mode in ("week", "5h"):
            with self.subTest("the week line stops the run in both modes", mode=mode):
                self.write([ITEM])
                code, _, _ = self.run_loop("--until", mode, probe=probe(limits(week=0.80)))
                self.assertEqual((code, self.said[3]), (0, "Run stopped: the weekly limit is 80% used, at or above your line of 80%."))
                self.assertEqual(self.claude.calls, [])
                code, _, _ = self.run_loop("1", "--until", mode, "--week-line", "81", sessions=[build()], probe=probe(limits(week=0.80)))
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("the headroom: the biggest rise of one session of the same kind, or of any kind"):
            self.write([ITEM, ITEM_2], [NEW])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            sessions = [
                self.then(entries=[owner], events=[limits(week=0.70), limits(week=0.74)]),  # a triage: +4
                self.then(items=[ITEM_2], events=[limits(week=0.74), limits(week=0.76)]),  # a build: +2
                self.then(items=[], events=[limits(week=0.76), limits(week=0.77)]),  # 76 + 2 < 80: it starts; +1
            ]
            code, _, _ = self.run_loop(sessions=sessions, probe=probe(limits(week=0.70)))
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 3)
            # A design has no session yet: it takes the biggest rise of any kind, the triage's 4.
            self.assertIn(
                "Run stopped: the weekly limit is 77% used, and the next design session would likely bring it to your line"
                " of 80%.",
                self.said,
            )
        with self.subTest("a drop after a reset counts as 0"):
            # The weekly use falls from 80% to 20% during session 1. Counted as a rise of 60, the next build would
            # stop at the line of 45%.
            self.write([ITEM, ITEM_2])
            first = self.then(items=[ITEM_2], events=[limits(week=0.80), limits(week=0.20)])
            code, _, _ = self.run_loop("2", "--week-line", "45", sessions=[first, build()], probe=probe(limits(week=0.30)))
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
        with self.subTest("the 5-hour limit at 90%: the run waits for its reset, then goes on"):
            self.write([ITEM])
            resets = BASE + 3600  # 11:47
            code, out, _ = self.run_loop("1", sessions=[build()], probe=probe(limits(five=0.91, resets=resets)))
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[3:6],
                [
                    "The 5-hour limit is 91% used. The run waits for its reset at 11:47.",
                    "The 5-hour limit is reset. The run goes on.",
                    "Session 1 started: build of 1 open item. Effort medium, no time limit.",
                ],
            )
            lines = [line for line in out.splitlines() if "The 5-hour limit is" in line]
            self.assertTrue(lines[0].startswith("10:47 |  The 5-hour limit is 91% used."), lines)
            self.assertTrue(lines[1].startswith("11:48 |  The 5-hour limit is reset."), lines)
            self.assertEqual(self.clock.sleeps, [60] * 61)
            self.assertIn("Session 1 finished after 5 minutes: 1 item closed. Plan used: week 30%.", self.said)
        with self.subTest("the headroom brings the 5-hour limit to 100%: the run waits"):
            self.write([ITEM, ITEM_2])
            first = self.then(items=[ITEM_2], events=[limits(five=0.60), limits(five=0.85)])  # +25
            code, _, _ = self.run_loop("2", sessions=[first, build()], probe=probe(limits(five=0.60)))
            self.assertIn(
                "The 5-hour limit is 85% used, and the next build would likely reach it. The run waits for its reset at 13:47.",
                self.said,
            )
            self.assertEqual(len(self.claude.calls), 2)
        with self.subTest("--until 5h stops at the 5-hour limit"):
            self.write([ITEM])
            code, _, _ = self.run_loop("--until", "5h", probe=probe(limits(five=0.91)))
            self.assertEqual((code, self.said[3]), (0, "Run stopped: the 5-hour limit is 91% used."))
            self.assertEqual(self.said[0], "Run started in toy. It stops at the 5-hour limit, or when the weekly limit reaches 80%.")
            self.assertEqual((self.claude.calls, self.clock.sleeps), ([], []))
        with self.subTest("a rejected 5-hour window waits; with no reset time the run stops"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[build()], probe=probe(limits(five=0.5, five_status="rejected", resets=BASE + 600)))
            self.assertEqual(self.said[3], "The 5-hour limit is reached. The run waits for its reset at 10:57.")
            self.assertEqual(len(self.claude.calls), 1)
            event = limits(five=0.95)
            del event["rate_limit_info"]["unifiedWindows"]["five_hour"]["resetsAt"]
            code, _, _ = self.run_loop(probe=probe(event))
            self.assertEqual(self.said[3], "Run stopped: the 5-hour limit is 95% used, and its reset time is unknown.")
        with self.subTest("a warning during a session prints once, live"):
            self.write([ITEM])
            near = limits(week=0.76, week_status="allowed_warning")
            code, _, _ = self.run_loop("1", sessions=[build(near, near)])
            self.assertEqual(self.said[5], "Warning: the weekly limit is 76% used and close to its end.")
            self.assertEqual(self.said[6], "Session 1 finished after 5 minutes: 1 item closed. Plan used: 5-hour 10%, week 76%.")
        with self.subTest("Ctrl+C during the wait stops the run"):
            self.write([ITEM])

            def sleep(seconds):
                raise KeyboardInterrupt

            code, _, _ = self.run_loop(probe=probe(limits(five=0.95)), sleep=sleep)
            self.assertEqual(code, 1)
            self.assertEqual(self.said[4], "Run stopped: you pressed Ctrl+C.")
            self.assertEqual(self.awake, [True, False])

    def test_18_windows_stays_awake_during_the_run(self):
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.awake, [True, False])
        with self.subTest("also after a failed session"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[stream("No.", is_error=True)])
            self.assertEqual((code, self.awake), (1, [True, False]))
        with self.subTest("also after an error in the script"):
            self.write([ITEM])
            with mock.patch.object(auto_loop.Run, "sessions", side_effect=RuntimeError("a fault")), self.assertRaises(RuntimeError):
                self.run_loop()
            self.assertEqual(self.awake, [True, False])
        with self.subTest("the call itself, on Windows"):
            if os.name != "nt":
                self.skipTest("only Windows")
            import ctypes

            with mock.patch.object(ctypes, "windll") as windll:
                auto_loop.keep_awake(True)
                auto_loop.keep_awake(False)
            calls = windll.kernel32.SetThreadExecutionState.call_args_list
            self.assertEqual([call.args for call in calls], [(0x80000001,), (0x80000000,)])

    def part(self, *sections, sizes=(60_000, 120_000), files=("README.md", "HANDOVER.md"), commit=True, result=PART_REPLY):
        """A build that ends with PART DONE: it writes HANDOVER.md with these sections, commits these files, and
        its stream shows these context sizes. No sections: it leaves HANDOVER.md as it was."""

        def session():
            if sections:
                Path(auto_loop.HANDOVER).write_bytes(handover(*sections).encode("utf-8"))
            if commit:
                self.git.commit("Part of D1", files)
            self.clock.now += 20 * 60
            return stream(result, events=[turn(size) if isinstance(size, int) else size for size in sizes])

        return session

    def log(self, *lines):
        """The log of the session with the id s1, in a project folder of the logs. A text is a line as it is."""
        folder = self.projects / "C--Users-owner-toy"
        folder.mkdir(parents=True, exist_ok=True)
        text = "".join((line if isinstance(line, str) else json.dumps(line)) + "\n" for line in lines)
        (folder / "s1.jsonl").write_bytes(text.encode("utf-8"))

    def test_19_a_build_that_ends_with_part_done(self):
        self.write([ITEM, ITEM_2])
        bold = f"**{HEAD_1}**"  # the bold title of an item, as the heading word for word
        sessions = [
            self.part((HEAD_1, 1)),
            self.part((bold, 2), sizes=(140_000,)),
            self.then(items=[ITEM_2], commit="The README names the right command (D1)"),
        ]
        code, _, _ = self.run_loop("3", sessions=sessions)
        self.assertEqual(code, 0)
        ends = [line for line in self.said if " finished after " in line]
        self.assertEqual(
            ends[:3],
            [
                f"Session 1 finished after 20 minutes: part 1 of {TITLE_1} done." + PLAN,
                f"Session 2 finished after 20 minutes: part 2 of {TITLE_1} done." + PLAN,
                "Session 3 finished after 5 minutes: 1 item closed." + PLAN,
            ],
        )
        self.assertEqual(self.claude.prompts(), [GOAL, GOAL, GOAL])  # after a part, a build again
        self.assertIn("Run stopped: it started 3 sessions, the most you allowed.", self.said)
        starts = [line for line in self.said if " started: " in line]
        build = "build of 2 open items. Effort medium, no time limit."
        self.assertEqual(
            starts,
            [
                f"Session 1 started: {build}",
                f"Session 2 started: {build} It continues the item after part 1.",
                f"Session 3 started: {build} It continues the item after part 2.",
            ],
        )
        with self.subTest("a section of another item: the start line names no part"):
            self.write([ITEM, ITEM_2])
            Path(auto_loop.HANDOVER).write_bytes(handover((ITEM_2[6:], 2)).encode("utf-8"))
            self.run_loop("1", sessions=[self.then(items=[ITEM_2], commit="D1")])
            self.assertEqual(self.said[3], f"Session 1 started: {build}")

        with self.subTest("GOAL_CONTEXT_LINE sets the line, as for the hook"):
            self.write([ITEM])
            Path(auto_loop.HANDOVER).unlink()
            code, _, _ = self.run_loop("1", sessions=[self.part((HEAD_1, 1), sizes=(50_000,))], environ={"GOAL_CONTEXT_LINE": "50000"})
            self.assertEqual((code, self.said[5]), (0, f"Session 1 finished after 20 minutes: part 1 of {TITLE_1} done." + PLAN))
        with self.subTest("no usage in the stream: the session log gives the context size"):
            self.write([ITEM])
            Path(auto_loop.HANDOVER).unlink()
            main = {"type": "assistant", "message": {"model": "claude-opus-5-5", "usage": turn(110_000)["message"]["usage"]}}
            self.log({"type": "user", "message": {"content": "/goal Follow"}}, main, {**main, "isSidechain": True}, '{"type": "assistant", "mess')
            code, _, _ = self.run_loop("1", sessions=[self.part((HEAD_1, 1), sizes=())])
            self.assertEqual((code, self.said[5]), (0, f"Session 1 finished after 20 minutes: part 1 of {TITLE_1} done." + PLAN))

        under = "its context stayed under the line: at most "
        section = f'its HANDOVER.md section "{TITLE_1}"'
        helper, synthetic = turn(150_000, parent="toolu_01"), turn(150_000, model="<synthetic>")
        sidechain = {"type": "assistant", "isSidechain": True, "message": {"model": "claude-opus-5-5", "usage": turn(150_000)["message"]["usage"]}}
        failures = {
            "no commit": ({}, self.part((HEAD_1, 1), commit=False), "it made no commit"),
            "a context under the line": ({}, self.part((HEAD_1, 1), sizes=(60_000, 99_999)), under + "99,999 of 100,000 tokens"),
            "a helper's or a synthetic context does not count": ({}, self.part((HEAD_1, 1), sizes=(60_000, helper, synthetic)), under + "60,000 of 100,000 tokens"),
            "a helper's line in the log does not count": ({"log": [sidechain, '{"type": "assistant", "mess']}, self.part((HEAD_1, 1), sizes=()), "its context size is unknown: neither its stream nor its session log gives one"),
            "no usage and no log": ({}, self.part((HEAD_1, 1), sizes=()), "its context size is unknown: neither its stream nor its session log gives one"),
            "only HANDOVER.md and TODO.md changed": ({}, self.part((HEAD_1, 1), files=("HANDOVER.md", "TODO.md")), "its commits changed no file besides HANDOVER.md and TODO.md"),
            "git diff fails": ({"diff": False}, self.part((HEAD_1, 1)), "git could not list the files that its commits changed"),
            "no new part": ({}, self.part(), "HANDOVER.md holds no new part"),
            "two new sections": ({}, self.part((HEAD_1, 1), (ITEM_2[6:], 1)), f"HANDOVER.md changed 2 sections: {TITLE_1}, [phase 2] A test checks the greeting - D2"),
            "a new section at part 2": ({}, self.part((HEAD_1, 2)), f"{section} is at part 2, not part 1"),
            "a section two parts higher": ({"before": [(HEAD_1, 1)]}, self.part((HEAD_1, 3)), f"{section} is at part 3, not part 2"),
            "a section without a part line": ({}, self.part((HEAD_1, None)), f"{section} gives no part number"),
            "a heading of no open item": ({}, self.part(("[phase 1] The help text", 1)), 'its HANDOVER.md section "[phase 1] The help text" names no open item'),
            "a heading of two open items": ({"items": [ITEM, ITEM.replace("D1.", "D1, the help text.")]}, self.part(("[phase 1] The README", 1)), 'its HANDOVER.md section "[phase 1] The README" names 2 open items'),
        }  # fmt: skip
        for name, (given, session, why) in failures.items():
            with self.subTest(name):
                self.git = FakeGit()
                self.git.diff = given.get("diff", True)
                self.write(given.get("items", [ITEM, ITEM_2]))
                Path(auto_loop.HANDOVER).unlink(missing_ok=True)
                if "before" in given:
                    Path(auto_loop.HANDOVER).write_bytes(handover(*given["before"]).encode("utf-8"))
                shutil.rmtree(self.projects, ignore_errors=True)
                if "log" in given:
                    self.log(*given["log"])
                code, _, _ = self.run_loop(sessions=[session])
                self.assertEqual(code, 1)
                line = auto_loop.plain(f"Session 1 finished after 20 minutes: it ended with PART DONE, but {why}.")
                self.assertEqual(self.said[5:7], [line + PLAN, "Run stopped: session 1 failed."])
        with self.subTest("PART DONE inside the reply is no part"):
            self.git = FakeGit()
            self.write([ITEM])
            Path(auto_loop.HANDOVER).unlink(missing_ok=True)
            code, _, _ = self.run_loop(sessions=[self.part((HEAD_1, 1), result="PART DONE\nI go on with the help text.")])
            self.assertEqual(code, 1)
            self.assertEqual(self.said[5:7], ["Session 1 finished after 20 minutes: no item closed." + PLAN, "Run stopped: no progress."])

    def waits(self):
        """The lines under "Waits for you:"; none after "Nothing waits for you."."""
        if "Nothing waits for you." in self.said:
            return []
        end = next(number for number, line in enumerate(self.said) if line.startswith("What the run did:"))
        return self.said[self.said.index("Waits for you:") + 1 : end]

    def test_20_an_item_at_part_5_stops_the_run_before_a_build(self):
        def stuck(title, part=5):
            return (
                f"- The item {title} is still open after {part} parts. HANDOVER.md tells what is done."
                " Split it in brainstorming, or build it by hand with /goal."
            )

        cases = {
            "the first item at part 5": ((HEAD_1, 5), stuck(TITLE_1)),
            "the first item at part 7": ((HEAD_1, 7), stuck(TITLE_1, 7)),
            "an item that is not first in line": ((ITEM_2[6:], 5), stuck("[phase 2] A test checks the greeting - D2")),
        }
        for name, (section, line) in cases.items():
            with self.subTest(name):
                self.write([ITEM, ITEM_2])
                Path(auto_loop.HANDOVER).write_bytes(handover(section).encode("utf-8"))
                code, _, _ = self.run_loop()
                self.assertEqual(code, 0)
                self.assertEqual(self.claude.calls, [])  # no session started
                self.assertEqual(self.said[3], f"Run stopped: an item is still open after {section[1]} parts.")
                self.assertEqual(self.waits(), [line])
        with self.subTest("a build that writes part 5 stops the run before the next build"):
            self.write([ITEM, ITEM_2])
            Path(auto_loop.HANDOVER).write_bytes(handover((HEAD_1, 4)).encode("utf-8"))
            self.markers.mkdir(exist_ok=True)
            (self.markers / "s1").write_bytes(b"120000")  # the hook fired
            code, _, _ = self.run_loop(sessions=[self.part((HEAD_1, 5))])
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 1)
            self.assertEqual(self.said[3], f"Session 1 started: build of 2 open items. Effort medium, no time limit. It continues the item after part 4.")
            self.assertEqual(self.said[5:7], [f"Session 1 finished after 20 minutes: part 5 of {TITLE_1} done." + PLAN, "Run stopped: an item is still open after 5 parts."])
            self.assertEqual(self.waits(), [stuck(TITLE_1)])
        with self.subTest("after a cap the next step names the stop"):
            self.git = FakeGit()
            self.write([ITEM, ITEM_2])
            Path(auto_loop.HANDOVER).write_bytes(handover((HEAD_1, 4)).encode("utf-8"))
            code, _, _ = self.run_loop("1", sessions=[self.part((HEAD_1, 5))])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[6:8],
                ["Run stopped: it started 1 session, the most you allowed.", "Nothing is left for a next step: an item is still open after 5 parts."],
            )
            self.assertEqual(self.waits(), [stuck(TITLE_1)])
        for name, (items, section) in {
            "a section at part 4": ([ITEM, ITEM_2], (HEAD_1, 4)),
            "a section of two open items": ([ITEM, ITEM.replace("D1.", "D1, the help text.")], ("[phase 1] The README", 5)),
        }.items():
            with self.subTest(f"{name} does not stop the run"):
                self.git = FakeGit()
                self.write(items)
                Path(auto_loop.HANDOVER).write_bytes(handover(section).encode("utf-8"))
                code, _, _ = self.run_loop("1", sessions=[self.then(items=items[1:], commit="D1")])
                self.assertEqual((code, self.said[5]), (0, "Session 1 finished after 5 minutes: 1 item closed." + PLAN))
        with self.subTest("a section at part 5 for no open item does not stop the run, and waits for you"):
            self.git = FakeGit()
            self.write([ITEM])
            Path(auto_loop.HANDOVER).write_bytes(handover(("[phase 1] The help text", 5)).encode("utf-8"))
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[], commit="D1")])
            self.assertEqual((code, self.said[5]), (0, "Session 1 finished after 5 minutes: 1 item closed." + PLAN))
            self.assertEqual(self.waits(), ["- HANDOVER.md holds a section for no open item: [phase 1] The help text."])
        with self.subTest("a blocked item at part 5 does not stop it"):
            # In the loop a build never starts while an item is blocked: choose_step sees to it. So the rule is
            # checked on its own.
            Path(auto_loop.HANDOVER).write_bytes(handover((HEAD_1, 5)).encode("utf-8"))
            now = todo([ITEM, ITEM_2])
            self.assertEqual(auto_loop.long_item(now, set()), (auto_loop.move_done.clean(HEAD_1), 5))
            self.assertIsNone(auto_loop.long_item(now, {full(ITEM)}))
            self.assertIsNone(auto_loop.long_item(todo([ITEM_2]), set()))
            Path(auto_loop.HANDOVER).unlink()
            self.assertIsNone(auto_loop.long_item(now, set()))

    def test_21_warnings_of_the_hook_and_of_handover_sections(self):
        silent = "- Session 1 passed the context line, but the hook did not fire."
        cases = {
            "a build past the line, no marker": ({}, [turn(120_000)], [silent]),
            "a build past the line, a marker": ({"marker": True}, [turn(120_000)], []),
            "a build at the line, no marker": ({}, [turn(100_000)], [silent]),
            "a build under the line": ({}, [turn(99_999)], []),
            "a line set higher": ({"environ": {"GOAL_CONTEXT_LINE": "200000"}}, [turn(150_000)], []),
            "a helper past the line": ({}, [turn(150_000, parent="toolu_01")], []),
            "no usage in the stream: the log past the line": ({"log": True}, [], [silent]),
        }
        for name, (given, events, expected) in cases.items():
            with self.subTest(name):
                self.write([ITEM])
                shutil.rmtree(self.markers, ignore_errors=True)
                shutil.rmtree(self.projects, ignore_errors=True)
                if given.get("marker"):
                    self.markers.mkdir()
                    (self.markers / "s1").write_bytes(b"120000")
                if given.get("log"):
                    self.log({"type": "user", "message": {"content": "/goal Follow"}}, turn(130_000))
                code, _, _ = self.run_loop("1", sessions=[self.then(items=[], commit="D1", events=events)], environ=given.get("environ"))
                self.assertEqual(code, 0)
                self.assertEqual(self.waits(), expected)
        with self.subTest("a failed build past the line warns too"):
            self.write([ITEM])
            shutil.rmtree(self.projects, ignore_errors=True)
            code, _, _ = self.run_loop(sessions=[self.then(events=[turn(120_000)], code=1)])
            self.assertEqual(code, 1)
            self.assertEqual(self.waits(), [silent])
        with self.subTest("a triage past the line: no warning"):
            self.write([ITEM], [NEW])
            code, _, _ = self.run_loop("1", sessions=[self.then(entries=[], commit="Triage", events=[turn(150_000)])])
            self.assertEqual(code, 0)
            self.assertEqual(self.waits(), [])
        with self.subTest("a section of an item that the run closed"):
            self.write([ITEM, ITEM_2])
            self.markers.mkdir(exist_ok=True)
            (self.markers / "s1").write_bytes(b"120000")
            Path(auto_loop.HANDOVER).write_bytes(handover((HEAD_1, 1), (ITEM_2[6:], 2), ("[phase 3] Gone", 1)).encode("utf-8"))
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[ITEM_2], commit="D1")])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.waits(),
                [
                    f"- HANDOVER.md holds a section for no open item: {TITLE_1}.",
                    "- HANDOVER.md holds a section for no open item: [phase 3] Gone.",
                ],
            )


class StartSessionTest(unittest.TestCase):
    """start_session with a real process: a small Python program in the place of `claude`."""

    def setUp(self):
        stopped = []
        real = auto_loop.stop
        patch = mock.patch.object(auto_loop, "stop", lambda process: (stopped.append(process), real(process)))
        patch.start()
        self.addCleanup(patch.stop)
        self.stopped = stopped

    def python(self, code):
        return [sys.executable, "-c", code]

    def test_01_lines_come_as_they_are_printed(self):
        taken = []
        code = (
            "import os, sys, time; print('one', flush=True); time.sleep(0.6); print(os.getcwd());"
            " print(os.environ.get('AUTO_LOOP_TEST')); print(repr(sys.stdin.read())); print('warn', file=sys.stderr);"
            " sys.exit(3)"
        )
        env = {**os.environ, "AUTO_LOOP_TEST": "b"}
        result = auto_loop.start_session(self.python(code), env, 1, lambda line: taken.append((time.monotonic(), line)))
        self.assertEqual(result, (3, "warn\n"))
        lines = [line for _, line in taken]
        self.assertEqual(lines[0], "one\n")
        self.assertTrue(os.path.samefile(lines[1].strip(), os.getcwd()))
        self.assertEqual(lines[2:], ["b\n", "''\n"])  # standard input is closed
        self.assertGreater(taken[1][0] - taken[0][0], 0.4)  # the first line came before the program ended
        self.assertEqual(self.stopped, [])

    def test_02_time_limit_stops_the_session(self):
        taken = []
        began = time.monotonic()
        with self.assertRaises(TimeoutError):
            command = self.python("import time; print('started', flush=True); time.sleep(60)")
            auto_loop.start_session(command, dict(os.environ), 0.02, taken.append)
        self.assertLess(time.monotonic() - began, 15)
        self.assertEqual(taken, ["started\n"])
        self.assertEqual(len(self.stopped), 1)
        self.assertIsNotNone(self.stopped[0].poll())

    def test_03_ctrl_c_stops_the_session(self):
        def take(line):
            raise KeyboardInterrupt

        with self.assertRaises(KeyboardInterrupt):
            command = self.python("import time; print('started', flush=True); time.sleep(60)")
            auto_loop.start_session(command, dict(os.environ), None, take)
        self.assertEqual(len(self.stopped), 1)
        self.assertIsNotNone(self.stopped[0].poll())


if __name__ == "__main__":
    unittest.main(verbosity=2)
