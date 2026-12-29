"""Tests for auto_loop.py: the design's "Checks", part 3, and "Testing" of auto-loop-unattended.md,
limit-resume.md, review-effort.md, short-report.md, waits-list.md and fable-designs.md. No network.

The sessions are a stand-in for `claude`; only the tests of start_session start a process, a small Python one.

    python test_auto_loop.py
"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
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
ID_LINE = re.compile(r"Session \d+ id: ")
TIER_LINE = re.compile(r"Plan tier: ")
PRO = "default_claude_pro"
MAX = "default_claude_max_5x"
NO_FILE = object()  # a run_loop with no config file
START = "Run started in toy. It runs until the weekly limit reaches 100%, and it waits for each reset of the 5-hour limit."
EFFORTS = "Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Opus at effort high. Reviews use Opus at effort xhigh."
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
# The titles of the items above in the summary: the first sentence, which may run into the steps of an item.
TITLE = "[phase 1] The README names the right command - D1. 1."
TITLE_2 = "[phase 2] A test checks the greeting - D2."
TITLE_70 = "[phase 8] The 18 candidates enter the seed vocabulary - D70."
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
DRAFT_SHORT = "The cost log has no run identifier."  # the draft in the list at the end of a run
DRAFT_LINE = "Status: draft by the model, not confirmed by the owner."
# The hand-over of a build that waits, before and after a triage.
HANDED_OVER = "- [phase 1] [design] Which README text is right, the short one or the long one? The build of D1 waits."
HANDED_OVER_OWNER = HANDED_OVER.replace("[design]", "[design] [owner]")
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

# Real text, read-only replays of 2026-11-01. circle-draw: its whole TODO.md. nono-grid: the first line of each open
# item and the start of the one entry, at its commit 221ea98.
CIRCLE_DRAW = """\
# TODO

## Now

- [ ] [phase 999] **Living pictures phone check** (D35, D27). Waits on the owner: starts only when the owner says a phone is at hand. Done when the replay and the loop run smoothly on a weak phone, and the owner's answer is in the decision log.

- [ ] [phase 999] **Phone test** (D7, D14, D27, D39). Waits on the owner: starts only when the owner says a phone is at hand. Done when:
  - The debug APK is installed on the owner's phone through `adb`.
  - The owner plays all three pictures and answers the checklist in game-design.md §15. The answers go into the decision log.

## Discovered

"""
NONO_ITEMS = [
    '- [ ] **[phase 3] Soft glow on a fixed mistake, and the marks sheet.** (D144, D143)',
    "- [ ] **[phase 4b] Look study: Klein's light and the sheet.** (D146, D106, D119)",
    "- [ ] **[phase 4b] 100 daily pictures.** (D37, D65, D107, D112, D118, D119) — *waits for the look study: the owner's answers and the session after them (D146)*",
    "- [ ] **[phase 4b] One paid picture pack: a new world.** (D17, D65, D107, D112, D118, D119) — *waits for the look study (D146), and for the owner's theme*",
    '- [ ] **[phase 4c] Clear 5×5 blocks.** (D115)',
    '- [ ] **[phase 4c] One moon in five steps.** (D116, D62, D77)',
    '- [ ] **[phase 5] Ranking through Google Play Games.** (D16, D62) — *waits for the owner: the ranking ids from the Play Console (none in the project on 2026-10-19)*',
    '- [ ] **[phase 6] Store texts.** (D14, D22) — *waits for the owner*',
    '- [ ] **[phase 6] Screenshots and videos.** (D14) — *waits for the `## Discovered` entry "[phase 6] [owner] When the store screenshots and videos are made"*',
    '- [ ] **[phase 6] Channel list and post drafts.** (D14) — *waits for the owner*',
    '- [ ] **[phase 6] Privacy policy text and Play Console checklist.** (D14) — *waits for the owner*',
    '- [ ] **[phase 6] Paid test month.** (D20) — *waits for the owner twice*',
    '- [ ] **[phase 999] Phone check.** (D53, D55, D40, D42, D43)',
    '- [ ] **[phase 999] Audio on the phone.** (D57, D59, D44) From the item "Audio in the game" (phase 3).',
    '- [ ] **[phase 999] Save after a reinstall.** (D89) From the item "Android backup of the save" (phase 2).',
    '- [ ] **[phase 999] Test ad on the phone.** (D36) From the item "Consent screen and ads" (phase 5), once it is built.',
    '- [ ] **[phase 999] Consent answer on the phone.** (D137) From the item "Read the player\'s consent answer" (phase 5), once it is built.',
    '- [ ] **[phase 999] Firebase collection switch on the phone.** (D138) From the item "Firebase collection off at the end of every session" (phase 5), once it is built.',
    '- [ ] **[phase 999] Privacy choices on the phone.** (D140) From the items "Privacy options in the ad and statistics services" and "\'Privacy choices\' button on the start screen" (phase 5), once they are built.',
    '- [ ] **[phase 999] US state opt-out on the phone.** (D142) From the item "A US state opt-out stops the statistics" (phase 5), once it is built.',
    '- [ ] **[phase 999] Purchases on the phone.** (D105) From the shop items (phase 5), once they are built.',
    '- [ ] **[phase 999] Ad limits on the phone.** (D147) From the item "Ad content rating, and a player\'s silence in ads" (phase 5), once it is built.',
]
NONO_ENTRY = '- [phase 6] [owner] When the store screenshots and videos are made — item "Screenshots and videos". Blocking question: make them now, or after the content of phase 4b.'

# `modelUsage` of a session with a helper (D176). Main: 500 + 300,000 x 0.1 + 2,000 x 2 + 1,000 x 5 = 39,500 units;
# helper: 498 + 100,000 x 0.1 + 1,000 x 2 + 1,000 x 5 = 17,498 units; together 56,998.
MAIN_MODEL = {"inputTokens": 500, "cacheReadInputTokens": 300000, "cacheCreationInputTokens": 2000, "outputTokens": 1000}
HELPER_MODEL = {"inputTokens": 498, "cacheReadInputTokens": 100000, "cacheCreationInputTokens": 1000, "outputTokens": 1000}
MODEL_USAGE = {"claude-opus-5-5": MAIN_MODEL, "claude-haiku-5-5": HELPER_MODEL}
# The same session resumed: the main model read 2,822 more input tokens, so the total is 59,820.
RESUMED_USAGE = {"claude-opus-5-5": {**MAIN_MODEL, "inputTokens": 3322}, "claude-haiku-5-5": HELPER_MODEL}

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


def key(item):
    """An item's key, as the script keeps it."""
    return auto_loop.open_items(todo([item]))[0].key


def shown(entry):
    """An item or an entry as the run prints it: without its list mark and box, in one line, ASCII only."""
    return auto_loop.plain(judge.collapse(entry[6:] if entry.startswith("- [ ]") else entry[2:]))


def assistant(said, parent=None):
    """One text of the model in the stream; a helper's text has the id of the tool call that started it."""
    message = {"role": "assistant", "content": [{"type": "text", "text": said}]}
    return {"type": "assistant", "message": message, "parent_tool_use_id": parent, "session_id": "s1"}


def limits(five=0.10, week=0.30, five_status="allowed", week_status="allowed", resets=BASE + 3 * 3600, **more):
    """One `rate_limit_event`: the 5-hour window, the weekly one and any other. A use of None leaves a window out."""
    windows = {}
    for name, use, status in (("five_hour", five, five_status), ("seven_day", week, week_status)):
        if use is not None:
            windows[name] = {"utilization": use, "resetsAt": resets if name == "five_hour" else BASE + 5 * 86400, "status": status}
    windows.update({name: {"utilization": use, "resetsAt": BASE + 86400, "status": "allowed"} for name, use in more.items()})
    return {"type": "rate_limit_event", "rate_limit_info": {"status": "allowed", "unifiedWindows": windows}}


def stream(result="Done.", usage=USAGE, code=0, progress=(), err="", events=(), started="s1", **more):
    """What a session leaves: its exit code, the JSON lines it printed and its standard error.

    `started` is the session id of its `init` event; None leaves the id out. An exception as the code is raised
    after the lines.
    """
    init = {"type": "system", "subtype": "init", **({"session_id": started} if started else {})}
    lines = [init, *events]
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


def printed(report):
    """What a report holds of the console's lines: all of it but the one process id line, which the console lacks."""
    text, found = re.subn(rf"(?m)^\d\d:\d\d \|  Process id: {os.getpid()}\.\n", "", report.read_bytes().decode("utf-8"))
    if found != 1:
        raise AssertionError(f"{found} process id lines in {report}")
    return text


class FakeGit:
    """Stands in for auto_loop.git: the commits, the lines of the status, and where the folder lies."""

    def __init__(self):
        self.commits = [("56fc961", "The commit before the run")]
        self.status = []  # the lines of `git status --short`
        self.prefix = ""  # the folder inside its git folder: "" at the root, None outside a git folder

    def commit(self, subject):
        self.commits.append((f"{len(self.commits):07x}", subject))

    def __call__(self, *args):
        if args == ("rev-parse", "--show-prefix"):
            return self.prefix
        if args == ("status", "--short", "--untracked-files=all"):
            return "\n".join(self.status)
        if args == ("rev-parse", "--short", "HEAD"):
            return self.commits[-1][0]
        raise AssertionError(f"a git command that the script should not run: {args}")


class FakeClaude:
    """Stands in for auto_loop.start_session: the probe, then the given sessions in order; it keeps what it was sent."""

    def __init__(self, probe, *sessions):
        self.probe = probe
        self.probes = []  # the command, the environment and the minutes of each probe
        self.sessions = list(sessions)
        self.calls = []  # the command, the environment and the minutes of each session

    def __call__(self, command, env, minutes, take, tick=None):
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
        if tick is not None:  # the real reader calls it at least once per second
            tick()
        if isinstance(code, BaseException):
            raise code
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


class FakeViewer:
    """Stands in for the viewer of `--watch`: it notes its calls, and what the report held at each `show`."""

    def __init__(self, fails=None, when=lambda report: True):
        self.fails, self.when = fails, when  # the method that raises, once the report's text fits
        self.calls, self.shown = [], []

    def __call__(self, report):  # as auto_loop.make_viewer
        self.report = report
        return self

    def note(self, call):
        self.calls.append(call)
        if call == self.fails and self.when(self.report.read_text("utf-8")):
            raise RuntimeError("no luck")

    def show(self):
        self.shown.append(sentences(self.report.read_text("utf-8"))[-1])
        self.note("show")

    def tick(self):
        self.note("tick")

    def clear(self):
        self.note("clear")


class Output(io.StringIO):
    """A standard output for the real viewer. It raises once, at the first text that holds `bad`."""

    def __init__(self, bad=None):
        super().__init__()
        self.bad = bad

    def reconfigure(self, **_):
        pass

    def write(self, text):
        if self.bad and self.bad in text:
            self.bad = None
            raise OSError("the console is gone")
        return super().write(text)


class LoopTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(tmp.name) / "toy"
        (self.root / "docs" / "epics").mkdir(parents=True)
        (self.root / ".git").mkdir()  # the place of the lock file
        self.lock_file = self.root / ".git" / "auto-loop.lock"
        os.chdir(self.root)
        (self.root / "PLAN.md").write_bytes(b"# Plan\n\nA one-file greeting script.\n\n## Phase 1\n")
        (self.root / auto_loop.DECISION_LOG).write_bytes("# Decision log\n\n### D1 — The command\n".encode("utf-8"))
        self.skill = Path(tmp.name) / "SKILL.md"
        self.skill.write_bytes(SKILL.encode("utf-8"))
        self.reports = Path(tmp.name) / "reports"
        self.report_file = self.reports / f"toy-{STAMP}.txt"
        self.git = FakeGit()
        self.write([ITEM], [MAIN])

    def write(self, items=(), entries=()):
        self.items, self.entries = list(items), list(entries)
        (self.root / "TODO.md").write_bytes(todo(items, entries).encode("utf-8"))

    def then(
        self, result="Done.", items=None, entries=None, commit=(), decision=None, minutes=5, jev=(), moved=(), **more
    ):
        """A session that leaves these items and entries in TODO.md, moves items to TODO_DONE.md, commits, asks Jev
        and replies."""

        def session():
            self.write(self.items if items is None else items, self.entries if entries is None else entries)
            if moved:  # what move_done.py appends: each ticked item under the heading of its section
                with open(auto_loop.TODO_DONE, "ab") as done:
                    done.write("".join(f"\n## Now\n\n{one.replace('- [ ]', '- [x]', 1)}\n" for one in moved).encode("utf-8"))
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

    def run_loop(self, *args, sessions=(), key=KEY, claude=CLAUDE, environ=None, probe=probe(limits()), sleep=None,
        answers=(), console=True, tier=PRO, presses=None, viewer=None, stdout=None):  # fmt: skip
        """Run main() in the test project. A session that the test did not give is an error.

        The config file is a scratch one: with `tier` as its plan tier, a `bytes` text as its whole text, or none.
        `presses`: None, the key is off; a number, the key is on, and that many Ctrl+X wait in the console. A session or
        a sleep may add more to `self.presses`; each check of the key takes one. `self.key_checks` counts the checks.
        `viewer` stands in for auto_loop.make_viewer; None leaves the real one. `stdout` is where the run prints.
        """
        config = self.root.parent / ".claude.json"
        config.unlink(missing_ok=True)
        if isinstance(tier, bytes):
            config.write_bytes(tier)
        elif tier is not NO_FILE:
            config.write_text(json.dumps({"oauthAccount": {"organizationRateLimitTier": tier}}), encoding="utf-8")
        self.claude = FakeClaude(probe, *sessions)
        self.clock = FakeClock()
        self.awake = []  # each call of keep_awake
        self.answers = list(answers)  # what the owner types at each pause; an exception is raised
        self.paused = []  # the minutes of each pause
        self.presses, self.key_checks = presses or 0, 0

        def stop_key():
            self.key_checks += 1
            if self.presses:
                self.presses -= 1
                return True
            return False

        def read_answer(minutes):
            self.paused.append(minutes)
            answer = self.answers.pop(0)
            if isinstance(answer, BaseException):
                raise answer
            return answer

        self.out, err = stdout or io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(os.environ),
            mock.patch.object(auto_loop, "start_session", self.claude),
            mock.patch.object(auto_loop, "git", self.git),
            mock.patch.object(auto_loop.shutil, "which", lambda name: claude),
            mock.patch.object(auto_loop, "SKILL_FILE", self.skill),
            mock.patch.object(auto_loop, "REPORTS", self.reports),
            mock.patch.object(auto_loop, "CONFIG", config),
            mock.patch.object(auto_loop, "clock", self.clock),
            mock.patch.object(auto_loop, "sleep", sleep or self.clock.sleep),
            mock.patch.object(auto_loop, "keep_awake", self.awake.append),
            mock.patch.object(auto_loop, "read_answer", read_answer),
            mock.patch.object(auto_loop, "key_on", lambda: presses is not None),
            mock.patch.object(auto_loop, "stop_key", stop_key),
            mock.patch.object(auto_loop, "make_viewer", viewer or auto_loop.make_viewer),
            mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: console)),
            contextlib.redirect_stdout(self.out),
            contextlib.redirect_stderr(err),
        ):
            os.environ.pop(judge.KEY_VAR, None)
            os.environ.pop(judge.COST_LOG_VAR, None)
            os.environ.pop(auto_loop.WORKER_VAR, None)  # a worker of a real run may run these tests
            if key:
                os.environ[judge.KEY_VAR] = key
            os.environ.update(environ or {})
            code = auto_loop.main(list(args))
        out = self.out.getvalue()
        self.assertNotIn(KEY, out + err.getvalue())
        if "--watch" in args or "-w" in args:  # the screen of the viewer has another form
            return code, out, err.getvalue()
        self.ids = [line for line in sentences(out) if ID_LINE.match(line)]  # test 23 checks them
        self.lines = sentences(out)  # every line, the tier line and the id lines too
        self.tiers = [line for line in self.lines if TIER_LINE.match(line)]  # the tests of fable-designs.md check it
        self.said = [line for line in self.lines if not ID_LINE.match(line) and not TIER_LINE.match(line)]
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
                self.then(items=[], moved=[ITEM], commit="The README names the right command (D1)"),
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
                    "Done: the seed vocabulary holds the 18 candidates.\n\nThe tests pass.",
                    items=[],
                    entries=[LATER, SWEEP_DRAFT, NEW],
                    moved=[ITEM_70],
                    commit=["The seed vocabulary holds the 18 candidates (D70)", "TODO: the item is closed"],
                ),
                self.then(entries=[LATER, SWEEP_DRAFT], commit="Triage: one entry dropped", usage={"output_tokens": 1000}),
            ],
        )

    def test_01_step_choice(self):
        def choose(items=(), entries=(), skipped=(), blocked=()):
            return auto_loop.choose_step(todo(items, entries), set(skipped), set(blocked))

        only_drafts = ("end", "only entries that wait for you are left")
        with self.subTest("the triage first, then a build"):
            self.assertEqual(choose([ITEM], [NEW, MAIN]), ("triage", ""))
            self.assertEqual(choose([ITEM], [MAIN]), ("build", ""))
            self.assertEqual(choose([ITEM.replace("[ ]", "[x]")], [NEW, MAIN]), ("triage", ""))
            self.assertEqual(choose([], [MAIN, NEW]), ("triage", ""))
        with self.subTest("a blocked item is no build; open items that are all blocked end the run"):
            self.assertEqual(choose([ITEM], [MAIN], blocked=[key(ITEM)]), ("design", MAIN[2:]))
            self.assertEqual(choose([ITEM, ITEM_2], [MAIN], blocked=[key(ITEM)]), ("build", ""))
            self.assertEqual(choose([ITEM], [], blocked=[key(ITEM)]), ("end", "only work that waits for you is left"))
            self.assertEqual(choose([ITEM], [DRAFT], blocked=[key(ITEM)]), only_drafts)
            self.assertEqual(choose([ITEM], [NEW], blocked=[key(ITEM)]), ("triage", ""))
        with self.subTest("the earliest phase first, an entry without a phase number last, then the order in the file"):
            queue = [LICENCE, TAGS, SWEEP, MAIN, DRAFT]
            self.assertEqual(choose([], queue), ("design", MAIN[2:]))
            self.assertEqual(choose([], queue, [text(MAIN)]), ("design", SWEEP[2:]))
            self.assertEqual(choose([], queue, [text(MAIN), text(SWEEP)]), ("design", TAGS[2:]))
            self.assertEqual(choose([], queue, [text(MAIN), text(SWEEP), text(TAGS)]), ("design", LICENCE[2:]))
            twin = SWEEP.replace("Every sweep", "Each sweep")
            self.assertEqual(choose([], [TAGS, twin, SWEEP]), ("design", twin[2:]))
            self.assertEqual(choose([], [TAGS, SWEEP, twin]), ("design", SWEEP[2:]))
        with self.subTest("the letter of a phase counts: 4, 4b, 4c, 5, then no number (D169)"):
            later = [f"- [phase {mark}] A finding of sub-phase {mark}." for mark in ("5", "4c", "4b", "4")]
            later.insert(2, "- A finding without a phase.")
            order = [later[4], later[3], later[1], later[0], later[2]]
            self.assertEqual(auto_loop.fresh([entry[2:] for entry in later]), [entry[2:] for entry in order])
            seen = [entry.replace("] A", "] [owner] A").replace("- A", "- [owner] A") for entry in order]
            for count, entry in enumerate(seen):
                queue = [seen[order.index(fresh_entry)] for fresh_entry in later]
                self.assertEqual(choose([], queue, [text(done) for done in seen[:count]]), ("design", entry[2:]))
            self.assertLess(auto_loop.phase_number("[phase 4c] x"), auto_loop.phase_number("[phase 999] x"))
            self.assertLess(auto_loop.phase_number("[phase 999] x"), auto_loop.phase_number("x"))
        with self.subTest("a [draft] entry is never chosen"):
            self.assertEqual(choose([], [DRAFT, SWEEP]), ("design", SWEEP[2:]))
            self.assertEqual(choose([], [SWEEP_DRAFT, DRAFT]), only_drafts)
            self.assertEqual(choose([], [DRAFT, MAIN], [text(MAIN)]), only_drafts)
        self.assertEqual(choose(), ("end", "nothing is left to do"))
        with self.subTest("an open box under another heading is no open item"):
            later = todo([], [MAIN]) + "\n## Later\n\n- [ ] [phase 9] Not now.\n"
            self.assertEqual(auto_loop.choose_step(later, set()), ("design", MAIN[2:]))
            self.assertEqual(auto_loop.choose_step(todo([ITEM]).replace("\n", "\r\n"), set()), ("build", ""))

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
                    auto_loop.NO_PLAN_WORK,
                    "Total: 0 sessions in less than a minute. Tokens: 0 units, a weighted count of tokens." + PLAN,
                    "What the run did: no session ran.",
                    "No commit in this run.",
                    f"The report is saved in {self.report_file}",
                    "Waits for you:",
                    f"- Draft: {DRAFT_SHORT}",
                    "  /brainstorming",
                ],
            )
            self.assertEqual(self.claude.calls, [])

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
            self.assertEqual(self.claude.prompts(), [f"{DESIGN} Review line: 0.70. Review effort: xhigh. Entry: {' '.join(words[:12])}"])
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
        bad = (("--b-effort", "extreme"), ("--b-effort=HIGH",), ("--g-effort", ""), ("2", "--g-effort=none"))
        for args in (*bad, ("--r-effort", "HIGH"), ("--r-effort=huge",)):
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
            self.said[4:12],
            [
                "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Removed item: {TITLE}",
                "Session 2 started: build of 1 open item. Opus, effort medium, no time limit.",
                "Session 2 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Removed item: {TITLE_2}",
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
                self.said[5:8],
                [
                    f"- Removed item: {TITLE}",
                    "Run stopped: it started 1 session, the most you allowed.",
                    "The next step would be a build of 1 open item.",
                ],
            )
        with self.subTest("without a number there is no cap"):
            items = [ITEM_2.replace("D2", f"D{number}") for number in range(2, 8)]
            self.write(items)
            sessions = [self.then(items=items[number:]) for number in range(1, 7)]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 6)
            self.assertEqual(self.said[0], START)
            self.assertIn("Run stopped: nothing is left to do.", self.said)
        with self.subTest("nothing is left after the last allowed session: the cap still stops the run"):
            self.write([ITEM], [DRAFT])
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[5:8],
                [
                    f"- Removed item: {TITLE}",
                    "Run stopped: it started 1 session, the most you allowed.",
                    "Nothing is left for a next step: only entries that wait for you are left.",
                ],
            )
        with self.subTest("nothing is left below the cap: that ends the run, and no next step is named"):
            self.write([ITEM], [DRAFT])
            code, _, _ = self.run_loop("2", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(self.said[5:7], [f"- Removed item: {TITLE}", "Run stopped: only entries that wait for you are left."])
            self.assertEqual(self.said[7], auto_loop.NO_PLAN_WORK)
            self.assertTrue(self.said[8].startswith("Total: "))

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
                    self.said[4:7],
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
        with self.subTest("with --until 5h a session that the plan limit cuts fails, with a warning while it runs"):
            self.git = FakeGit()
            self.write([ITEM], [MAIN])
            said = "Claude usage limit reached. Your limit resets at 3pm."
            code, _, _ = self.run_loop("--until", "5h", sessions=[stream(said, is_error=True, events=[cut, cut])])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[4:7],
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
            self.assertEqual(self.said[5], "Run stopped: session 1 failed.")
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
                    self.said[4:8],
                    [
                        f"Session 1 finished after 5 minutes: {line}{PLAN}",
                        f"- Removed item: {TITLE}",
                        f"- Removed item: {TITLE_2}",
                        "Run stopped: session 1 failed.",
                    ],
                )
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("an untracked file from before the run does not stop it"):
            self.write([ITEM, ITEM_2])
            self.git.status = ["?? old.txt"]
            code, _, _ = self.run_loop("1", sessions=[leaves("?? old.txt")])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[4:8],
                [
                    "Session 1 finished after 5 minutes: 2 items closed." + PLAN,
                    f"- Removed item: {TITLE}",
                    f"- Removed item: {TITLE_2}",
                    "Run stopped: it started 1 session, the most you allowed.",
                ],
            )

    def test_07_build_that_waits_goes_on_and_its_items_stay_blocked(self):
        waited = ITEM + " It waits for the entry on the README texts."  # a build that waits says so in its item
        self.write([ITEM], [MAIN])
        sessions = [
            self.then(WAITS, items=[waited], entries=[MAIN, HANDED_OVER], commit="The build waits (D1)"),
            self.then(entries=[MAIN, HANDED_OVER_OWNER], commit="Triage"),
            # The design of another entry does not clear the blocked items.
            self.then("AUTO DESIGN decided D2: the greeting moves.", entries=[HANDED_OVER_OWNER], commit="D2"),
            # The design of the hand-over does.
            self.then("AUTO DESIGN decided D3: the long text is right.", entries=[], commit="D3"),
            self.then(items=[], commit="The README names the right command (D1)"),
        ]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual(code, 0)
        design = f"{DESIGN} Review line: 0.70. Review effort: xhigh. Entry: "
        self.assertEqual(
            self.claude.prompts(),
            [
                GOAL,
                "/brainstorming triage auto",
                design + " ".join(text(MAIN).split()[:12]),
                design + " ".join(text(HANDED_OVER).split()[:12]),
                GOAL,
            ],
        )
        ends = [line for line in self.said if " finished after " in line][:6]
        self.assertEqual(ends[0], "Session 1 finished after 5 minutes: it waits for you." + PLAN)
        self.assertEqual(ends[4], "Session 5 finished after 5 minutes: 1 item closed." + PLAN)
        self.assertIn("Run stopped: nothing is left to do.", self.said)
        self.assertEqual(self.said[-1], "Nothing waits for you.")  # session 4 answered the build (D178)

        with self.subTest("a parked hand-over leaves the items blocked, and blocked items end the run"):
            self.write([ITEM])
            sessions = [
                self.then(WAITS, entries=[HANDED_OVER], commit="The build waits (D1)"),
                self.then(entries=[HANDED_OVER_OWNER], commit="Triage"),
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
            self.assertEqual(self.said[5], "Run stopped: only work that waits for you is left.")
        with self.subTest("a PROGRESS line after the line does not hide it, and the reply leaves it out"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[self.then(WAITS + "PROGRESS: Measured both options\n")])
            self.assertEqual(code, 0)
            self.assertEqual(self.said[4], "Session 1 finished after 5 minutes: it waits for you." + PLAN)
            self.assertEqual(self.said[-2:], ["- Session 1: Which one do you want?", "  claude --resume s1"])
        with self.subTest("the line inside the reply is no stop"):
            self.write([ITEM], [MAIN])
            said = "The line AWAITING USER DECISION ends a reply that waits.\nAWAITING USER DECISION\nDone."
            code, _, _ = self.run_loop("1", sessions=[self.then(said, items=[])])
            self.assertEqual(self.said[4], "Session 1 finished after 5 minutes: 1 item closed." + PLAN)
            self.assertIn("Nothing waits for you.", self.said)

    def test_08_no_progress(self):
        with self.subTest("a build that closes no item stops the run at once"):
            code, _, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[4:6], ["Session 1 finished after 5 minutes: no item closed." + PLAN, "Run stopped: no progress."]
            )
        with self.subTest("a triage that handles no entry stops the run at once"):
            self.write([], [NEW, MAIN])
            code, _, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[3:7],
                [
                    "Session 1 started: triage of 1 new queue entry. Opus, effort medium, up to 30 minutes.",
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
                    "Session 1 started: triage of 2 new queue entries. Opus, effort medium, up to 30 minutes.",
                    f"Entry 1: {shown(NEW)}",
                    f"Entry 2: {shown(later)}",
                    "Session 1 finished after 5 minutes: 2 entries handled." + PLAN,
                ],
            )
        with self.subTest("a triage names at most 10 entries"):
            many = [NEW.replace("no tests", f"no test {number}") for number in range(12)]
            self.write([], many)
            self.run_loop("1", sessions=[self.then(entries=[])])
            self.assertEqual(self.said[3], "Session 1 started: triage of 10 new queue entries. Opus, effort medium, up to 30 minutes.")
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
                    "Session 1 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
                    "Session 1 finished after 5 minutes: the entry is unchanged." + PLAN,
                    "Session 2 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
                    "Session 2 finished after 5 minutes: decided." + PLAN,
                    "Session 3 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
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

    def test_09_the_lines_that_end_a_run_cost_no_session_and_name_brainstorming(self):
        ends = {
            "line 5: only a draft entry": ([], [DRAFT], "only entries that wait for you are left"),
            "line 6: only a blocked or waiting item": ([ITEM], [], "only work that waits for you is left"),
            "line 7: nothing": ([], [], "nothing is left to do"),
        }
        for name, (items, entries, why) in ends.items():
            with self.subTest(name):
                self.write(items, entries)
                sessions = [self.then(WAITS)] if items else []
                code, _, _ = self.run_loop(sessions=sessions)
                self.assertEqual(code, 0)
                self.assertEqual(len(self.claude.calls), len(sessions))
                stop = self.said.index(f"Run stopped: {why}.")
                self.assertEqual(self.said[stop + 1], auto_loop.NO_PLAN_WORK)
        with self.subTest("a draft epic file with an empty queue starts nothing and is named nowhere"):
            self.write()
            Path("docs/epics/phase-2.md").write_bytes(f"# Phase 2\n\n{DRAFT_LINE}\n\nIt waits: money.\n".encode())
            code, _, _ = self.run_loop()
            self.assertEqual((code, self.claude.calls), (0, []))
            self.assertIn("Run stopped: nothing is left to do.", self.said)
            self.assertIn("Nothing waits for you.", self.said)
        with self.subTest("a session cap keeps its own line under the stop line"):
            self.write([ITEM])
            self.run_loop("1", sessions=[self.then(items=[])])
            self.assertNotIn(auto_loop.NO_PLAN_WORK, self.said)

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
                "--model", "opus",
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
            ]

        entry = "`main.py` holds the greeting text, the reading of the arguments and the"
        # A Jev log that the owner's environment names is no build's, and no other session's either.
        self.run_loop(sessions=sessions(), environ={judge.COST_LOG_VAR: "C:/elsewhere.jev"})
        self.assertEqual(
            [given for given, _, _ in self.claude.calls],
            [
                command("/brainstorming triage auto", "medium"),
                command(GOAL, "medium"),
                command(f"{DESIGN} Review line: 0.70. Review effort: xhigh. Entry: {entry}", "high"),
            ],
        )
        self.assertNotIn("\\", FOLDER)
        self.assertEqual([minutes for _, _, minutes in self.claude.calls], [30, None, 90])
        # The key is Jev's: a build runs without it, and the other sessions need it, with the run's own Jev log.
        self.assertEqual([env.get(judge.KEY_VAR) for _, env, _ in self.claude.calls], [KEY, None, KEY])
        log = str(self.reports / f"toy-{STAMP}.jev")
        self.assertEqual([env.get(judge.COST_LOG_VAR) for _, env, _ in self.claude.calls], [log, None, log])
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
                    f"{DESIGN} Review line: 0.01. Review effort: xhigh. Entry: {entry}",
                ],
            )
            efforts = [given[given.index("--effort") + 1] for given, _, _ in self.claude.calls]
            self.assertEqual(efforts, ["low", "xhigh", "low"])
            self.assertEqual(self.said[1], "Builds use Opus at effort xhigh. Triage uses Opus at effort low. Designs use Opus at effort low. Reviews use Opus at effort xhigh.")
            self.assertEqual(self.said[3], "Session 1 started: triage of 1 new queue entry. Opus, effort low, up to 30 minutes.")
        with self.subTest("--help names the options and their defaults"):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as stopped:
                auto_loop.main(["--help"])
            self.assertEqual(stopped.exception.code, 0)
            shown_help = " ".join(out.getvalue().split())
            parts = (
                "--until week|5h", "--week-line N", "--b-effort LEVEL", "--g-effort LEVEL", "--pass LINE",
                "--review LINE", "(default: no cap", "(default: week)", "(default: 100)",
                "(default: triage medium; designs high, on a Max plan medium)",
                "(default: medium)", "(default: 0.65", "(default: 0.70)", "--r-effort LEVEL", "-w, --watch",
                "(default: xhigh, on a Max plan high)",
                "the effort of the review in design sessions: low, medium, high, xhigh, max",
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
                "Session 1 started: build of 1 open item. Opus, effort medium, no time limit.",
                "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Closed item: {TITLE}",
                "Session 2 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
                f"Entry: {shown(SWEEP)}",
                "Session 2 finished after 5 minutes: draft docs/epics/sweep-counts.md: wait lost 0.81." + PLAN,
                "Session 3 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
                f"Entry: {shown(TAGS)}",
                f"Session 3 finished after 5 minutes: {decided}{PLAN}",
                f"- New item: {TITLE_70}",
                "- New decision: D70 - The 18 candidates enter the seed vocabulary",
                "Session 4 started: build of 1 open item. Opus, effort medium, no time limit.",
                "Session 4 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Closed item: {TITLE_70}",
                "  Done: the seed vocabulary holds the 18 candidates.",
                f"- New entry: {shown(NEW)}",
                "Session 5 started: triage of 1 new queue entry. Opus, effort medium, up to 30 minutes.",
                f"Entry 1: {shown(NEW)}",
                "Session 5 finished after 5 minutes: 1 entry handled." + PLAN,
                "Run stopped: it started 5 sessions, the most you allowed.",
                f"The next step would be the design of this entry: {shown(LATER)}",
                "Total: 5 sessions in 25 minutes. Tokens: 764,000 units, a weighted count of tokens." + PLAN,
            ],
        )
        lines = out.splitlines()
        with self.subTest("each line starts with the time it was printed, or goes on with the line above"):
            self.assertTrue(lines[0].startswith("10:47 |  Run started in toy. It runs until"), lines[0])
            ends = [line[:5] for line in lines if " finished after " in line][:5]
            self.assertEqual(ends, ["10:52", "10:57", "11:02", "11:07", "11:12"])
            self.assertTrue(all(TIME.match(line) or line.startswith(MORE) for line in lines))
        with self.subTest("a long sentence wraps at 100 characters"):
            first = lines.index(next(line for line in lines if "Entry: [phase 5]" in line))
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
                self.said[5:10],
                [
                    f"- Removed item: {TITLE}",
                    "Session 2 started: build of 1 open item. Opus, effort medium, no time limit.",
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
                f"- Closed item: {TITLE}",
                "Session 2 finished after 5 minutes: draft docs/epics/sweep-counts.md: wait lost 0.81." + PLAN,
                f"Session 3 finished after 5 minutes: {decided}{PLAN}",
                f"- New item: {TITLE_70}",
                "- New decision: D70 - The 18 candidates enter the seed vocabulary",
                "Session 4 finished after 5 minutes: 1 item closed." + PLAN,
                f"- Closed item: {TITLE_70}",
                "  Done: the seed vocabulary holds the 18 candidates.",
                f"- New entry: {shown(NEW)}",
                "Session 5 finished after 5 minutes: 1 entry handled." + PLAN,
                "Its commits: git log 56fc961..0000006",
                f"The report is saved in {self.report_file}",
                "Waits for you:",
                "- Draft: Every sweep parses views and per-emoji reactions, and then it discards them.",
                "  /brainstorming",
            ],
        )
        with self.subTest("the file holds every printed line"):
            self.assertEqual(printed(self.report_file), out)
        Path("docs/epics/sweep-counts.md").unlink()  # the draft file of the run above would wait in every later run
        self.report_file.unlink()  # the report of the run above would give the next run a name with `-2`
        with self.subTest("an item whose text changes is not closed"):
            self.write([ITEM, ITEM_2])
            self.run_loop("1", sessions=[self.then(items=[ITEM + " It waits for the entry below.", ITEM_2])])
            done = self.said[self.said.index("What the run did:") + 1 :]
            self.assertEqual(
                done[:3],
                [
                    "Session 1 finished after 5 minutes: no item closed." + PLAN,
                    f"- Changed item: {TITLE}",
                    "No commit in this run.",
                ],
            )
            self.report_file.unlink()
        with self.subTest("no commit in the run"):
            self.git = FakeGit()
            self.write([ITEM])
            code, out, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                self.said[7:],
                [
                    "What the run did:",
                    "Session 1 finished after 5 minutes: no item closed." + PLAN,
                    "No commit in this run.",
                    f"The report is saved in {self.report_file}",
                    "Nothing waits for you.",
                ],
            )
            self.assertEqual(printed(self.report_file), out)
        with self.subTest("each line is in the file when it prints"):
            self.write([ITEM])
            self.report_file.unlink()

            def session():
                self.assertEqual(printed(self.report_file), self.out.getvalue())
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
                    self.said[-2].startswith(f"The report could not be saved in {self.reports / f'toy-{STAMP}.txt'}: "),
                    self.said[-2],
                )
        with self.subTest("a failed start check writes no file"):
            self.reports = self.root.parent / "other-reports"
            self.assertEqual(self.run_loop("0"), (2, "", "bad number of sessions: 0\n"))
            self.assertFalse(self.reports.exists())

    def test_14_report_name_exists(self):
        second, third = (self.reports / f"toy-{STAMP}-{number}.txt" for number in (2, 3))
        _, first_out, _ = self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.said[-2], f"The report is saved in {self.report_file}")
        self.git = FakeGit()
        self.write([ITEM])
        _, out, _ = self.run_loop("1", sessions=[self.then()])
        self.assertEqual(self.said[-2], f"The report is saved in {second}")
        self.assertNotEqual(out, first_out)
        self.assertEqual(sorted(self.reports.iterdir()), [second, self.report_file])
        with self.subTest("each file holds the lines of its own run"):
            self.assertEqual(printed(self.report_file), first_out)
            self.assertEqual(printed(second), out)
        with self.subTest("the third run of the same minute"):
            self.write([ITEM])
            _, out, _ = self.run_loop("1", sessions=[self.then()])
            self.assertEqual(self.said[-2], f"The report is saved in {third}")
            self.assertEqual(sentences(second.read_bytes().decode("utf-8"))[-2], f"The report is saved in {second}")
        with self.subTest("a Jev log of another run takes the name too"):
            for path in (self.report_file, second, third):
                path.unlink()
            self.report_file.with_suffix(".jev").write_bytes(b'{"cost": 1.0}\n')
            self.write([], [NEW])
            self.run_loop("1", sessions=[self.then(entries=[], jev=[2e-05])])
            self.assertEqual(self.said[-2], f"The report is saved in {second}")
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
            self.said[3:7],
            [
                "Session 1 started: build of 1 open item. Opus, effort medium, no time limit.",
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
                    self.assertEqual(self.said[4], "Session 1 finished after 5 minutes: 1 item closed.")
            with self.subTest("a probe over its time limit"):
                self.write([ITEM])

                def slow():
                    raise TimeoutError

                code, _, _ = self.run_loop("1", sessions=[self.then(items=[])], probe=slow)
                self.assertEqual((code, self.said[2]), (0, "Plan used now: unknown. The start probe found no plan numbers."))
            with self.subTest("a session brings the numbers later"):
                self.write([ITEM, ITEM_2])
                code, _, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2], events=[limits(0.2, 0.4)]), self.then(items=[])], probe=probe())
                self.assertEqual(self.said[4], "Session 1 finished after 5 minutes: 1 item closed. Plan used: 5-hour 20%, week 40%.")
        with self.subTest("a third window counts like the weekly one, before session 1"):
            self.write([ITEM])
            code, _, _ = self.run_loop(probe=probe(limits(seven_day_opus=1.0)))
            self.assertEqual(code, 0)
            self.assertEqual(self.said[2], "Plan used now: 5-hour 10%, week 30%, seven day opus 100%.")
            self.assertEqual(self.said[3], "Run stopped: the seven day opus limit is 100% used, at or above your line of 100%.")
            self.assertEqual(self.claude.calls, [])
        with self.subTest("a weekly window that is rejected stops the run"):
            code, _, _ = self.run_loop(probe=probe(limits(week=0.5, week_status="rejected")))
            self.assertEqual((code, self.said[3]), (0, "Run stopped: the weekly limit is reached."))
        for mode in ("week", "5h"):
            with self.subTest("the week line stops the run in both modes", mode=mode):
                self.write([ITEM])
                code, _, _ = self.run_loop("--until", mode, probe=probe(limits(week=1.0)))
                self.assertEqual((code, self.said[3]), (0, "Run stopped: the weekly limit is 100% used, at or above your line of 100%."))
                self.assertEqual(self.claude.calls, [])
                code, _, _ = self.run_loop("1", "--until", mode, "--week-line", "81", sessions=[build()], probe=probe(limits(week=0.80)))
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("the headroom: the biggest rise of one session of the same kind, or of any kind"):
            self.write([ITEM, ITEM_2], [NEW])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            sessions = [
                self.then(entries=[owner], events=[limits(week=0.90), limits(week=0.94)]),  # a triage: +4
                self.then(items=[ITEM_2], events=[limits(week=0.94), limits(week=0.96)]),  # a build: +2
                self.then(items=[], events=[limits(week=0.96), limits(week=0.97)]),  # 96 + 2 < 100: it starts; +1
            ]
            code, _, _ = self.run_loop(sessions=sessions, probe=probe(limits(week=0.90)))
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 3)
            # A design has no session yet: it takes the biggest rise of any kind, the triage's 4.
            self.assertIn(
                "Run stopped: the weekly limit is 97% used, and the next design session would likely bring it to your line"
                " of 100%.",
                self.said,
            )
        with self.subTest("a drop after a reset counts as 0"):
            # The weekly use falls from 80% to 20% during session 1. Counted as a rise of 60, the next build would
            # stop at the line of 45%.
            self.write([ITEM, ITEM_2])
            first = self.then(items=[ITEM_2], events=[limits(week=0.80), limits(week=0.20)])
            code, _, _ = self.run_loop("2", "--week-line", "45", sessions=[first, build()], probe=probe(limits(week=0.30)))
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
        for use in (0.95, 0.99):
            with self.subTest("--until week: a session starts below 100% of the 5-hour limit", use=use):
                self.write([ITEM, ITEM_2])
                first = self.then(items=[ITEM_2], events=[limits(five=use - 0.3), limits(five=use)])  # a rise of 30
                code, _, _ = self.run_loop("2", sessions=[first, build()], probe=probe(limits(five=use - 0.3)))
                self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (0, 2, []))
        with self.subTest("the 5-hour limit at 100%: the run waits for its reset, then goes on"):
            self.write([ITEM])
            resets = BASE + 3600  # 11:47
            code, out, _ = self.run_loop("1", sessions=[build()], probe=probe(limits(five=1.0, resets=resets)))
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[3:6],
                [
                    "The 5-hour limit is 100% used. The run waits for its reset at 11:47.",
                    "The 5-hour limit is reset. The run goes on.",
                    "Session 1 started: build of 1 open item. Opus, effort medium, no time limit.",
                ],
            )
            lines = [line for line in out.splitlines() if "The 5-hour limit is" in line]
            self.assertTrue(lines[0].startswith("10:47 |  The 5-hour limit is 100% used."), lines)
            self.assertTrue(lines[1].startswith("11:48 |  The 5-hour limit is reset."), lines)
            self.assertEqual(self.clock.sleeps, [auto_loop.POLL_SECONDS] * 3660)
            self.assertIn("Session 1 finished after 5 minutes: 1 item closed. Plan used: week 30%.", self.said)
        with self.subTest("--until 5h: the headroom brings the 5-hour limit to 100%, and the run stops"):
            self.write([ITEM, ITEM_2])
            first = self.then(items=[ITEM_2], events=[limits(five=0.60), limits(five=0.85)])  # +25
            code, _, _ = self.run_loop("2", "--until", "5h", sessions=[first], probe=probe(limits(five=0.60)))
            self.assertIn("Run stopped: the 5-hour limit is 85% used, and the next build would likely reach it.", self.said)
            self.assertEqual((len(self.claude.calls), self.clock.sleeps), (1, []))
        with self.subTest("--until 5h stops at the 5-hour limit"):
            self.write([ITEM])
            code, _, _ = self.run_loop("--until", "5h", probe=probe(limits(five=0.91)))
            self.assertEqual((code, self.said[3]), (0, "Run stopped: the 5-hour limit is 91% used."))
            self.assertEqual(self.said[0], "Run started in toy. It stops at the 5-hour limit, or when the weekly limit reaches 100%.")
            self.assertEqual((self.claude.calls, self.clock.sleeps), ([], []))
        with self.subTest("a rejected 5-hour window waits; with no reset time the run stops"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[build()], probe=probe(limits(five=0.5, five_status="rejected", resets=BASE + 600)))
            self.assertEqual(self.said[3], "The 5-hour limit is reached. The run waits for its reset at 10:57.")
            self.assertEqual(len(self.claude.calls), 1)
            event = limits(five=1.0)
            del event["rate_limit_info"]["unifiedWindows"]["five_hour"]["resetsAt"]
            self.write([ITEM])
            code, _, _ = self.run_loop(probe=probe(event))
            self.assertEqual(self.said[3], "Run stopped: the 5-hour limit is 100% used, and its reset time is unknown.")
        with self.subTest("a warning during a session prints once, live"):
            self.write([ITEM])
            near = limits(week=0.76, week_status="allowed_warning")
            code, _, _ = self.run_loop("1", sessions=[build(near, near)])
            self.assertEqual(self.said[4], "Warning: the weekly limit is 76% used and close to its end.")
            self.assertEqual(self.said[5], "Session 1 finished after 5 minutes: 1 item closed. Plan used: 5-hour 10%, week 76%.")
        with self.subTest("Ctrl+C during the wait stops the run"):
            self.write([ITEM])

            def sleep(seconds):
                raise KeyboardInterrupt

            code, _, _ = self.run_loop(probe=probe(limits(five=1.0)), sleep=sleep)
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

    def test_19_a_session_that_the_5_hour_limit_cuts_goes_on_after_the_reset(self):
        hit = "You've hit your session limit - resets 11:47am (Europe/Berlin)"

        def cut(minutes=20, resets="in an hour", started="s1", first=(), week=0.30, code=1, **more):
            """A part that the 5-hour limit cuts after these minutes; by default its reset comes an hour later."""

            def part():
                self.clock.now += minutes * 60
                at = self.clock.now + 3600 if resets == "in an hour" else resets
                event = limits(five=1.0, week=week, five_status="rejected", resets=at)
                return stream(hit, code=code, events=[*first, event], started=started, **more)

            return part

        def resumed(command):
            """The session id that a command resumes; None for a new session."""
            return command[command.index("--resume") + 1] if "--resume" in command else None

        with self.subTest("a build: the cut line, the wait, the same command with --resume and the /goal line"):
            self.write([ITEM])
            code, out, _ = self.run_loop("1", sessions=[cut(), self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(
                self.said[4:10],
                [
                    "Warning: the 5-hour limit is reached.",
                    "Session 1 was cut by the 5-hour limit. The run waits for its reset at 12:07. To go on by hand:"
                    " claude --resume s1",
                    "Session 1 goes on after the reset.",
                    "Session 1 finished after 25 minutes, cut 1 time by the 5-hour limit: 1 item closed. Plan used: week 30%.",
                    f"- Removed item: {TITLE}",
                    "Run stopped: it started 1 session, the most you allowed.",
                ],
            )
            self.assertIn("12:08 |  Session 1 goes on after the reset.", out)
            self.assertEqual(self.clock.sleeps, [auto_loop.POLL_SECONDS] * 3660)
            (first, env, minutes), (second, env_2, minutes_2) = self.claude.calls
            self.assertEqual(second, first + ["--resume", "s1"])  # the same prompt, effort and options
            self.assertEqual((first[2], env_2, minutes, minutes_2), (GOAL, env, None, None))
            self.assertIn("Total: 1 session in 1 hour 26 minutes. Tokens: 142,000 units", self.said[11])
            self.assertEqual(self.said.count("What the run did:"), 1)
        for step, items, entries, after, limit in (
            ("triage", [], [NEW], dict(entries=[NEW.replace("[phase 2]", "[phase 2] [owner]")]), 30),
            ("design", [], [MAIN], dict(entries=[], result="AUTO DESIGN decided D2: the greeting moves."), 90),
        ):
            with self.subTest("the other steps send the prompt of a session run by hand", step=step):
                self.write(items, entries)
                code, _, _ = self.run_loop("1", sessions=[cut(), self.then(minutes=10, **after)])
                self.assertEqual(code, 0)
                (first, env, minutes), (second, env_2, minutes_2) = self.claude.calls
                self.assertEqual(second[2], auto_loop.RESUME_PROMPT)
                self.assertEqual(second[:2] + second[3:], first[:2] + first[3:] + ["--resume", "s1"])
                self.assertEqual(env_2, env)
                self.assertEqual((minutes, minutes_2), (limit, limit - 20))  # the time limit counts no wait
                self.assertTrue(
                    any(line.startswith("Session 1 finished after 30 minutes, cut 1 time by the 5-hour limit: ") for line in self.said),
                    self.said,
                )
        with self.subTest("each part takes its own id: from its result, else from its init event"):
            self.write([ITEM])
            parts = [cut(session_id="r1"), cut(started="s2"), self.then(items=[])]
            code, _, _ = self.run_loop("1", sessions=parts)
            self.assertEqual(code, 0)
            self.assertEqual([resumed(command) for command, _, _ in self.claude.calls], [None, "r1", "s2"])
            self.assertIn("Session 1 was cut by the 5-hour limit. The run waits for its reset at 13:28. To go on by hand: claude --resume s2", self.said)
            self.assertIn("Session 1 finished after 45 minutes, cut 2 times by the 5-hour limit: 1 item closed.", " ".join(self.said))
        rejected = stream(hit, code=1, events=[limits(five=1.0, five_status="rejected")])[1]
        not_cuts = {
            "another window is rejected": stream(hit, code=1, events=[limits(week=1.0, week_status="rejected")]),
            "an error without a rejected 5-hour window": stream(hit, code=1, events=[limits(five=0.99)]),
            "the time limit": (TimeoutError(), rejected, ""),
            "Ctrl+C": (KeyboardInterrupt(), rejected, ""),
        }
        for name, part in not_cuts.items():
            with self.subTest("not a cut", name=name):
                self.write([], [MAIN])  # a design: it has a time limit
                code, _, _ = self.run_loop(sessions=[part])
                self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (1, 1, []))
                self.assertFalse(any("was cut" in line for line in self.said), self.said)
        with self.subTest("not a cut: a rejected 5-hour window in a part that ends well"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[], events=[limits(five=1.0, five_status="rejected")])])
            self.assertEqual((code, len(self.claude.calls)), (0, 1))
            self.assertIn("Session 1 finished after 5 minutes: 1 item closed. Plan used: 5-hour 100%, week 30%.", self.said)
        with self.subTest("a session may be cut 3 times; a fourth cut fails it"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[cut(), cut(), cut(), cut()])
            self.assertEqual((code, len(self.claude.calls)), (1, 4))
            self.assertIn(
                "Session 1 finished after 1 hour 20 minutes, cut 4 times by the 5-hour limit: a session may be cut 3"
                " times. To go on by hand: claude --resume s1. Plan used: 5-hour 100%, week 30%.",
                self.said,
            )
            self.assertEqual(self.said.count("Session 1 goes on after the reset."), 3)
            self.assertIn("Run stopped: session 1 failed.", self.said)
        for name, part, why in (
            ("no reset time", cut(resets=None), "its reset time is unknown. To go on by hand: claude --resume s1"),
            ("no session id", cut(started=None), "its session id is unknown"),
        ):
            with self.subTest("a cut fails the session", name=name):
                self.write([ITEM])
                code, _, _ = self.run_loop(sessions=[part])
                self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (1, 1, []))
                self.assertIn(f"Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: {why}.", " ".join(self.said))
        with self.subTest("the weekly rise counts over all parts, and a cut session keeps no 5-hour rise"):
            self.write([ITEM, ITEM_2])
            runs = []
            loop = auto_loop.Run.loop
            parts = [
                cut(first=[limits(five=0.50, week=0.30)], week=0.33),
                self.then(items=[ITEM_2], events=[limits(five=0.02, week=0.33), limits(five=0.40, week=0.36)]),
            ]
            with mock.patch.object(auto_loop.Run, "loop", lambda run: runs.append(run) or loop(run)):
                code, _, _ = self.run_loop("2", "--week-line", "40", sessions=parts)
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 2)
            rises = runs[0].rises["build"]
            self.assertEqual(set(rises), {"seven_day"})
            self.assertAlmostEqual(rises["seven_day"], 0.06)
            # 36 + 6 reaches the line of 40; the rise of the last part alone, 3, would not.
            self.assertIn(
                "Run stopped: the weekly limit is 36% used, and the next build would likely bring it to your line of 40%.",
                self.said,
            )

    def test_20_the_safety_rules_of_a_cut(self):
        hit = "You've hit your session limit - resets 11:47am (Europe/Berlin)"
        rejected = dict(code=1, result=hit, events=[limits(five=1.0, five_status="rejected", resets=BASE + 3600)])

        def cut(minutes=20, resets="in an hour", week=0.30, first=()):
            def part():
                self.clock.now += minutes * 60
                at = self.clock.now + 3600 if resets == "in an hour" else resets
                return stream(hit, code=1, events=[*first, limits(five=1.0, week=week, five_status="rejected", resets=at)])

            return part

        with self.subTest("a cut build that is done ends with no resume"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[self.then(items=[], commit="Fix the README", minutes=20, **rejected)])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (0, 1, []))
            self.assertIn(
                "Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: 1 item closed."
                " Plan used: 5-hour 100%, week 30%.",
                self.said,
            )
            self.assertFalse(any("was cut" in line for line in self.said), self.said)
        with self.subTest("a cut triage that is done ends with no resume"):
            self.write([], [NEW])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            code, _, _ = self.run_loop("1", sessions=[self.then(entries=[owner], minutes=20, **rejected)])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (0, 1, []))
            self.assertIn("Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: 1 entry handled.", " ".join(self.said))

        def no_result(**state):
            def part():
                code, lines, err = self.then(minutes=20, **state, **rejected)()
                return code, lines[:-1], err  # its `result` line, the last one, never came

            return part

        with self.subTest("a cut build that is done, with no result line, ends with no resume"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[no_result(items=[], commit="Fix the README")])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (0, 1, []))
            self.assertIn("Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: 1 item closed.", " ".join(self.said))
            self.assertFalse(any("was cut" in line for line in self.said), self.said)
        with self.subTest("a cut triage that is done, with no result line, ends with no resume"):
            self.write([], [NEW])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            code, _, _ = self.run_loop("1", sessions=[no_result(entries=[owner])])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (0, 1, []))
            self.assertIn("Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: 1 entry handled.", " ".join(self.said))
            self.assertFalse(any("was cut" in line for line in self.said), self.said)

        def dirty():
            self.git.status = [" M README.md"]
            return self.then(items=[], minutes=20, **rejected)()

        def clean():
            self.git.status = []
            return self.then(items=[])()

        with self.subTest("a cut build with a closed item but changes left goes on"):
            self.git = FakeGit()
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[dirty, clean])
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
            self.assertIn("Session 1 goes on after the reset.", self.said)
        with self.subTest("a cut design goes on, even with its entry gone"):
            self.write([], [MAIN])
            parts = [self.then(entries=[], minutes=20, **rejected), self.then(entries=[], result="AUTO DESIGN decided D2: done.")]
            code, _, _ = self.run_loop("1", sessions=parts)
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
            self.assertEqual(self.claude.prompts()[1], auto_loop.RESUME_PROMPT)
        with self.subTest("after the wait, a weekly window at the week line stops the run and fails the session"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[cut(week=1.0)])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (1, 1, [auto_loop.POLL_SECONDS] * 3660))
            why = "the weekly limit is 100% used, at or above your line of 100%. To go on by hand: claude --resume s1"
            self.assertIn(
                f"Session 1 finished after 20 minutes, cut 1 time by the 5-hour limit: {why}. Plan used: week 100%.", self.said
            )
            self.assertIn(f"Run stopped: session 1 failed after the wait: {why}.", self.said)
            self.assertNotIn("Session 1 goes on after the reset.", self.said)
        with self.subTest("after the wait, a rejected weekly window stops the run"):
            self.write([ITEM])

            def week_rejected():
                self.clock.now += 20 * 60
                event = limits(five=1.0, five_status="rejected", week=0.50, week_status="rejected", resets=self.clock.now + 3600)
                return stream(hit, code=1, events=[event])

            code, _, _ = self.run_loop(sessions=[week_rejected])
            self.assertEqual((code, len(self.claude.calls)), (1, 1))
            self.assertIn(
                "Run stopped: session 1 failed after the wait: the weekly limit is reached. To go on by hand: claude --resume s1.",
                self.said,
            )
        with self.subTest("after the wait, the week line takes no headroom"):
            self.write([ITEM])
            code, _, _ = self.run_loop("1", sessions=[cut(first=[limits(week=0.30)], week=0.79), self.then(items=[])])
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
            self.assertIn("Session 1 goes on after the reset.", self.said)
        with self.subTest("a reset time in the past: a 5-minute wait that does not count toward the 3 cuts"):
            self.write([ITEM])
            parts = [cut(resets=BASE), cut(), cut(resets=BASE), cut(), cut(), self.then(items=[])]
            code, _, _ = self.run_loop("1", sessions=parts)
            self.assertEqual((code, len(self.claude.calls)), (0, 6))
            self.assertIn(
                "Session 1 was cut by the 5-hour limit. Its reset time 10:47 is past, so the run waits 5 minutes."
                " To go on by hand: claude --resume s1",
                self.said,
            )
            self.assertEqual(self.clock.sleeps[:300], [auto_loop.POLL_SECONDS] * 300)
            self.assertIn("cut 5 times by the 5-hour limit: 1 item closed.", " ".join(self.said))
        with self.subTest("three cuts in a row with a past reset time fail the session"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[cut(resets=BASE), cut(resets=BASE), cut(resets=BASE)])
            self.assertEqual((code, len(self.claude.calls), self.clock.sleeps), (1, 3, [auto_loop.POLL_SECONDS] * 600))
            self.assertIn(
                "Session 1 finished after 1 hour, cut 3 times by the 5-hour limit: its reset time was past 3 times in a"
                " row. To go on by hand: claude --resume s1. Plan used: 5-hour 100%, week 30%.",
                self.said,
            )
        with self.subTest("a past reset time between two others breaks the row"):
            self.write([ITEM])
            parts = [cut(resets=BASE), cut(resets=BASE), cut(), cut(resets=BASE), cut(resets=BASE), self.then(items=[])]
            code, _, _ = self.run_loop("1", sessions=parts)
            self.assertEqual((code, len(self.claude.calls)), (0, 6))

        def interrupt(seconds):
            raise KeyboardInterrupt

        with self.subTest("Ctrl+C during the wait of a cut stops the run with its summary"):
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[cut()], sleep=interrupt)
            self.assertEqual((code, len(self.claude.calls)), (1, 1))
            line = "Session 1 stopped by Ctrl+C after 20 minutes, cut 1 time by the 5-hour limit. Plan used: 5-hour 100%, week 30%."
            self.assertEqual(self.said.count(line), 2)  # when it stops, and in "What the run did"
            self.assertIn("Run stopped: you pressed Ctrl+C.", self.said)
            self.assertNotIn("Session 1 goes on after the reset.", self.said)

    def test_21_the_review_runs_at_its_own_effort(self):
        pause = "The design is written.\n\nAUTO DESIGN review docs/epics/greeting.md\n"
        decided = "AUTO DESIGN decided D2: the greeting moves to its own file."
        ended = f"decided D2: the greeting moves to its own file.{PLAN}"
        hit = "You've hit your session limit - resets 11:47am (Europe/Berlin)"
        entry = " ".join(text(MAIN).split()[:12])
        first_prompt = f"{DESIGN} Review line: 0.70. Review effort: xhigh. Entry: {entry}"

        def begin(items=(), entries=()):
            """A clean tree with these items and entries: a failed session of the subtest before left its files."""
            self.git.status = []
            self.write(items, entries)

        def paused(minutes=5, **more):
            """The design part: it writes its epic file, commits nothing yet and ends with the pause line."""

            def part():
                self.git.status = [" M docs/epics/greeting.md"]
                return self.then(pause, minutes=minutes, **more)()

            return part

        def reviewed(minutes=10, **more):
            """The review part: it persists the design, commits it and ends with a normal line."""

            def part():
                self.git.status = []
                return self.then(decided, entries=[], commit="D2", decision="D2 — The greeting moves", minutes=minutes, **more)()

            return part

        def cut(minutes=20):
            """A part that the 5-hour limit cuts; its reset comes an hour later."""

            def part():
                self.clock.now += minutes * 60
                return stream(hit, code=1, events=[limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)])

            return part

        def tool(name="Agent", parent=None):
            """A tool call in the stream; the helper tool starts a helper, and a helper's own call has a parent."""
            block = {"type": "tool_use", "id": "toolu_1", "name": name, "input": {"prompt": "Review it.", "effort": "xhigh"}}
            return {"type": "assistant", "message": {"role": "assistant", "content": [block]}, "parent_tool_use_id": parent}

        def parts():
            """Each part's prompt, effort and the session id it resumes."""
            return [
                (command[2], command[command.index("--effort") + 1], command[command.index("--resume") + 1] if "--resume" in command else None)
                for command, _, _ in self.claude.calls
            ]  # fmt: skip

        def warned():
            return [line for line in self.said if line.startswith("Warning")]

        with self.subTest("the pause starts the review part: the same command at the review effort, resumed, 'review it'"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[paused(), reviewed()])
            self.assertEqual(code, 0)
            (first, env, minutes), (second, env_2, minutes_2) = self.claude.calls
            self.assertEqual(parts(), [(first_prompt, "high", None), ("review it", "xhigh", "s1")])
            same = [*first[:2], "review it", *first[3:], "--resume", "s1"]
            same[same.index("--effort") + 1] = "xhigh"
            self.assertEqual((second, env_2), (same, env))
            self.assertEqual((minutes, minutes_2), (90, 85))  # the time limit counts both parts
            self.assertEqual(
                self.said[1:9],
                [
                    EFFORTS,
                    PLAN_NOW,
                    "Session 1 started: design of one queue entry. Opus, effort high, up to 90 minutes.",
                    f"Entry: {shown(MAIN)}",
                    "Session 1 starts its review on Opus at effort xhigh.",
                    f"Session 1 finished after 15 minutes: {ended}",
                    "- New decision: D2 - The greeting moves",
                    "Run stopped: it started 1 session, the most you allowed.",
                ],
            )
            # The units of both parts count.
            self.assertIn(f"Total: 1 session in 15 minutes. Tokens: 142,000 units, a weighted count of tokens.{PLAN}", self.said)
            self.assertIn("Session 1 starts its review on Opus at effort xhigh.", self.report_file.read_text("utf-8"))
            self.assertEqual(warned(), [])
        with self.subTest("with modelUsage, the resumed review part adds only its growth: 56,998, then 59,820 (D176)"):
            begin([], [MAIN])
            self.run_loop(
                "1",
                sessions=[paused(modelUsage=MODEL_USAGE, session_id="s1"), reviewed(modelUsage=RESUMED_USAGE, session_id="s1")],
            )
            self.assertIn(f"Total: 1 session in 15 minutes. Tokens: 59,820 units, a weighted count of tokens.{PLAN}", self.said)
        with self.subTest("the review part resumes the id of the pause's result, else that of its init event"):
            begin([], [MAIN])
            self.run_loop("1", sessions=[paused(started="s2", session_id="r1"), reviewed()])
            self.assertEqual(parts()[1], ("review it", "xhigh", "r1"))
        with self.subTest("no limit check between the parts: the review part starts at a 5-hour use of 95%"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("1", "--until", "5h", sessions=[paused(events=[limits(five=0.95)]), reviewed()])
            self.assertEqual((code, len(self.claude.calls)), (0, 2))
        with self.subTest("the pause keeps to the efforts that the owner gave"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("--b-effort", "medium", "--r-effort", "high", sessions=[paused(30), reviewed(30)])
            self.assertEqual(code, 0)
            named = first_prompt.replace("Review effort: xhigh", "Review effort: high")
            self.assertEqual(parts(), [(named, "medium", None), ("review it", "high", "s1")])
            self.assertEqual([minutes for _, _, minutes in self.claude.calls], [90, 60])
            self.assertEqual(self.said[1], "Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Opus at effort medium. Reviews use Opus at effort high.")
            self.assertIn("Session 1 starts its review on Opus at effort high.", self.said)
            self.assertIn(f"Session 1 finished after 1 hour: {ended}", self.said)
        with self.subTest("equal efforts: the prompt names no review effort, and a helper start warns of nothing"):
            begin([], [MAIN])
            part = self.then(decided, entries=[], commit="D2", events=[tool()])
            code, _, _ = self.run_loop("1", "--r-effort", "high", sessions=[part])
            self.assertEqual(code, 0)
            self.assertEqual(self.claude.prompts(), [f"{DESIGN} Review line: 0.70. Entry: {entry}"])
            self.assertEqual(self.said[1], "Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Opus at effort high. Reviews use Opus at effort high.")
            self.assertEqual(warned(), [])
        for level in auto_loop.EFFORTS:
            with self.subTest("each level is a review effort", level=level):
                begin([], [MAIN])
                code, _, _ = self.run_loop("1", f"--r-effort={level}", sessions=[paused(), reviewed()])
                self.assertEqual(code, 0)
                self.assertEqual(parts()[1][1], level)
                self.assertTrue(self.said[1].endswith(f" Reviews use Opus at effort {level}."), self.said[1])
        with self.subTest("a helper start before the pause warns once, and the session is judged as today"):
            begin([], [MAIN])
            part = self.then(decided, entries=[], commit="D2", events=[tool("Bash"), tool(), tool(parent="toolu_0"), tool()])
            code, _, _ = self.run_loop("1", sessions=[part])
            self.assertEqual(code, 0)
            warning = "Warning: session 1 started its review without the pause, at effort high."
            self.assertEqual(self.said[5:7], [warning, f"Session 1 finished after 5 minutes: {ended}"])
            self.assertEqual(warned(), [warning])
        with self.subTest("no warning for a helper of a helper before the pause, or a helper start after it"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[paused(events=[tool(parent="toolu_0")]), reviewed(events=[tool()])])
            self.assertEqual((code, warned()), (0, []))
        with self.subTest("a second pause fails the session, with its id"):
            begin([], [MAIN])
            code, _, _ = self.run_loop(sessions=[paused(), paused()])
            self.assertEqual((code, len(self.claude.calls)), (1, 2))
            self.assertIn(
                "Session 1 finished after 10 minutes: it asked for its review twice. To go on by hand: claude --resume s1."
                + PLAN,
                self.said,
            )
            self.assertIn("Run stopped: session 1 failed.", self.said)
            self.assertIn("Tokens: 142,000 units", " ".join(self.said))
        with self.subTest("a pause with no session id fails the session, with its epic file"):
            begin([], [MAIN])
            code, _, _ = self.run_loop(sessions=[paused(started=None)])
            self.assertEqual((code, len(self.claude.calls)), (1, 1))
            self.assertIn(
                "Session 1 finished after 5 minutes: its session id is unknown. Its epic file: docs/epics/greeting.md." + PLAN,
                self.said,
            )
        with self.subTest("a cut in the design part resumes at the brainstorming effort"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[cut(), paused(), reviewed()])
            self.assertEqual(code, 0)
            resume = auto_loop.RESUME_PROMPT
            self.assertEqual(parts(), [(first_prompt, "high", None), (resume, "high", "s1"), ("review it", "xhigh", "s1")])
            self.assertEqual([minutes for _, _, minutes in self.claude.calls], [90, 70, 65])
            ended_cut = "Session 1 finished after 35 minutes, cut 1 time by the 5-hour limit: decided D2: the greeting moves"
            self.assertIn(f"{ended_cut} to its own file. Plan used: week 30%.", self.said)
        with self.subTest("a cut in the review part resumes at the review effort"):
            begin([], [MAIN])
            code, _, _ = self.run_loop("1", sessions=[paused(), cut(), reviewed()])
            self.assertEqual(code, 0)
            self.assertEqual(parts(), [(first_prompt, "high", None), ("review it", "xhigh", "s1"), (resume, "xhigh", "s1")])
            self.assertEqual([minutes for _, _, minutes in self.claude.calls], [90, 85, 65])
            self.assertIn("Tokens: 213,000 units", " ".join(self.said))
        with self.subTest("the time limit counts both parts"):
            begin([], [MAIN])

            def over():
                self.clock.now += 85 * 60
                raise TimeoutError

            code, _, _ = self.run_loop(sessions=[paused(), over])
            self.assertEqual(code, 1)
            self.assertIn(
                "Session 1 finished after 1 hour 30 minutes: it ran over its time limit of 90 minutes. Files with changes:"
                " docs/epics/greeting.md." + PLAN,
                self.said,
            )
            self.assertIn("Tokens: 71,000 units", " ".join(self.said))
        for step, items, entries, after, outcome in (
            ("build", [ITEM], [], dict(items=[]), "1 item closed"),
            ("triage", [], [NEW], dict(entries=[NEW.replace("[phase 2]", "[phase 2] [owner]")]), "1 entry handled"),
        ):
            with self.subTest("a pause line in a build or a triage changes nothing", step=step):
                begin(items, entries)
                code, _, _ = self.run_loop("1", sessions=[self.then(pause, **after)])
                self.assertEqual((code, len(self.claude.calls)), (0, 1))
                self.assertIn(f"Session 1 finished after 5 minutes: {outcome}.{PLAN}", self.said)
                self.assertFalse(any("starts its review" in line for line in self.said), self.said)

    def test_22_the_summary_names_items_by_their_title(self):
        """short-report.md, "Testing"."""
        privacy = "- [ ] **[phase 5] Privacy options in the ad and statistics services.** (D140, D137) Build the form."
        title = "[phase 5] Privacy options in the ad and statistics services."
        closed = f"- Closed item: {TITLE_2}"
        done = "  Done: the test checks the greeting."

        def summary(*sessions):
            """The lines under the end sentence of session 1 in the summary."""
            self.run_loop(str(len(sessions)), sessions=list(sessions))
            lines = self.said[self.said.index("What the run did:") + 2 :]
            return lines[: next(i for i, line in enumerate(lines) if line.startswith(("Session 2 ", "Its commits", "No commit")))]

        def ticked(item):
            return item.replace("- [ ]", "- [x]", 1)

        with self.subTest("1. an item moved to TODO_DONE.md, and a reply with a Done line"):
            self.write([ITEM_2])
            said = "I wrote the test.\nDone: the test checks the greeting.\nThe tests pass."
            self.assertEqual(summary(self.then(said, items=[], moved=[ITEM_2])), [closed, done])
        for line in ("**Done:** the test", "**Done**: the test", "- **Done:** the test", "* Done:  the test"):
            with self.subTest("2. the bold and bullet forms give the same line; a bare one gives none", line=line):
                self.write([ITEM_2])
                said = f"{line} checks the greeting.\n**Done:**\nThe tests pass."
                self.assertEqual(summary(self.then(said, items=[], moved=[ITEM_2])), [closed, done])
        with self.subTest("3. no Done line: the title only"):
            self.write([ITEM_2])
            self.assertEqual(summary(self.then("The tests pass.", items=[], moved=[ITEM_2])), [closed])
        with self.subTest("3. no final reply: the title only"):
            self.write([ITEM_2])

            def interrupted():
                self.then(items=[], moved=[ITEM_2])()
                raise KeyboardInterrupt

            self.assertEqual(summary(interrupted), [closed])
        with self.subTest("4. two closed items and two Done lines: both items, then both lines"):
            self.write([ITEM, ITEM_2])
            said = "Done: the README names python.\nDone: the test checks the greeting."
            self.assertEqual(
                summary(self.then(said, items=[], moved=[ITEM, ITEM_2])),
                [f"- Closed item: {TITLE}", closed, "  Done: the README names python.", done],
            )
        with self.subTest("5. a new decision number in the group: the same key, a changed item, no Done line"):
            self.write([privacy])
            again = privacy.replace("(D140, D137)", "(D140, D137, D138)")
            self.assertEqual(
                summary(self.then("Done: the item names D138.", items=[again])),
                [f"- Changed item: {title} (D140, D137, D138)"],
            )
        with self.subTest("6. a changed key: a removed item and a new one"):
            self.write([privacy])
            renamed = privacy.replace("Privacy options", "Privacy choices")
            self.assertEqual(
                summary(self.then(items=[renamed])),
                [
                    "- New item: [phase 5] Privacy choices in the ad and statistics services. (D140, D137)",
                    f"- Removed item: {title} (D140, D137)",
                ],
            )
        with self.subTest("7. an older item of TODO_DONE.md with the same key: still a closed item"):
            Path(auto_loop.TODO_DONE).write_bytes(f"# TODO_DONE\n\n## Now\n\n{ticked(ITEM_2)}\n".encode("utf-8"))
            self.write([ITEM_2])
            self.assertEqual(summary(self.then(items=[], moved=[ITEM_2])), [closed])
        with self.subTest("8. an item ticked during the session but not moved: a closed item"):
            self.write([ITEM_2])
            self.assertEqual(summary(self.then(items=[ticked(ITEM_2)])), [closed])
        with self.subTest("8. an item ticked before the session: no line, while it stays or when it moves"):
            for items, moved in (([ticked(ITEM_2)], [ITEM]), ([], [ITEM_2, ITEM])):
                self.write([ticked(ITEM_2), ITEM])
                self.assertEqual(summary(self.then(items=items, moved=moved)), [f"- Closed item: {TITLE}"])
        with self.subTest("9. a #### decision heading is a new decision; a changed heading with the same ID is none"):
            self.write([ITEM_2])

            def decide():
                log = Path(auto_loop.DECISION_LOG)
                text = log.read_bytes().decode("utf-8").replace("D1 — The command", "D1 — The command line")
                log.write_bytes(f"{text}\n#### D71 — The greeting moves\n".encode("utf-8"))
                return self.then(items=[], moved=[ITEM_2])()

            self.assertEqual(summary(decide), [closed, "- New decision: D71 - The greeting moves"])
        with self.subTest("10. the key: bold at the start, else the first sentence, cut at 120 characters"):
            keys = {
                "- [ ] **[phase 1]** Old items move. More.": "[phase 1] Old items move.",
                "- [ ] Fix the v2.1 layout, e.g. the grid. Then more.": "Fix the v2.1 layout, e.g. the grid.",
                "- [ ] " + "x" * 130: "x" * 120 + "...",
                "- [ ] [phase 2] A **bold** word later. More.": "[phase 2] A bold word later.",
                privacy: title,
            }
            self.assertEqual({given: auto_loop.open_items(todo([given]))[0].key for given in keys}, keys)
            self.assertEqual(auto_loop.open_items(todo([privacy]))[0].title, f"{title} (D140, D137)")
        with self.subTest("11. two open items with the same key, one closed: one closed item, no removed one"):
            twin = ITEM_2 + " The second one."
            self.write([ITEM_2, twin])
            self.assertEqual(summary(self.then(items=[twin], moved=[ITEM_2])), [closed])
        with self.subTest("12. no First in line at a build's start or in the next-step line"):
            self.write([ITEM, ITEM_2])
            self.run_loop("1", sessions=[self.then(items=[ITEM_2], moved=[ITEM])])
            self.assertEqual(
                self.said[3:5],
                [
                    "Session 1 started: build of 2 open items. Opus, effort medium, no time limit.",
                    "Session 1 finished after 5 minutes: 1 item closed." + PLAN,
                ],
            )
            self.assertIn("The next step would be a build of 1 open item.", self.said)
            self.assertFalse(any("First in line" in line for line in self.said), self.said)

    def test_23_each_session_prints_its_id(self):
        def cut(started):
            """A build part that the 5-hour limit cuts; its reset comes an hour later."""

            def part():
                self.clock.now += 20 * 60
                event = limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)
                return stream("You've hit your session limit", code=1, events=[event], started=started)

            return part

        with self.subTest("the id line comes when the session starts, between its start and end lines"):
            self.write([ITEM, ITEM_2])
            _, out, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2], started="a1"), self.then(items=[], started="b2")])
            self.assertEqual(self.ids, ["Session 1 id: a1", "Session 2 id: b2"])
            lines = sentences(out)
            self.assertEqual(lines[lines.index("Session 1 id: a1") - 1], "Session 1 started: build of 2 open items. Opus, effort medium, no time limit.")
            self.assertTrue(lines[lines.index("Session 1 id: a1") + 1].startswith("Session 1 finished after "), lines)
            with open(next(self.reports.glob("*.txt")), encoding="utf-8") as report:
                self.assertIn("|  Session 2 id: b2\n", report.read())
        with self.subTest("a resumed part prints its id only when the id is new"):
            self.write([ITEM])
            self.run_loop("1", sessions=[cut("s1"), cut("s1"), self.then(items=[], started="s3")])
            self.assertEqual(self.ids, ["Session 1 id: s1", "Session 1 id: s3"])
        with self.subTest("no id in the init event: no id line"):
            self.write([ITEM])
            self.run_loop("1", sessions=[self.then(items=[], started=None)])
            self.assertEqual(self.ids, [])


    def test_24_each_session_prints_its_item_lines_live(self):
        """short-report.md, "Live item lines (D135)", "Testing"."""
        closed, done = f"- Closed item: {TITLE_2}", "  Done: the test checks the greeting."

        def after(line):
            """The lines that follow the first line that starts with these words."""
            return self.said[next(i for i, said in enumerate(self.said) if said.startswith(line)) + 1 :]

        with self.subTest("1. a closed item and its Done line follow the end line, before the next start"):
            self.write([ITEM_2, ITEM])
            said = "I wrote the test.\nDone: the test checks the greeting."
            self.run_loop("2", sessions=[self.then(said, items=[ITEM], moved=[ITEM_2]), self.then()])
            self.assertEqual(
                after("Session 1 finished after ")[:3],
                [closed, done, "Session 2 started: build of 1 open item. Opus, effort medium, no time limit."],
            )
            self.assertEqual(after("What the run did:")[1:3], [closed, done])  # the run-end list stays
        with self.subTest("2. a session that changed nothing prints no line after its end line"):
            self.write([ITEM_2, ITEM])
            self.run_loop("2", sessions=[self.then()])
            self.assertEqual(after("Session 1 finished after ")[0], "Run stopped: no progress.")
        with self.subTest("3. a session that Ctrl+C stopped prints its closed item after its stop line"):
            self.write([ITEM_2])

            def interrupted():
                self.then(items=[], moved=[ITEM_2])()
                raise KeyboardInterrupt

            self.run_loop(sessions=[interrupted])
            self.assertEqual(after("Session 1 stopped by Ctrl+C after ")[:2], [closed, "Run stopped: you pressed Ctrl+C."])

    def mcp_file(self, content):
        """Write the project's `.mcp.json`: these bytes, or this object as JSON."""
        Path(auto_loop.MCP_FILE).write_bytes(content if isinstance(content, bytes) else json.dumps(content).encode("utf-8"))

    def allowed(self):
        """The `--allowedTools` list of each session and resume of the run."""
        return [command[command.index("--allowedTools") + 1] for command, _, _ in self.claude.calls]

    def mcp_lines(self):
        """What the run printed about `.mcp.json`."""
        return [line for line in self.said if ".mcp.json" in line]

    def cut_part(self):
        """A part of a session that the 5-hour limit cuts; the run resumes it after the reset."""
        self.clock.now += 20 * 60
        event = limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)
        return stream("You've hit your session limit", code=1, events=[event])

    def test_25_no_mcp_file_leaves_the_command_as_it_was(self):
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.allowed(), ["Bash,PowerShell,Read"])
        self.assertEqual(self.mcp_lines(), [])

    def test_26_one_server_gets_its_rule_in_every_session_and_resume(self):
        rule = "Bash,PowerShell,Read,mcp__godot"
        with self.subTest("one build"):
            self.mcp_file({"mcpServers": {"godot": {"command": "node"}}})
            self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(self.allowed(), [rule])
            self.assertEqual(self.mcp_lines(), [])
        with self.subTest("a session that the limit cuts: its resume has the rule too"):
            self.write([ITEM])
            self.run_loop("1", sessions=[self.cut_part, self.then(items=[])])
            self.assertEqual(self.allowed(), [rule, rule])
        with self.subTest("the build, design and triage of a run"):
            self.five_sessions()
            self.assertEqual(self.allowed(), [rule] * 5)
        with self.subTest("the file is read again for each session"):
            self.write([ITEM, ITEM_2])

            def adds_a_server():
                self.mcp_file({"mcpServers": {"godot": {}, "fresh": {}}})
                return self.then(items=[ITEM_2])()

            self.run_loop("2", sessions=[adds_a_server, self.then(items=[])])
            self.assertEqual(self.allowed(), [rule, f"{rule},mcp__fresh"])
        with self.subTest("no servers: no rule and no line"):
            self.write([ITEM])
            self.mcp_file({"mcpServers": {}})
            self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(self.allowed(), ["Bash,PowerShell,Read"])
            self.assertEqual(self.mcp_lines(), [])

    def test_27_two_servers_get_their_rules_in_the_order_of_the_file(self):
        self.mcp_file({"mcpServers": {"zeta": {}, "alpha-1": {}}})
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.allowed(), ["Bash,PowerShell,Read,mcp__zeta,mcp__alpha-1"])

    def test_28_a_broken_file_warns_once_per_session_and_the_run_goes_on(self):
        line = ".mcp.json unreadable: MCP tools not allowed"
        for name, content in (
            ("no JSON", b"{not json"),
            ("no UTF-8", b'{"mcpServers": {"caf\xe9": {}}}'),
            ("no object", []),
            ("no mcpServers", {}),
            ("mcpServers is no object", {"mcpServers": ["godot"]}),
        ):
            with self.subTest(name):
                self.mcp_file(content)
                self.write([ITEM])
                code, _, _ = self.run_loop("1", sessions=[self.then(items=[])])
                self.assertEqual(code, 0)
                self.assertEqual(self.allowed(), ["Bash,PowerShell,Read"])
                self.assertEqual(self.mcp_lines(), [line])
        with self.subTest("the line repeats for each session, but not for a resume"):
            self.write([ITEM, ITEM_2])
            self.run_loop("2", sessions=[self.cut_part, self.then(items=[ITEM_2]), self.then(items=[])])
            self.assertEqual(len(self.claude.calls), 3)
            self.assertEqual(self.mcp_lines(), [line, line])

    def test_29_a_file_with_a_bom_reads_like_one_without(self):
        self.mcp_file('﻿{"mcpServers": {"godot": {}}}'.encode("utf-8"))
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.allowed(), ["Bash,PowerShell,Read,mcp__godot"])
        self.assertEqual(self.mcp_lines(), [])

    def test_30_a_name_that_no_rule_can_hold_is_skipped_with_its_line(self):
        self.mcp_file({"mcpServers": {"my.srv": {}, "good_one": {}, "my__srv": {}, "": {}}})
        self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(self.allowed(), ["Bash,PowerShell,Read,mcp__good_one"])
        self.assertEqual(
            self.mcp_lines(),
            [f'.mcp.json server "{name}" skipped: name not usable in a rule' for name in ("my.srv", "my__srv", "")],
        )

    def kinds(self):
        """What each session of the run was: a build, a triage, or the first word of the entry it designed."""
        return [
            "build" if prompt == GOAL else "triage" if "triage" in prompt else prompt.split(" Entry: ")[1].split()[0]
            for prompt in self.claude.prompts()
        ]

    def choose(self, items=(), entries=(), skipped=(), blocked=(), held=()):
        return auto_loop.choose_step(todo(items, entries), set(skipped), set(blocked), set(held))

    def test_31_a_build_that_waits_and_changed_one_item_blocks_only_that_item(self):
        waited = ITEM + " It waits for the owner."
        self.write([ITEM, ITEM_2])
        sessions = [self.then(WAITS, items=[waited, ITEM_2]), self.then(items=[waited])]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual((code, self.kinds()), (0, ["build", "build"]))
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_32_a_build_that_waits_and_changed_nothing_blocks_every_open_item(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop(sessions=[self.then(WAITS)])
        self.assertEqual((code, self.kinds()), (0, ["build"]))
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_33_a_new_item_is_free_and_the_blocked_items_stay_blocked(self):
        self.write([ITEM], [MAIN])
        sessions = [
            self.then(WAITS),
            self.then("AUTO DESIGN decided D2: a new item.", items=[ITEM, ITEM_2], entries=[]),
            self.then(items=[ITEM]),
        ]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual((code, self.kinds()), (0, ["build", "`main.py`", "build"]))
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    # loop-order.md, "A new text no longer frees a blocked item (D180)", tests 1-4.
    def test_34_a_changed_text_with_the_old_title_frees_no_item(self):
        changed = ITEM + " The long text is right (D2)."
        self.assertEqual(key(changed), key(ITEM))
        design = self.then("AUTO DESIGN decided D2: the long text.", items=[changed, ITEM_2], entries=[])
        self.run_new(items=[ITEM, ITEM_2], entries=[MAIN], sessions=[self.then(WAITS), design])
        self.assertEqual(self.kinds(), ["build", "`main.py`"])
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_34b_a_new_title_frees_that_item_alone(self):
        renamed = ITEM.replace("names the right command", "names both commands")
        sessions = [
            self.then(WAITS),
            self.then("AUTO DESIGN decided D2: both commands.", items=[renamed, ITEM_2], entries=[]),
            self.then(items=[ITEM_2]),
        ]
        self.run_new(items=[ITEM, ITEM_2], entries=[MAIN], sessions=sessions)
        self.assertEqual(self.kinds(), ["build", "`main.py`", "build"])
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_34c_a_blocked_item_that_is_edited_again_stays_blocked_and_the_others_are_free(self):
        waited = ITEM + " It waits for the owner."
        sessions = [
            self.then(WAITS, items=[waited, ITEM_2, ITEM_70]),
            self.then(items=[waited + " The test of D2 is there.", ITEM_70]),
            self.then(items=[waited + " The test of D2 is there."]),
        ]
        self.run_new(items=[ITEM, ITEM_2, ITEM_70], sessions=sessions)
        self.assertEqual(self.kinds(), ["build", "build", "build"])
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_34d_a_decided_entry_frees_the_items_that_name_it(self):
        named = ITEM + " It waits for the entry \"" + " ".join(text(MAIN).split()[:4]) + "\"."
        changed = named + " Decided (D2)."
        self.assertEqual(key(changed), key(named))
        for word, builds in (("decided", ["build"]), ("parked", [])):
            with self.subTest(word):
                sessions = [
                    self.then(WAITS),
                    self.then(f"AUTO DESIGN {word} D2: one file.", items=[changed, ITEM_2], entries=[]),
                ] + [self.then(items=[ITEM_2])] * len(builds)
                self.run_new(items=[named, ITEM_2], entries=[MAIN], sessions=sessions)
                self.assertEqual(self.kinds(), ["build", "`main.py`", *builds])
                self.assertIn("Run stopped: only work that waits for you is left.", self.said)

    def test_35_a_decided_hand_over_empties_the_set_also_after_a_later_wait(self):
        second = "- [phase 2] [design] [owner] Which greeting does the test expect? The build of D2 waits."
        first_item, second_item = ITEM + " It waits.", ITEM_2 + " It waits."
        self.write([ITEM, ITEM_2])
        sessions = [
            self.then(WAITS, items=[first_item, ITEM_2], entries=[HANDED_OVER_OWNER]),
            self.then(WAITS, items=[first_item, second_item], entries=[HANDED_OVER_OWNER, second]),
            self.then("AUTO DESIGN decided D3: the long text.", entries=[second]),  # the hand-over of the first wait
            self.then(items=[]),
            self.then("AUTO DESIGN decided D4: the short greeting.", entries=[]),
        ]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual((code, self.kinds()), (0, ["build", "build", "Which", "build", "Which"]))

    def test_36_phase_999_items_start_no_build_and_count_as_open(self):
        plain_mark = "- [ ] [phase 999] **Phone test** (D7). Starts when the owner says so."
        bold_mark = "- [ ] **[phase 999] Phone check.** (D53)"
        only_named = "- [ ] [phase 1] Some items are marked [phase 999]."
        ended = ("end", "only work that waits for you is left")
        self.assertEqual(self.choose([plain_mark, bold_mark]), ended)
        self.assertEqual(self.choose([plain_mark], [MAIN]), ("design", MAIN[2:]))
        self.assertEqual(self.choose([bold_mark, ITEM]), ("build", ""))
        self.assertEqual(self.choose([only_named]), ("build", ""))

    def test_37_an_entry_that_an_open_item_quotes_goes_first(self):
        quoted = '- [ ] [phase 6] The sweep report. *waits for the entry "[phase 5] [owner] Every sweep parses views"*'
        self.assertEqual(self.choose([quoted], [MAIN, SWEEP], blocked=[key(quoted)]), ("design", SWEEP[2:]))
        with self.subTest("a phase 999 item counts too"):
            item = quoted.replace("[phase 6] The", "[phase 999] The")
            self.assertEqual(self.choose([item], [MAIN, SWEEP]), ("design", SWEEP[2:]))
        with self.subTest("three words are no quote"):
            short = quoted.replace("Every sweep parses views", "Every sweep parses")
            self.assertEqual(self.choose([short], [MAIN, SWEEP], blocked=[key(short)]), ("design", MAIN[2:]))
        with self.subTest("of two quoted entries the earlier phase goes first"):
            both = quoted + " Also 18 of 124 proposed."
            self.assertEqual(self.choose([both], [TAGS, MAIN, SWEEP], blocked=[key(both)]), ("design", SWEEP[2:]))

    def test_38_an_entry_that_a_design_adds_waits_while_anything_else_can_run(self):
        owner_entry = MAIN.replace("`main.py` holds", "`other.py` holds")
        with self.subTest("the step choice"):
            self.assertEqual(self.choose([ITEM], [NEW], held=[text(NEW)]), ("build", ""))
            self.assertEqual(self.choose([], [NEW, SWEEP], held=[text(NEW)]), ("design", SWEEP[2:]))
            self.assertEqual(self.choose([], [MAIN, SWEEP], held=[text(MAIN)]), ("design", SWEEP[2:]))
        with self.subTest("a run: the other entry goes ahead of an earlier phase and of a triage"):
            self.write([], [MAIN, SWEEP])
            sessions = [
                self.then("AUTO DESIGN decided D2: a finding.", entries=[SWEEP, NEW, owner_entry]),
                self.then("AUTO DESIGN decided D3: done.", entries=[NEW, owner_entry]),
                self.then(entries=[owner_entry]),
                self.then("AUTO DESIGN decided D4: done.", entries=[]),
            ]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual((code, self.kinds()), (0, ["`main.py`", "Every", "triage", "`other.py`"]))
            self.assertIn("Run stopped: nothing is left to do.", self.said)
        with self.subTest("a run: a new item goes ahead of the held entry"):
            self.write([], [MAIN])
            sessions = [
                self.then("AUTO DESIGN decided D2: an item, a finding.", items=[ITEM], entries=[NEW]),
                self.then(items=[]),
                self.then(entries=[]),
            ]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual((code, self.kinds()), (0, ["`main.py`", "build", "triage"]))

    def test_39_a_held_entry_gets_its_turn_and_the_run_goes_on(self):
        with self.subTest("the step choice"):
            self.assertEqual(self.choose([], [NEW], held=[text(NEW)]), ("triage", ""))
            self.assertEqual(self.choose([], [MAIN], held=[text(MAIN)]), ("design", MAIN[2:]))
            blocked = [key(ITEM)]
            self.assertEqual(self.choose([ITEM], [MAIN], blocked=blocked, held=[text(MAIN)]), ("design", MAIN[2:]))
            self.assertEqual(self.choose([], [MAIN], [text(MAIN)], held=[text(MAIN)])[0], "end")
            self.assertEqual(
                self.choose([], [DRAFT], held=[text(DRAFT)]), ("end", "only entries that wait for you are left")
            )
        with self.subTest("a chain of held entries runs to its end"):
            self.write([], [MAIN])
            sessions = [
                self.then("AUTO DESIGN decided D2: a finding.", entries=[SWEEP]),
                self.then("AUTO DESIGN decided D3: a finding.", entries=[TAGS]),
                self.then("AUTO DESIGN decided D4: done.", entries=[]),
            ]
            code, _, _ = self.run_loop(sessions=sessions)
            self.assertEqual((code, self.kinds()), (0, ["`main.py`", "Every", "18"]))
            self.assertIn("Run stopped: nothing is left to do.", self.said)

    def test_40_an_entry_that_a_build_adds_is_not_held(self):
        self.write([ITEM, ITEM_2], [MAIN])
        sessions = [self.then(items=[ITEM_2], entries=[MAIN, NEW]), self.then(entries=[MAIN])]
        self.run_loop("2", sessions=sessions)
        self.assertEqual(self.kinds(), ["build", "triage"])

    def test_41_real_text_circle_draw_ends_with_no_session(self):
        (self.root / "TODO.md").write_bytes(CIRCLE_DRAW.encode("utf-8"))
        code, _, _ = self.run_loop()
        self.assertEqual((code, self.claude.calls), (0, []))
        self.assertIn("Run stopped: only work that waits for you is left.", self.said)
        self.assertIn(auto_loop.NO_PLAN_WORK, self.said)

    def test_42_real_text_nono_grid_builds_and_its_quoted_entry_goes_first(self):
        self.assertEqual(len(NONO_ITEMS), 22)
        self.assertEqual(self.choose(NONO_ITEMS, [NONO_ENTRY]), ("build", ""))
        waits = [key(item) for item in NONO_ITEMS]
        earlier = LICENCE.replace("- [owner]", "- [phase 1] [owner]")
        self.assertEqual(self.choose(NONO_ITEMS, [earlier, NONO_ENTRY], blocked=waits), ("design", NONO_ENTRY[2:]))

    # waits-list.md, "Testing", tests 1 to 8.

    def waiting_build(self, reply, **more):
        """One build that waits with this reply, on a new project with no other work: the last two lines of the run."""
        self.report_file.unlink(missing_ok=True)
        self.write([ITEM])
        code, _, _ = self.run_loop(sessions=[self.then(reply, **more)])
        self.assertEqual(code, 0)
        return self.said[-2:]

    def test_43_two_waiting_builds_end_the_run_with_the_list(self):
        self.write([ITEM, ITEM_2])
        first = "Asks: Which README text do you want?\n\nDetails.\nAWAITING USER DECISION"
        second = "**Asks:** Do you approve the greeting?\nAWAITING USER DECISION"
        sessions = [
            self.then(first, items=[ITEM + " It waits.", ITEM_2], commit="One waits", session_id="id-1"),
            self.then(second, items=[ITEM + " It waits.", ITEM_2 + " It waits."], commit="Two wait", session_id="id-2"),
        ]
        code, _, _ = self.run_loop(sessions=sessions)
        self.assertEqual(code, 0)
        self.assertEqual(
            self.said[-6:],
            [
                f"The report is saved in {self.report_file}",
                "Waits for you:",
                "- Session 1: Which README text do you want?",
                "  claude --resume id-1",
                "- Session 2: Do you approve the greeting?",
                "  claude --resume id-2",
            ],
        )

    def test_44_every_form_of_the_asks_line_gives_the_same_line(self):
        forms = ["Asks: X", "**Asks:** X", "**Asks**: X", "- **Asks:** X", "* Asks: X", "_Asks_: X"]
        for form in forms:
            with self.subTest(form):
                self.assertEqual(self.waiting_build(f"{form}\nOther text.\nAWAITING USER DECISION")[0], "- Session 1: X")
        with self.subTest("a bare line is skipped, and the next one counts"):
            said = "**Asks:**\nAsks: first\nAsks: second\nOther text.\nAWAITING USER DECISION"
            self.assertEqual(self.waiting_build(said)[0], "- Session 1: first")
        with self.subTest("a bare line alone: the last line"):
            said = "**Asks:**\nThe last line.\nAWAITING USER DECISION"
            self.assertEqual(self.waiting_build(said)[0], "- Session 1: The last line.")

    def test_45_no_asks_line_gives_the_last_line_above_the_stop_line(self):
        self.assertEqual(self.waiting_build(WAITS)[0], "- Session 1: Which one do you want?")
        with self.subTest("a long line is cut at 200 characters"):
            long = "word " * 60
            said = self.waiting_build(f"{long}\nAWAITING USER DECISION")[0]
            self.assertEqual(said, f"- Session 1: {long[:200].rstrip()}...")
        with self.subTest("a wait with no reply lines"):
            self.assertEqual(self.waiting_build("AWAITING USER DECISION")[0], "- Session 1: no question found")

    def test_46_the_full_reply_stands_in_the_file_only(self):
        self.write([ITEM])
        _, out, _ = self.run_loop(sessions=[self.then(WAITS)])
        report = self.report_file.read_bytes().decode("utf-8")
        for line in ("Full replies:", "Its reply:", "I would pick the table."):
            self.assertNotIn(line, out)
        said = sentences(report)
        full_replies = said.index("Full replies:")
        self.assertEqual(
            said[full_replies + 1 : full_replies + 9],
            ["- Build in session 1 waits for you. Its reply:", *REPLY, "What the run did:"],
        )
        with self.subTest("the file holds every printed line too"):
            printed = out.splitlines()
            self.assertEqual([line for line in report.splitlines() if line in printed], printed)
        with self.subTest("with no wait the file has no such part"):
            self.report_file.unlink()
            self.write([ITEM])
            self.run_loop(sessions=[self.then(items=[])])
            self.assertNotIn("Full replies:", self.report_file.read_bytes().decode("utf-8"))

    def test_47_the_list_shows_the_latest_id_or_says_it_is_unknown(self):
        def cut():
            self.clock.now += 60
            event = limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)
            return stream("Limit reached", code=1, events=[event], started="s-old")

        self.write([ITEM])
        self.run_loop(sessions=[cut, self.then(WAITS, started="s-new")])
        self.assertEqual(self.said[-1], "  claude --resume s-new")
        with self.subTest("the id of the last result goes before that of the init event"):
            lines = self.waiting_build(WAITS, started="s-init", session_id="s-result")
            self.assertEqual(lines[1], "  claude --resume s-result")
        with self.subTest("no id"):
            self.assertEqual(self.waiting_build(WAITS, started=None)[1], "  its session id is unknown")

    def test_48_a_draft_prints_its_first_sentence_and_brainstorming(self):
        self.write([], [DRAFT])
        self.run_loop()
        self.assertEqual(self.said[-3:], ["Waits for you:", f"- Draft: {DRAFT_SHORT}", "  /brainstorming"])
        with self.subTest("a long first sentence is cut at 120 characters"):
            self.report_file.unlink()
            words = "word " * 30
            self.write([], [f"- [phase 3] [owner] [draft] **{words}**"])
            self.run_loop()
            self.assertEqual(self.said[-2], f"- Draft: {words[:120].rstrip()}...")

    def test_49_phase_999_items_give_one_line(self):
        later = "- [ ] [phase 999] **Phone test** (D7). Waits on the owner."
        self.write([later, later.replace("Phone", "Tablet")])
        self.run_loop()
        self.assertEqual(self.said[-2:], ["Waits for you:", "2 items wait until you say so. No session asks about them."])
        self.assertNotIn("Nothing waits for you.", self.said)
        with self.subTest("one item, under the builds"):
            self.report_file.unlink()
            self.write([ITEM, later])
            self.run_loop(sessions=[self.then(WAITS)])
            self.assertEqual(
                self.said[-4:],
                [
                    "Waits for you:",
                    "- Session 1: Which one do you want?",
                    "  claude --resume s1",
                    "1 item waits until you say so. No session asks about them.",
                ],
            )

    def test_50_with_nothing_to_list_the_last_line_says_so(self):
        self.write()
        self.run_loop()
        self.assertEqual(self.said[-2:], [f"The report is saved in {self.report_file}", "Nothing waits for you."])
        self.assertNotIn("Waits for you:", self.said)
        with self.subTest("a failed session is not listed"):
            self.report_file.unlink()
            self.write([ITEM])
            code, _, _ = self.run_loop(sessions=[self.then(WAITS, code=1)])
            self.assertEqual((code, self.said[-1]), (1, "Nothing waits for you."))

    def report(self):
        return sentences(self.report_file.read_bytes().decode("utf-8"))

    def command(self, number):
        """The command of a session, without its fixed options: its prompt and what it resumes."""
        command = self.claude.calls[number][0]
        return command[2], command[command.index("--resume") + 1] if "--resume" in command else None

    def answered(self, answer):
        """The prompt that resumes a build with this answer: the fixed text of waits-list.md, word for word (D148)."""
        design = (Path(FOLDER).parent.parent / "docs" / "epics" / "waits-list.md").read_text("utf-8")
        part = design.split("\n## An answer to a hand-over (D148)\n")[1].split("\n```text\n")[1].split("\n```")[0]
        return " ".join(part.split("\n")).replace("<answer>", answer)

    def test_51_an_answer_to_a_hand_over_is_the_decision(self):
        # waits-list.md, "Testing (D148)", test 1: the build hands over, the answer settles it, and the item closes.
        self.write([ITEM])
        waiting = ITEM + "\n  Waits for the `[design]` entry: which README text is right."
        hands_over = self.then(
            WAITS, items=[waiting], entries=[HANDED_OVER], commit="Hand-over: which README text", session_id="s9"
        )
        closes = self.then(
            "Done: the README names python.\n",
            items=[],
            entries=[],
            moved=[waiting.replace("Waits for the `[design]` entry: which README text is right.", "D2.")],
            decision="D2 — The long README text",
            commit="The README names the right command (D1, D2)",
            session_id="s2",
        )
        code, out, _ = self.run_loop("--ask", sessions=[hands_over, closes], answers=["the table, please"])
        self.assertEqual(code, 0)
        self.assertEqual(self.paused, [50])
        self.assertEqual(self.command(0), (GOAL, None))
        self.assertEqual(self.command(1), (self.answered("the table, please"), "s9"))
        self.assertTrue(self.answered("x").startswith("The owner answers your question: x If you wait for a `[design]`"))
        self.assertEqual(self.claude.calls[1][0][self.claude.calls[1][0].index("--effort") + 1], "medium")
        # The deleted entry gets no design session: a third session would be one the test did not give.
        self.assertEqual(len(self.claude.calls), 2)
        self.assertIn("Run stopped: nothing is left to do.", self.said)
        first = self.said.index("Session 1 finished after 5 minutes: it waits for you." + PLAN)
        asks = self.said.index("Session 1 asks: Which one do you want?")
        self.assertTrue(all(line.startswith("- ") for line in self.said[first + 1 : asks]))
        self.assertEqual(
            self.said[asks + 1 : asks + 3], ["Answer, or Enter to go on (50 minutes):", "Session 1 goes on with your answer."]
        )
        self.assertIn("You answered: the table, please", self.report())
        self.assertNotIn("the table, please", out)
        self.assertEqual(self.said[-1], "Nothing waits for you.")
        self.assertNotIn("Full replies:", self.report())
        ends = [line for line in self.said if " finished after " in line]
        # Its time and units count in one session, and "What the run did" shows that session once.
        self.assertEqual(ends[-1], "Session 1 finished after 10 minutes: 1 item closed." + PLAN)
        self.assertEqual(ends.count(ends[-1]), 2)  # at its end and in the summary
        self.assertEqual(sum("Session 1 finished" in line for line in self.said[self.said.index("What the run did:") :]), 1)
        self.assertIn("Total: 1 session in 10 minutes. " + TOTAL.replace("71,000", "142,000"), self.said)
        self.assertIn("  Done: the README names python.", self.said)

    def test_52_it_waits_again_and_a_second_answer_goes_on(self):
        self.write([ITEM])
        again = "Your answer leaves one thing open.\n\nAsks: Short or long?\n\nAWAITING USER DECISION\n"
        closes = self.then(items=[], moved=[ITEM], commit="The README names the right command (D1)")
        sessions = [self.then(WAITS), self.then(again, session_id="s2"), closes]
        code, _, _ = self.run_loop("--ask", sessions=sessions, answers=["the table", "long"])
        self.assertEqual(code, 0)
        self.assertEqual(self.command(2), (self.answered("long"), "s2"))
        self.assertIn("Session 1 asks: Short or long?", self.said)
        self.assertEqual(self.said[-1], "Nothing waits for you.")

        with self.subTest("it waits at the end: only its latest question and reply stand"):
            self.report_file.unlink()
            self.write([ITEM])
            self.run_loop("--ask", sessions=[self.then(WAITS), self.then(again, session_id="s2")], answers=["x", ""])
            self.assertEqual(self.said[-3:], ["Waits for you:", "- Session 1: Short or long?", "  claude --resume s2"])
            report = self.report()
            self.assertIn("- Build in session 1 waits for you. Its reply:", report)
            self.assertEqual(sum("waits for you. Its reply:" in line for line in report), 1)
            self.assertNotIn("    Which one do you want?", report)

    def test_53_enter_goes_on_with_the_session_on_the_list_and_blocked(self):
        self.write([ITEM])
        code, _, _ = self.run_loop("--ask", sessions=[self.then(WAITS)], answers=[""])
        self.assertEqual((code, self.paused), (0, [50]))
        self.assertEqual(len(self.claude.calls), 1)  # the item stays blocked, and nothing else can run
        self.assertEqual(self.said[-3:], ["Waits for you:", "- Session 1: Which one do you want?", "  claude --resume s1"])
        self.assertNotIn("Session 1 goes on with your answer.", self.said)
        self.assertFalse(any(line.startswith("You answered:") for line in self.report()))
        self.assertIn("    Which one do you want?", self.report())

    def test_54_ctrl_c_in_the_pause_stops_the_run_and_the_session_stays_on_the_list(self):
        self.write([ITEM])
        code, _, _ = self.run_loop("--ask", sessions=[self.then(WAITS)], answers=[KeyboardInterrupt()])
        self.assertEqual(code, 1)
        self.assertIn("Run stopped: you pressed Ctrl+C.", self.said)
        self.assertEqual(self.said[-3:], ["Waits for you:", "- Session 1: Which one do you want?", "  claude --resume s1"])

    def test_55_ask_with_no_console_stops_before_the_first_session(self):
        self.write([ITEM])
        code, _, err = self.run_loop("--ask", console=False)
        self.assertEqual((code, err.strip()), (2, auto_loop.NO_CONSOLE))
        self.assertEqual((self.claude.calls, self.claude.probes), ([], []))

    def test_56_without_ask_there_is_no_pause(self):
        self.write([ITEM])
        code, _, _ = self.run_loop(sessions=[self.then(WAITS)], console=False)
        self.assertEqual((code, self.paused), (0, []))
        self.assertNotIn("Session 1 asks: Which one do you want?", self.said)

    def test_57_a_wait_with_no_session_id_cannot_be_answered(self):
        self.write([ITEM])
        self.run_loop("--ask", sessions=[self.then(WAITS, started=None)])
        self.assertEqual(self.paused, [])
        self.assertEqual(self.said[-1], "  its session id is unknown")

    def test_58_an_answer_that_starts_with_a_dash_is_no_option(self):
        self.write([ITEM])
        closes = self.then(items=[], moved=[ITEM], commit="The README names the right command (D1)")
        self.run_loop("--ask", sessions=[self.then(WAITS), closes], answers=["-the second one"])
        self.assertEqual(self.command(1), (self.answered("-the second one"), "s1"))
        self.assertIn("You answered: -the second one", self.report())

    def test_59_a_closed_item_counts_and_the_cut_of_an_answered_part_goes_as_any_cut(self):
        self.write([ITEM, ITEM_70])
        rejected = dict(events=[limits(five=1.0, five_status="rejected")], is_error=True, result="limit")
        sessions = [
            self.then(WAITS, items=[ITEM_70], moved=[ITEM], commit="The README names the right command (D1)"),
            # The item closed before the answer does not make this cut part done.
            self.then(**rejected),
            self.then(items=[], moved=[ITEM_70], commit="The tag candidates enter the seed vocabulary (D70)"),
        ]
        code, _, _ = self.run_loop("1", "--ask", sessions=sessions, answers=["go on"])
        self.assertEqual(code, 0)
        self.assertEqual([self.command(number)[0] for number in range(3)], [GOAL, self.answered("go on"), GOAL])
        self.assertEqual(self.command(2)[1], "s1")
        ends = [line for line in self.said if " finished after " in line]
        self.assertTrue(ends[-1].startswith("Session 1 finished after 15 minutes, cut 1 time by the 5-hour limit: 2 items closed."))

    def test_60_an_answered_part_that_fails_leaves_the_list(self):
        self.write([ITEM])
        def dirty():
            self.git.status = [" M main.py"]
            return self.then()()

        code, _, _ = self.run_loop("--ask", sessions=[self.then(WAITS), dirty], answers=["go on"])
        self.assertEqual(code, 1)
        self.assertIn("Run stopped: session 1 failed.", self.said)
        self.assertEqual(self.said[-1], "Nothing waits for you.")
        summary = self.said[self.said.index("What the run did:") :]
        self.assertEqual(sum(line.startswith("Session 1 finished") for line in summary), 1)


    # fable-designs.md, "Testing": the plan tier, and the model and the effort of every step.

    def model_efforts(self):
        """The model and the effort of each part of each session."""
        return [
            (command[command.index("--model") + 1], command[command.index("--effort") + 1]) for command, _, _ in self.claude.calls
        ]

    def three_steps(self):
        """A triage, a build and a design session, in that order (as in test 11)."""
        self.write([ITEM], [NEW, MAIN])
        return [self.then(entries=[MAIN]), self.then(items=[]), self.then(entries=[])]

    def test_61_the_tier_comes_from_the_config_file(self):
        folder = Path(tempfile.mkdtemp(dir=self.root.parent))
        cases = {
            "Max 5x": (json.dumps({"oauthAccount": {"organizationRateLimitTier": MAX}}), MAX, True),
            "Max 20x": (json.dumps({"oauthAccount": {"organizationRateLimitTier": "default_claude_MAX_20x"}}), "default_claude_MAX_20x", True),
            "Pro": (json.dumps({"oauthAccount": {"organizationRateLimitTier": PRO}}), PRO, False),
            "broken JSON": ('{"oauthAccount": {', None, False),
            "no account": (json.dumps({"other": 1}), None, False),
            "no key": (json.dumps({"oauthAccount": {"emailAddress": "x"}}), None, False),
            "a number": (json.dumps({"oauthAccount": {"organizationRateLimitTier": 5}}), None, False),
            "no JSON object": ("[1, 2]", None, False),
        }
        for name, (content, tier, big) in cases.items():
            with self.subTest(name):
                path = folder / f"{len(name)}-{name.replace(' ', '-')}.json"
                path.write_text(content, encoding="utf-8")
                self.assertEqual((auto_loop.read_tier(path), auto_loop.is_max(auto_loop.read_tier(path))), (tier, big))
        with self.subTest("a missing file"):
            self.assertIsNone(auto_loop.read_tier(folder / "none.json"))
        lines = {
            MAX: f"Plan tier: {MAX}, so designs use Fable.",
            PRO: f"Plan tier: {PRO}, so all sessions use Opus.",
            NO_FILE: "Plan tier: unknown, so all sessions use Opus.",
            b"{broken": "Plan tier: unknown, so all sessions use Opus.",
            7: "Plan tier: unknown, so all sessions use Opus.",
        }
        for tier, line in lines.items():
            with self.subTest("the run-start lines", tier=tier):
                self.write([ITEM])
                code, _, _ = self.run_loop("1", sessions=[self.then(items=[])], tier=tier)
                self.assertEqual(code, 0)
                self.assertEqual(self.lines[:2], [f"{START} It starts at most 1 session.", line])
                self.assertEqual(self.said[2], PLAN_NOW)

    def test_62_no_plan_numbers_make_the_plan_unknown(self):
        # A login with an API key has no plan numbers, and the file can hold the tier of an earlier login (D156).
        sessions = self.three_steps()
        code, _, _ = self.run_loop("3", sessions=sessions, tier=MAX, probe=probe())
        self.assertEqual(code, 0)
        self.assertEqual(self.lines[1:3], ["Plan tier: unknown, so all sessions use Opus.", EFFORTS])
        self.assertEqual(self.model_efforts(), [("opus", "medium"), ("opus", "medium"), ("opus", "high")])

    def test_63_the_defaults_by_plan_and_the_efforts_the_owner_gives(self):
        line = "Builds use Opus at effort {}. Triage uses Opus at effort {}. Designs use {} at effort {}. Reviews use {} at effort {}."
        cases = [
            ("Max", MAX, (), ("medium", "medium", "Fable", "medium", "Fable", "high"), "high"),
            ("Pro", PRO, (), ("medium", "medium", "Opus", "high", "Opus", "xhigh"), "xhigh"),
            ("Max, given", MAX, ("--b-effort", "low", "--r-effort=max"), ("medium", "low", "Fable", "low", "Fable", "max"), "max"),
            ("Pro, given", PRO, ("--b-effort=low", "--r-effort", "max"), ("medium", "low", "Opus", "low", "Opus", "max"), "max"),
            ("Max, --b-effort high", MAX, ("--b-effort", "high"), ("medium", "high", "Fable", "high", "Fable", "high"), None),
            ("Pro, --b-effort xhigh", PRO, ("--b-effort", "xhigh"), ("medium", "xhigh", "Opus", "xhigh", "Opus", "xhigh"), None),
            ("Max, only --g-effort", MAX, ("--g-effort", "low"), ("low", "medium", "Fable", "medium", "Fable", "high"), "high"),
        ]
        entry = "`main.py` holds the greeting text, the reading of the arguments and the"
        for name, tier, args, shown_line, review in cases:
            with self.subTest(name):
                code, _, _ = self.run_loop(*args, sessions=self.three_steps(), tier=tier)
                self.assertEqual(code, 0)
                build, triage, design_model, design, _, _ = shown_line
                self.assertEqual(self.said[1], line.format(*shown_line))
                model = design_model.lower()
                self.assertEqual(self.model_efforts(), [("opus", triage), ("opus", build), (model, design)])
                # The pause comes when the review effort differs from the design effort: the prompt names it.
                named = f" Review effort: {review}." if review else ""
                self.assertEqual(self.claude.prompts()[2], f"{DESIGN} Review line: 0.70.{named} Entry: {entry}")
                self.assertIn(f"Session 1 started: triage of 1 new queue entry. Opus, effort {triage}, up to 30 minutes.", self.said)
                self.assertIn(f"Session 2 started: build of 1 open item. Opus, effort {build}, no time limit.", self.said)
                self.assertIn(f"Session 3 started: design of one queue entry. {design_model}, effort {design}, up to 90 minutes.", self.said)

    def test_64_every_part_of_a_session_names_its_model(self):
        pause = "The design is written.\n\nAUTO DESIGN review docs/epics/greeting.md\n"
        decided = "AUTO DESIGN decided D2: the greeting moves to its own file."
        hit = "You've hit your session limit - resets 11:47am (Europe/Berlin)"

        def paused():
            def part():
                self.git.status = [" M docs/epics/greeting.md"]
                return self.then(pause)()

            return part

        def reviewed():
            def part():
                self.git.status = []
                return self.then(decided, entries=[], commit="D2", decision="D2 — The greeting moves", minutes=10)()

            return part

        def cut():
            def part():
                self.clock.now += 20 * 60
                return stream(hit, code=1, events=[limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)])

            return part

        for tier, model in ((MAX, "fable"), (PRO, "opus")):
            with self.subTest("a design: its part, a part after a cut and its review", tier=tier):
                self.git.status = []
                self.write([], [MAIN])
                code, _, _ = self.run_loop("1", sessions=[paused(), cut(), reviewed()], tier=tier)
                self.assertEqual(code, 0)
                design, review = ("medium", "high") if tier == MAX else ("high", "xhigh")
                self.assertEqual(self.model_efforts(), [(model, design), (model, review), (model, review)])
                name = model.capitalize()
                self.assertIn(f"Session 1 started: design of one queue entry. {name}, effort {design}, up to 90 minutes.", self.said)
                self.assertIn(f"Session 1 starts its review on {name} at effort {review}.", self.said)
            with self.subTest("a build: its part and a part after a cut", tier=tier):
                self.git.status = []
                self.write([ITEM])
                code, _, _ = self.run_loop("1", sessions=[cut(), self.then(items=[])], tier=tier)
                self.assertEqual(code, 0)
                self.assertEqual(self.model_efforts(), [("opus", "medium"), ("opus", "medium")])
            with self.subTest("a build: its part and a part with an --ask answer", tier=tier):
                self.git.status = []
                self.write([ITEM])
                waiting = ITEM + "\n  Waits for the `[design]` entry: which README text is right."
                hands_over = self.then(
                    WAITS, items=[waiting], entries=[HANDED_OVER], commit="Hand-over: which README text", session_id="s9"
                )
                closes = self.then("Done: the README names python.\n", items=[], entries=[], moved=[waiting])
                code, _, _ = self.run_loop("--ask", sessions=[hands_over, closes], answers=["the table, please"], tier=tier)
                self.assertEqual(code, 0)
                self.assertEqual(self.command(1)[1], "s9")
                self.assertEqual(self.model_efforts(), [("opus", "medium"), ("opus", "medium")])
        with self.subTest("--b-effort high on Max: no pause, and the review runs on Fable at high"):
            self.git.status = []
            self.write([], [MAIN])
            code, _, _ = self.run_loop("1", "--b-effort", "high", sessions=[reviewed()], tier=MAX)
            self.assertEqual(code, 0)
            self.assertEqual(self.model_efforts(), [("fable", "high")])
            self.assertNotIn("Review effort:", self.claude.prompts()[0])
            self.assertTrue(self.said[1].endswith("Designs use Fable at effort high. Reviews use Fable at effort high."), self.said[1])

    def test_65_the_lines_word_for_word(self):
        # fable-designs.md, "Lines": the run-start lines, a session's start line and the review line.
        self.write([], [NEW])
        code, _, _ = self.run_loop("1", sessions=[self.then(entries=[])], tier=MAX)
        self.assertEqual(code, 0)
        self.assertEqual(
            self.lines[:4],
            [
                f"{START} It starts at most 1 session.",
                "Plan tier: default_claude_max_5x, so designs use Fable.",
                "Builds use Opus at effort medium. Triage uses Opus at effort medium. Designs use Fable at effort medium."
                " Reviews use Fable at effort high.",
                PLAN_NOW,
            ],
        )
        self.assertEqual(self.said[3], "Session 1 started: triage of 1 new queue entry. Opus, effort medium, up to 30 minutes.")
        self.assertIn("Plan tier: default_claude_max_5x, so designs use Fable.", self.report_file.read_text("utf-8"))

    # soft-stop.md, "Testing": Ctrl+X stops the run after the current session (D158-D160).

    def pressing(self, session, times=1):
        """A session during which the owner presses Ctrl+X this many times."""

        def pressed():
            self.presses += times
            return session() if callable(session) else session

        return pressed

    def cut_by_limit(self, minutes=20):
        """A part that the 5-hour limit cuts; its reset comes an hour later."""

        def part():
            self.clock.now += minutes * 60
            event = limits(five=1.0, five_status="rejected", resets=self.clock.now + 3600)
            return stream("You've hit your session limit", code=1, events=[event])

        return part

    def pressing_sleep(self):
        """The fake sleep, with one Ctrl+X during its first step."""

        def sleep(seconds):
            if not self.clock.sleeps:
                self.presses += 1
            self.clock.sleep(seconds)

        return sleep

    def test_66_ctrl_x_during_a_session_stops_the_run_after_it(self):
        self.write([ITEM, ITEM_2])
        session = self.pressing(self.then(items=[ITEM_2], commit="Fix the README"))
        code, _, _ = self.run_loop(sessions=[session], presses=0)
        self.assertEqual((code, len(self.claude.calls)), (0, 1))
        key = "Ctrl+X: the run will stop after session 1. Ctrl+C stops it now."
        self.assertEqual(self.said.count(key), 1)
        start = self.said.index("Session 1 started: build of 2 open items. Opus, effort medium, no time limit.")
        end = self.said.index("Session 1 finished after 5 minutes: 1 item closed." + PLAN)
        self.assertLess(start, self.said.index(key))
        self.assertLess(self.said.index(key), end)
        stop = self.said.index("Run stopped: you pressed Ctrl+X.")
        self.assertEqual(self.said[stop + 1], "The next step would be a build of 1 open item.")
        report = self.report()
        for line in (auto_loop.KEY_LINE, key, "Run stopped: you pressed Ctrl+X."):
            self.assertIn(line, report)

    def test_67_two_presses_give_one_key_line(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop(sessions=[self.pressing(self.then(items=[ITEM_2]), times=2)], presses=0)
        self.assertEqual((code, len(self.claude.calls)), (0, 1))
        self.assertEqual(sum(line.startswith("Ctrl+X: ") for line in self.said), 1)
        self.assertEqual(self.presses, 1)  # after the request the run reads no more keys

    def test_68_a_failed_session_keeps_its_reason_and_exit_code(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop(sessions=[self.pressing(stream("No.", is_error=True))], presses=0)
        self.assertEqual(code, 1)
        self.assertIn("Ctrl+X: the run will stop after session 1. Ctrl+C stops it now.", self.said)
        self.assertIn("Run stopped: session 1 failed.", self.said)
        self.assertNotIn("Run stopped: you pressed Ctrl+X.", self.said)

    def test_69_the_session_cap_keeps_its_reason(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop("1", sessions=[self.pressing(self.then(items=[ITEM_2]))], presses=0)
        self.assertEqual(code, 0)
        self.assertIn("Run stopped: it started 1 session, the most you allowed.", self.said)
        self.assertNotIn("Run stopped: you pressed Ctrl+X.", self.said)

    def test_70_ctrl_x_before_session_1_starts_no_session(self):
        self.write([ITEM])
        code, _, _ = self.run_loop(presses=1)
        self.assertEqual((code, self.claude.calls), (0, []))
        self.assertEqual(
            self.said[3:6],
            [auto_loop.KEY_LINE, "Run stopped: you pressed Ctrl+X.", "The next step would be a build of 1 open item."],
        )
        self.assertIn("What the run did: no session ran.", self.said)
        self.assertFalse(any(line.startswith("Ctrl+X: ") for line in self.said), self.said)
        with self.subTest("with nothing left, Ctrl+X still gives the reason"):
            self.write()
            code, _, _ = self.run_loop(presses=1)
            self.assertEqual(code, 0)
            stop = self.said.index("Run stopped: you pressed Ctrl+X.")
            self.assertTrue(self.said[stop + 1].startswith("Nothing is left for a next step: "), self.said)

    def test_71_ctrl_x_in_the_wait_between_sessions_ends_it_at_once(self):
        self.write([ITEM])
        probed = probe(limits(five=1.0, resets=BASE + 3600))
        code, _, _ = self.run_loop(probe=probed, sleep=self.pressing_sleep(), presses=0)
        self.assertEqual((code, self.claude.calls, self.clock.sleeps), (0, [], [auto_loop.POLL_SECONDS]))
        self.assertEqual(
            self.said[4:6], ["The 5-hour limit is 100% used. The run waits for its reset at 11:47.", "Run stopped: you pressed Ctrl+X."]
        )
        self.assertNotIn("The 5-hour limit is reset. The run goes on.", self.said)

    def assert_goes_on_then_stops(self, code):
        """Tests 7 and 8: the key line, the whole wait, the session goes on and ends, and the run stops after it."""
        self.assertEqual((code, len(self.claude.calls)), (0, 2))
        self.assertEqual(self.said.count("Ctrl+X: the run will stop after session 1. Ctrl+C stops it now."), 1)
        self.assertEqual(len(self.clock.sleeps), 3660)
        goes_on = self.said.index("Session 1 goes on after the reset.")
        self.assertLess(self.said.index("Ctrl+X: the run will stop after session 1. Ctrl+C stops it now."), goes_on)
        self.assertTrue(self.said[goes_on + 1].startswith("Session 1 finished after 25 minutes, cut 1 time"), self.said)
        self.assertIn("Run stopped: you pressed Ctrl+X.", self.said)

    def test_72_ctrl_x_in_the_wait_of_a_cut_lets_the_session_go_on(self):
        self.write([ITEM, ITEM_2])
        sessions = [self.cut_by_limit(), self.then(items=[ITEM_2])]
        code, _, _ = self.run_loop(sessions=sessions, sleep=self.pressing_sleep(), presses=0)
        self.assert_goes_on_then_stops(code)

    def test_73_ctrl_x_then_a_cut_waits_for_the_reset_and_goes_on(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop(sessions=[self.pressing(self.cut_by_limit()), self.then(items=[ITEM_2])], presses=0)
        self.assert_goes_on_then_stops(code)

    def test_74_ask_after_ctrl_x_asks_and_the_run_stops_after_the_session(self):
        self.write([ITEM, ITEM_2])
        sessions = [self.pressing(self.then(WAITS)), self.then(items=[ITEM_2])]
        code, _, _ = self.run_loop("--ask", sessions=sessions, answers=["the table"], presses=0)
        self.assertEqual((code, len(self.claude.calls), self.paused), (0, 2, [50]))
        self.assertIn("Session 1 goes on with your answer.", self.said)
        self.assertIn("Run stopped: you pressed Ctrl+X.", self.said)
        with self.subTest("Enter: the run stops"):
            self.write([ITEM, ITEM_2])
            code, _, _ = self.run_loop("--ask", sessions=[self.pressing(self.then(WAITS))], answers=[""], presses=0)
            self.assertEqual((code, len(self.claude.calls), self.paused), (0, 1, [50]))
            self.assertIn("Run stopped: you pressed Ctrl+X.", self.said)

    def test_75_the_key_off_prints_no_line_and_reads_no_key(self):
        self.write([ITEM, ITEM_2])
        code, _, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2]), self.then(items=[])])
        self.assertEqual((code, self.key_checks), (0, 0))
        self.assertNotIn(auto_loop.KEY_LINE, self.said)
        self.assertEqual(self.said[2], PLAN_NOW)
        with self.subTest("the key is off without a console, and off outside Windows"):
            with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: False)):
                self.assertFalse(auto_loop.key_on())
            with mock.patch.object(sys, "stdin", mock.Mock(isatty=lambda: True)):
                with mock.patch.object(auto_loop.os, "name", "posix"):
                    off = auto_loop.key_on()
                self.assertFalse(off)
                if os.name == "nt":
                    self.assertTrue(auto_loop.key_on())

    def test_76_the_key_on_gives_the_last_start_line(self):
        self.write([ITEM])
        code, _, _ = self.run_loop("1", sessions=[self.then(items=[])], presses=0)
        self.assertEqual(code, 0)
        self.assertEqual(self.lines[:5], [f"{START} It starts at most 1 session.", "Plan tier: default_claude_pro, so all sessions use Opus.", EFFORTS, PLAN_NOW, auto_loop.KEY_LINE])
        self.assertGreater(self.key_checks, 0)

    @unittest.skipUnless(os.name == "nt", "only Windows")
    def test_77_stop_key_reads_and_drops_every_waiting_key(self):
        import msvcrt

        for typed, pressed in (
            ((), False),
            (("\x18",), True),
            (("a", "b"), False),
            (("\xe0", "H"), False),
            (("\x00", ";"), False),
            (("a", "\x00", "K", "\x18", "b"), True),
        ):
            with self.subTest(typed=typed):
                waiting = list(typed)
                with mock.patch.multiple(msvcrt, kbhit=lambda: bool(waiting), getwch=lambda: waiting.pop(0)):
                    self.assertEqual(auto_loop.stop_key(), pressed)
                self.assertEqual(waiting, [])

    # waits-list.md, "Testing (D178)", tests 1-8.
    def gone(self, build, design):
        """The line on a build that a design session answered, and the head line of its reply in the file."""
        end = f"no longer waits: session {design} decided what it handed over."
        return f"- Session {build} {end}", f"- Build in session {build} {end} Its reply:"

    def assert_listed(self, build=1):
        """The build stands on the end list, no line takes it off, and its reply keeps the old head line."""
        listed = self.said[self.said.index("Waits for you:") :]
        self.assertTrue(any(line.startswith(f"- Session {build}: ") for line in listed), listed)
        self.assertFalse(any(f"Session {build} no longer waits" in line for line in self.said), self.said)
        self.assertIn(f"- Build in session {build} waits for you. Its reply:", self.report())

    def assert_answered(self, build, design):
        """The build is off the end list, and its line and its reply name the design session."""
        line, head = self.gone(build, design)
        self.assertEqual(self.said.count(line), 2)  # live, and in "What the run did"
        self.assertFalse(any(said.startswith(f"- Session {build}: ") for said in self.said), self.said)
        self.assertIn(head, self.report())
        self.assertNotIn(f"- Build in session {build} waits for you. Its reply:", self.report())

    def run_new(self, *args, items=(ITEM,), entries=(), **given):
        """A run on a new project with these items and entries."""
        self.report_file.unlink(missing_ok=True)
        self.write(items, entries)
        code, _, _ = self.run_loop(*args, **given)
        self.assertEqual(code, 0)

    def test_78_a_decided_hand_over_takes_the_build_off_the_list(self):
        sessions = [
            self.then(WAITS, entries=[HANDED_OVER_OWNER]),
            self.then("AUTO DESIGN decided D2: the long text.", entries=[], decision="D2 — The long README text"),
        ]
        self.run_new("2", sessions=sessions)
        self.assert_answered(1, 2)
        line, head = self.gone(1, 2)
        design = ["Session 2 finished after 5 minutes: decided D2: the long text." + PLAN,
            "- New decision: D2 - The long README text", line]  # fmt: skip
        summary = self.said.index("What the run did:")
        live = self.said.index(design[0])
        self.assertLess(live, summary)
        self.assertEqual(self.said[live : live + 3], design)
        waited = "Session 1 finished after 5 minutes: it waits for you." + PLAN
        self.assertEqual(self.said[summary + 1], waited)
        again = self.said.index(design[0], summary)
        self.assertEqual(self.said[again : again + 3], design)
        self.assertEqual(self.said[-1], "Nothing waits for you.")
        report = self.report()
        place = report.index(head)
        self.assertEqual(report[place - 1 : place + 7], ["Full replies:", head, *REPLY])
        for hidden in ("Full replies:", head, REPLY[0]):
            self.assertNotIn(hidden, self.said)

    def test_79_of_two_waiting_builds_only_the_answered_one_leaves(self):
        first, second = ITEM + " It waits.", ITEM_2 + " It waits."
        sessions = [
            self.then(WAITS, items=[first, ITEM_2], entries=[HANDED_OVER_OWNER]),
            self.then("Asks: Which greeting?\nAWAITING USER DECISION", items=[first, second], session_id="s2"),
            self.then("AUTO DESIGN decided D3: the long text.", entries=[]),
        ]
        self.run_new("3", items=[ITEM, ITEM_2], sessions=sessions)
        self.assert_answered(1, 3)
        self.assert_listed(2)
        self.assertEqual(self.said[-3:], ["Waits for you:", "- Session 2: Which greeting?", "  claude --resume s2"])
        heads = [line for line in self.report() if line.endswith("Its reply:")]
        self.assertEqual(heads, [self.gone(1, 3)[1], "- Build in session 2 waits for you. Its reply:"])

    def test_80_a_parked_entry_or_a_draft_keeps_the_build_on_the_list(self):
        draft = HANDED_OVER_OWNER.replace("[owner]", "[owner] [draft]") + " Draft design: `docs/epics/readme.md`."
        for word, entries in (("parked", []), ("draft", [draft])):
            with self.subTest(word):
                design = self.then(f"AUTO DESIGN {word} D2: the README text.", entries=entries)
                self.run_new("2", sessions=[self.then(WAITS, entries=[HANDED_OVER_OWNER]), design])
                self.assertIn(f"Session 2 finished after 5 minutes: {word} D2: the README text." + PLAN, self.said)
                self.assert_listed()

    def test_81_a_build_that_handed_nothing_over_stays_listed(self):
        design = self.then("AUTO DESIGN decided D2: one file.", entries=[])
        self.run_new("2", entries=[MAIN], sessions=[self.then(WAITS), design])
        self.assert_listed()

    def test_82_a_build_with_two_entries_is_answered_by_the_last_one(self):
        second = "- [phase 2] [design] [owner] Which greeting does the test expect?"
        sessions = [
            self.then(WAITS, entries=[HANDED_OVER_OWNER, second]),
            self.then("AUTO DESIGN decided D2: the long text.", entries=[second]),
        ]
        self.run_new("2", sessions=sessions)
        self.assert_listed()
        # The first decision frees the item (D141), so its build runs between the two designs.
        sessions += [
            self.then(items=[]),
            self.then("AUTO DESIGN decided D3: the short greeting.", entries=[]),
        ]
        self.run_new("4", sessions=sessions)
        self.assert_answered(1, 4)

    def test_83_an_entry_with_no_design_mark_or_no_text_does_not_count(self):
        with self.subTest("no [design] mark"):
            plain = HANDED_OVER_OWNER.replace("[design] ", "")
            design = self.then("AUTO DESIGN decided D2: the long text.", entries=[])
            self.run_new("2", sessions=[self.then(WAITS, entries=[plain]), design])
            self.assert_listed()
        with self.subTest("no text after the marks"):
            empty = "- [phase 1] [design] [owner]"
            sessions = [
                self.then(WAITS, entries=[MAIN, empty]),
                self.then("AUTO DESIGN unchanged."),  # the empty text stands in every item, so its design goes first
                self.then("AUTO DESIGN decided D2: one file.", entries=[empty]),
            ]
            self.run_new("3", entries=[MAIN], sessions=sessions)
            self.assertIn("Session 3 finished after 5 minutes: decided D2: one file." + PLAN, self.said)
            self.assert_listed()

    def test_84_the_kept_text_matches_the_start_of_the_decided_entry(self):
        def run(entry):
            sessions = [
                self.then(WAITS, entries=[HANDED_OVER]),
                self.then("1 entry waits for the owner.", entries=[entry]),  # the triage
                self.then("AUTO DESIGN decided D2: the long text.", entries=[]),
            ]
            self.run_new("3", sessions=sessions)
            self.assertEqual(self.kinds()[:2], ["build", "triage"])

        longer = HANDED_OVER.replace("[design]", "[owner]") + " The short one has 3 lines."
        with self.subTest("more words at its end, and [owner] in place of [design]"):
            run(longer)
            self.assert_answered(1, 3)
        with self.subTest("other words at its start"):
            run(longer.replace("Which README text", "What README text"))
            self.assert_listed()

    def test_85_a_build_that_got_enter_is_answered_like_any_other(self):
        sessions = [
            self.then(WAITS, entries=[HANDED_OVER_OWNER]),
            self.then("AUTO DESIGN decided D2: the long text.", entries=[]),
        ]
        self.run_new("2", "--ask", sessions=sessions, answers=[""])
        self.assertEqual(self.paused, [50])
        self.assert_answered(1, 2)
        self.assertEqual(self.said[-1], "Nothing waits for you.")
    # waits-list.md, "Testing (D181)", tests 1-7.
    def asks(self, number, **more):
        """A build that waits in session `number`; with no `commit` it found nothing to do."""
        return self.then(f"Asks: Question {number}?\nAWAITING USER DECISION", session_id=f"id-{number}", **more)

    def design_adds(self, number):
        """A design in session `number` that adds a new item, so that one more build starts."""

        def session():
            items = [*self.items, f"- [ ] [phase 9] Item of session {number}."]
            return self.then("AUTO DESIGN decided D2: a new item.", items=items, entries=self.entries[1:], commit="D2")()

        return session

    def assert_end_list(self, sessions, expected, items=(ITEM,)):
        """A run of these sessions ends with this list, and the report holds each waiting reply under the old line."""
        self.run_new(str(len(sessions)), items=items, entries=[MAIN, SWEEP], sessions=sessions)
        self.assertEqual(self.said[self.said.index("Waits for you:") + 1 :], expected)
        heads = [line for line in self.report() if line.endswith("Its reply:")]
        builds = range(1, len(sessions) + 1, 2)
        self.assertEqual(heads, [f"- Build in session {number} waits for you. Its reply:" for number in builds])

    def two_lines(self, number):
        return [f"- Session {number}: Question {number}?", f"  claude --resume id-{number}"]

    def test_86_of_three_idle_builds_only_the_latest_is_listed(self):
        sessions = [self.asks(1), self.design_adds(2), self.asks(3), self.design_adds(4), self.asks(5)]
        others = "  Sessions 1 and 3 also found nothing to do. Their replies are in the report."
        self.assert_end_list(sessions, [*self.two_lines(5), others])
        self.assertEqual(
            auto_loop.also_idle([13, 28, 32, 49]),
            "Sessions 13, 28, 32 and 49 also found nothing to do. Their replies are in the report.",
        )

    def test_87_two_idle_builds_give_the_line_for_one_session(self):
        other = "  Session 1 also found nothing to do. Its reply is in the report."
        self.assert_end_list([self.asks(1), self.design_adds(2), self.asks(3)], [*self.two_lines(3), other])

    def test_88_a_build_that_changed_an_item_stays_listed_before_two_idle_builds(self):
        first = self.asks(1, items=[ITEM + " It waits."], commit="The build waits")
        sessions = [first, self.design_adds(2), self.asks(3), self.design_adds(4), self.asks(5)]
        other = "  Session 3 also found nothing to do. Its reply is in the report."
        self.assert_end_list(sessions, [*self.two_lines(1), *self.two_lines(5), other])

    def test_89_the_line_stands_under_the_latest_idle_build_not_at_the_end(self):
        added = [f"- [ ] [phase 9] Item of session {number}." for number in (2, 4)]
        last = self.asks(5, items=[ITEM, added[0], added[1] + " It waits."], commit="The build waits")
        sessions = [self.asks(1), self.design_adds(2), self.asks(3), self.design_adds(4), last]
        other = "  Session 1 also found nothing to do. Its reply is in the report."
        self.assert_end_list(sessions, [*self.two_lines(3), other, *self.two_lines(5)])

    def test_90_a_build_that_closed_an_item_and_an_idle_build_are_both_listed(self):
        first = self.asks(1, items=[ITEM], moved=[ITEM_2], commit="The greeting has a test")
        sessions = [first, self.design_adds(2), self.asks(3)]
        self.assert_end_list(sessions, [*self.two_lines(1), *self.two_lines(3)], items=[ITEM, ITEM_2])

    def test_91_a_build_that_added_an_entry_is_not_idle(self):
        found = self.asks(3, entries=[NEW, SWEEP], commit="A finding")
        self.assert_end_list([self.asks(1, entries=[NEW], commit="A finding")], self.two_lines(1))
        self.assert_end_list([self.asks(1), self.design_adds(2), found], [*self.two_lines(1), *self.two_lines(3)])

    def test_92_one_idle_build_is_listed_with_no_further_line(self):
        self.assert_end_list([self.asks(1)], self.two_lines(1))

    # roles-in-loop.md, "Unit tests".
    def role_run(self, *designs, listed=True, result="AUTO DESIGN decided D2: the greeting moves."):
        """A run of one design per list of `PROGRESS:` texts; its roles line, or None without one."""
        if listed:
            (self.root / "docs" / "business").mkdir(exist_ok=True)
            (self.root / auto_loop.ROLES_LIST).write_bytes(b"# Business roles\n\n/ciso\n")
        entries = [f"- [phase 1] [owner] Finding number {number} of the run." for number in range(len(designs))]
        self.git.status = []
        self.write([], entries)
        sessions = [
            self.then(result, entries=entries[number + 1 :], commit="D2", progress=[f"PROGRESS: {said}" for said in lines])
            for number, lines in enumerate(designs)
        ]
        self.run_loop(str(len(designs)), sessions=sessions)
        return self.roles_said()

    def roles_said(self):
        found = [line for line in self.said if re.match(r"Roles in \d", line)]
        self.assertLessEqual(len(found), 1)
        return found[0] if found else None

    def test_93_a_role_line_prints_and_counts_with_its_result(self):
        for result, said in (("changed", "changed the design"), ("waits", "made it wait"), ("no change", "changed nothing")):
            with self.subTest(result):
                line = f"Role /ciso {result}: the login, the key is safe"
                self.assertEqual(self.role_run([line]), f"Roles in 1 of 1 designs: /ciso 1. Answers: 1 {said}.")
                self.assertIn(line, self.said)
                self.assertIn("Roles in 1 of 1 designs", self.report_text())

    def report_text(self):
        """The newest saved report."""
        return max(self.reports.glob("*.txt"), key=lambda path: path.stat().st_mtime_ns).read_text(encoding="utf-8")

    def test_94_only_the_word_directly_after_the_name_is_the_result(self):
        unclear = "Roles in 1 of 1 designs: /ciso 1. Answers: 1 had no clear result."
        for line in ("Role /ciso looked at it: the login", "Role /ciso: the login, changed", "Role /ciso", "Role /ciso the login waits"):
            with self.subTest(line):
                self.assertEqual(self.role_run([line]), unclear)
        said = self.role_run(["Role /ciso no change: the login: it waits, nothing changed"])
        self.assertEqual(said, "Roles in 1 of 1 designs: /ciso 1. Answers: 1 changed nothing.")

    def test_95_a_role_counts_once_per_session_over_all_its_parts(self):
        first, again = "Role /ciso changed: the login, a", "Role /ciso no change: the login, b"
        expected = "Roles in 1 of 1 designs: /ciso 1. Answers: 1 changed the design."
        self.assertEqual(self.role_run([first, again]), expected)
        self.assertIn(again, self.said)
        self.write([], [SWEEP])
        paused = self.then("AUTO DESIGN review docs/epics/x.md", progress=[f"PROGRESS: {first}"])
        reviewed = self.then("AUTO DESIGN decided D2: x.", entries=[], commit="D2", progress=[f"PROGRESS: {again}"])
        self.run_loop("1", sessions=[paused, reviewed])
        self.assertEqual(self.roles_said(), expected)

    def test_96_a_role_line_of_a_build_or_a_triage_prints_and_does_not_count(self):
        line = "Role /ciso changed: the login, a"
        self.assertEqual(self.role_run(["Roles: none fits."]), "Roles in 0 of 1 designs. No role fit 1 design.")
        for items, entries in (([ITEM], []), ([], [MAIN])):
            with self.subTest(items=items):
                self.write(items, entries)
                self.run_loop("1", sessions=[self.then(items=[], entries=[], commit="x", progress=[f"PROGRESS: {line}"])])
                self.assertIn(line, self.said)
                self.assertIsNone(self.roles_said())

    def test_97_the_three_states_and_a_failed_design(self):
        self.assertEqual(self.role_run(["Roles: none fits."]), "Roles in 0 of 1 designs. No role fit 1 design.")
        self.assertEqual(self.role_run(["Wrote the epic"]), "Roles in 0 of 1 designs. 1 design wrote no roles line.")
        both = self.role_run(["Roles: none fits.", "Role /ops waits: the backup, a"])
        self.assertEqual(both, "Roles in 1 of 1 designs: /ops 1. Answers: 1 made it wait.")
        # Each design starts with no roles of the one before it.
        self.assertEqual(
            self.role_run(["Role /ops waits: the backup, a"], ["Wrote the epic"]),
            "Roles in 1 of 2 designs: /ops 1. Answers: 1 made it wait. 1 design wrote no roles line.",
        )
        self.write([], [SWEEP])
        failed = self.then("Broken.", code=1, progress=["PROGRESS: Role /ciso changed: the login, a"])
        self.run_loop("1", sessions=[failed])
        self.assertIsNone(self.roles_said())

    def test_98_the_end_line_with_every_part_and_with_none(self):
        designs = [
            {"ops": "changed", "ciso": "changed"}, {"ciso": "changed"}, {"lawyer": "waits"}, {"ciso": "no change"},
            {"ciso": "no change"}, *[{}] * 8, None,
        ]  # fmt: skip
        self.assertEqual(
            auto_loop.roles_line(designs),
            "Roles in 5 of 14 designs: /ciso 4, /lawyer 1, /ops 1. Answers: 3 changed the design, 1 made it wait,"
            " 2 changed nothing. No role fit 8 designs. 1 design wrote no roles line.",
        )
        self.assertEqual(
            auto_loop.roles_line([{"ciso": ""}, {"ciso": "changed"}, None, None]),
            "Roles in 2 of 4 designs: /ciso 2. Answers: 1 changed the design, 1 had no clear result."
            " 2 designs wrote no roles line.",
        )
        self.assertEqual(auto_loop.roles_line([{}] * 14), "Roles in 0 of 14 designs. No role fit 14 designs.")

    def test_99_no_end_line_with_no_roles_list_or_no_design_that_counts(self):
        self.assertIsNone(self.role_run(["Role /ciso changed: the login, a"], listed=False))
        self.assertIsNone(self.role_run(["Role /ciso changed: the login, a"], result="Done."))

    def test_100_the_end_line_stands_after_the_total_and_the_jev_line(self):
        self.role_run(["Roles: none fits."])  # it writes the roles list
        self.write([], [SWEEP])
        design = self.then("AUTO DESIGN parked D2: x.", entries=[], commit="D2", jev=[0.01], progress=["PROGRESS: Roles: none fits."])
        self.run_loop("1", sessions=[design])
        place = self.said.index(self.roles_said())
        self.assertTrue(self.said[place - 2].startswith("Total: "))
        self.assertTrue(self.said[place - 1].startswith("Jev on OpenRouter: "))

    # roles-line-place.md, "The script".
    def test_101_a_role_line_in_the_final_reply_counts_and_does_not_hide_the_end_line(self):
        line = "Role /ciso changed: the login, a"
        reply = f"PROGRESS: {line}\nAUTO DESIGN decided D2: the greeting moves."
        self.role_run(["Roles: none fits."])  # it writes the roles list
        self.write([], [SWEEP])
        self.run_loop("1", sessions=[self.then(reply, entries=[], commit="D2", progress=[reply])])
        self.assertEqual(self.said.count(line), 1)
        self.assertEqual(self.roles_said(), "Roles in 1 of 1 designs: /ciso 1. Answers: 1 changed the design.")
        self.assertIn("Session 1 finished after 5 minutes: decided D2: the greeting moves." + PLAN, self.said)

    def test_the_report_alone_holds_the_process_id_as_its_last_start_line(self):
        for presses in (None, 0):
            with self.subTest("the key is off" if presses is None else "the key is on"):
                _, out, _ = self.run_loop(sessions=[self.then(items=[], entries=[])], presses=presses)
                said = sentences(self.report_text())
                first = next(place for place, line in enumerate(said) if line.startswith("Session 1 started: "))
                self.assertEqual(said[first - 1], f"Process id: {os.getpid()}.")
                self.assertNotIn("Process id", out)
                self.write([ITEM], [MAIN])

    # The lock file: docs/epics/loop-lock.md, "Testing", last paragraph.

    def wait_until(self, true):
        deadline = time.monotonic() + 10
        while not true():
            self.assertLess(time.monotonic(), deadline, "the lock thread did not do it")
            time.sleep(0.01)

    def test_lock_a_the_lock_is_there_during_the_run_only(self):
        seen = []

        def session():
            seen.append(self.lock_file.is_file())
            return self.then(items=[], commit="Built")()

        self.run_loop("1", sessions=[session])
        self.assertEqual(seen, [True])
        self.assertFalse(self.lock_file.exists())
        self.assertNotIn(auto_loop.NO_LOCK, " ".join(self.said))

    def test_lock_b_ctrl_c_deletes_the_lock(self):
        seen = []

        def session():
            seen.append(self.lock_file.is_file())
            return stream(code=KeyboardInterrupt())

        code, _, _ = self.run_loop("1", sessions=[session])
        self.assertEqual((code, seen), (1, [True]))
        self.assertFalse(self.lock_file.exists())

    def test_lock_c_the_thread_touches_the_lock_and_makes_it_again(self):
        with mock.patch.object(auto_loop, "LOCK_SECONDS", 0.02), auto_loop.hold_lock(self.lock_file):
            os.utime(self.lock_file, (1, 1))
            self.wait_until(lambda: self.lock_file.stat().st_mtime > 1)
            self.lock_file.unlink()
            self.wait_until(self.lock_file.exists)
        self.assertFalse(self.lock_file.exists())

    def test_lock_d_the_thread_lives_through_an_oserror(self):
        real, failed = Path.touch, []

        def touch(path, *args, **more):
            if len(failed) < 3:
                failed.append(threading.current_thread())
                raise PermissionError("in use")
            real(path, *args, **more)

        with (
            mock.patch.object(auto_loop, "LOCK_SECONDS", 0.02),
            mock.patch.object(Path, "touch", touch),
            auto_loop.hold_lock(self.lock_file),
        ):
            self.wait_until(self.lock_file.exists)
        self.assertEqual(len(failed), 3)
        self.assertIsNot(failed[2], threading.current_thread())
        self.assertFalse(self.lock_file.exists())

    def test_lock_e_every_worker_environment_names_the_worker(self):
        self.write([ITEM], [])
        build = self.then("Which one?\n\nAWAITING USER DECISION", commit="Waits")
        with mock.patch.dict(os.environ):
            os.environ.pop("AUTO_LOOP_WORKER", None)  # a worker of a real run may run this test
            self.run_loop("1", "--ask", sessions=[build, self.then(items=[], commit="Built")], answers=["The first."])
            self.assertEqual((len(self.claude.probes), len(self.claude.calls)), (1, 2))  # the second call resumes the build
            for _, env, _ in self.claude.probes + self.claude.calls:
                self.assertEqual(env["AUTO_LOOP_WORKER"], "1")
            self.assertNotIn("AUTO_LOOP_WORKER", os.environ)

    def test_lock_f_no_folder_git_gives_the_sentence_and_no_lock(self):
        self.lock_file.parent.rmdir()
        self.lock_file.parent.write_bytes(b"gitdir: ../main/.git/worktrees/toy\n")
        self.run_loop("1", sessions=[self.then(items=[], commit="Built")])
        self.assertEqual(self.said.count(auto_loop.NO_LOCK), 1)
        self.assertEqual(self.lock_file.parent.read_bytes()[:7], b"gitdir:")

    def test_lock_g_the_lock_is_found_like_the_hook_finds_it(self):
        (self.root / "sub" / "deep").mkdir(parents=True)
        os.chdir(self.root / "sub" / "deep")
        self.assertTrue(os.path.samefile(auto_loop.lock_path().parent, self.lock_file.parent))
        (self.root / "sub" / ".git").write_bytes(b"gitdir: x\n")
        self.assertIsNone(auto_loop.lock_path())

    # The viewer inside the loop: docs/epics/loop-viewer.md, "Inside the loop: `--watch`".

    WARNED = "Warning: the viewer failed: no luck. The run goes on with plain lines."
    HALF = "The first half works."

    def closing(self):
        """A session that closes the one open item, in a new run."""
        self.git = FakeGit()
        self.write([ITEM])
        self.report_file.unlink(missing_ok=True)
        return self.then(items=[], commit="Built", progress=[f"PROGRESS: {self.HALF}"])

    def test_watch_a_without_the_option_nothing_is_made_or_loaded(self):
        made = mock.Mock()
        self.run_loop(sessions=[self.closing()], viewer=made)
        made.assert_not_called()
        self.assertEqual(self.out.getvalue(), printed(self.report_file))
        sys.modules.pop("watch_loop", None)
        self.run_loop(sessions=[self.closing()])  # with the real make_viewer
        self.assertNotIn("watch_loop", sys.modules)

    def test_watch_b_the_viewer_prints_in_place_of_the_loop(self):
        self.run_loop(sessions=[self.closing()])
        plain = self.report_file.read_bytes()
        for option in ("--watch", "-w"):
            with self.subTest(option):
                viewer = FakeViewer()
                code, out, _ = self.run_loop(option, sessions=[self.closing()], viewer=viewer)
                self.assertEqual((code, out), (0, ""))
                self.assertEqual(self.report_file.read_bytes(), plain)
                self.assertEqual(viewer.shown, self.report())  # one call per sentence, each when it was the newest
                self.assertEqual(viewer.calls[-1], "clear")
                self.assertEqual(viewer.calls.count("clear"), 1)

    def test_watch_c_a_session_and_a_wait_for_a_reset_tick(self):
        viewer = FakeViewer()
        self.run_loop("--watch", sessions=[self.closing()], viewer=viewer)
        self.assertEqual(viewer.calls.count("tick"), 1)  # the stand-in session ticks once

        viewer, ticks = FakeViewer(), []

        def sleep(seconds):
            ticks.append(viewer.calls.count("tick"))
            self.clock.sleep(seconds)

        full = probe(limits(five=1.0, resets=BASE + 600))
        self.run_loop("--watch", sessions=[self.closing()], viewer=viewer, sleep=sleep, probe=full)
        self.assertGreater(len(ticks), 100)
        self.assertEqual(ticks, list(range(1, len(ticks) + 1)))  # one before each sleep

    def test_watch_d_the_status_line_is_gone_before_the_owner_types(self):
        self.write([ITEM])
        viewer = FakeViewer()
        # Ctrl+C in the answer: a clear that came after read_answer would not come at all.
        self.run_loop("--watch", "--ask", sessions=[self.then(WAITS)], answers=[KeyboardInterrupt()], viewer=viewer)
        question = next(place for place, line in enumerate(viewer.shown) if line.startswith("Answer, or Enter"))
        shows = [place for place, call in enumerate(viewer.calls) if call == "show"]
        self.assertEqual(viewer.calls[shows[question] : shows[question] + 3], ["show", "clear", "show"])
        self.assertEqual(viewer.shown[question + 1], "Run stopped: you pressed Ctrl+C.")
        self.assertEqual(viewer.calls[-1], "clear")

    def test_watch_e_a_viewer_that_fails_never_stops_the_run(self):
        for fails in ("show", "tick"):
            with self.subTest(fails):
                viewer = FakeViewer(fails, lambda report: self.HALF in report)
                code, out, _ = self.run_loop("--watch", sessions=[self.closing()], viewer=viewer)
                self.assertEqual(code, 0)
                said, report = sentences(out), self.report()
                self.assertEqual(report.count(self.WARNED), 1)
                place = report.index(self.WARNED)
                self.assertIn(self.HALF, report[place - 1])
                # A sentence that `show` failed on is plain on the console; at a failed `tick` it was shown before.
                self.assertEqual(said, report[place - (fails == "show") :])
                self.assertEqual(said[-1], "Nothing waits for you.")
                self.assertEqual(viewer.calls[-2:], [fails, "clear"])  # no call after the drop

    def test_watch_f_a_failed_clear_does_not_stop_the_run_either(self):
        self.write([ITEM])
        viewer = FakeViewer("clear")
        code, out, _ = self.run_loop("--watch", "--ask", sessions=[self.then(WAITS)], answers=[""], viewer=viewer)
        self.assertEqual((code, self.paused), (0, [50]))
        self.assertEqual(sentences(out)[0], self.WARNED)

    def test_watch_g_a_viewer_that_cannot_load(self):
        broken = mock.Mock(side_effect=ImportError("No module named 'watch_loop'"))
        code, out, _ = self.run_loop("--watch", sessions=[self.closing()], viewer=broken)
        self.assertEqual(code, 0)
        self.assertEqual(out, printed(self.report_file))
        warning = "Warning: the viewer failed: No module named 'watch_loop'. The run goes on with plain lines."
        self.assertEqual((sentences(out)[0], sentences(out).count(warning)), (warning, 1))

    def test_watch_h_no_viewer_without_a_report(self):
        words = "Warning: no viewer, because the report cannot be written: "
        with self.subTest("the file cannot be made"):
            session, made = self.closing(), mock.Mock()
            self.reports.write_bytes(b"a file in the way")
            code, out, _ = self.run_loop("--watch", sessions=[session], viewer=made)
            made.assert_not_called()
            said = sentences(out)
            self.assertEqual((code, said[1]), (0, START))
            self.assertTrue(said[0].startswith(words))
            self.assertEqual(sum(line.startswith(words) for line in said), 1)
            self.reports.unlink()
        with self.subTest("a write fails in the middle of a run"):
            viewer, build = FakeViewer(), self.closing()

            def session():
                self.report_file.unlink()
                self.report_file.mkdir()  # every later write fails
                return build()

            code, out, _ = self.run_loop("--watch", sessions=[session], viewer=viewer)
            said = sentences(out)
            self.assertEqual(code, 0)
            self.assertTrue(said[0].startswith("Session 1 id: "))  # the first sentence that could not be written
            self.assertTrue(said[1].startswith(words))
            self.assertEqual(sum(line.startswith(words) for line in said), 1)
            self.assertTrue(any(line.startswith("Run stopped: ") for line in said))
            self.assertEqual(viewer.calls[-1], "clear")
            self.assertNotIn("tick", viewer.calls)

    def test_watch_i_an_error_out_of_the_loop_clears_the_status_line(self):
        viewer = FakeViewer()
        with (
            mock.patch.object(auto_loop.Run, "sessions", side_effect=RuntimeError("a bug")),
            self.assertRaisesRegex(RuntimeError, "a bug"),
        ):
            self.run_loop("--watch", viewer=viewer)
        self.assertEqual(viewer.calls[-1], "clear")
        self.assertEqual(self.awake, [True, False])

    def real_viewer(self, stdout):
        """A short run with the real viewer in a wide terminal: its exit code and what it printed."""
        import watch_loop

        with mock.patch.object(watch_loop, "PROJECTS", self.root.parent / "projects"):  # no transcript is there
            code, out, _ = self.run_loop(
                "--watch", sessions=[self.closing()], stdout=stdout, environ={"COLUMNS": "400"}
            )
        return code, out

    def test_watch_j_the_real_viewer_shows_each_sentence_once(self):
        code, out = self.real_viewer(Output())
        self.assertEqual(code, 0)
        rows = [judge.collapse(row.removeprefix("| ")) for row in out.splitlines()]
        self.assertEqual(rows.count("== Session 1 · build =="), 1)
        rows.remove("== Session 1 · build ==")
        # The whole screen is the report, sentence by sentence, with the start lines and the process id.
        self.assertEqual([row.split(" ", 1)[1] for row in rows], [judge.collapse(said) for said in self.report()])
        self.assertIn(START, self.report())

    def test_watch_k_the_real_viewer_loses_its_output(self):
        code, out = self.real_viewer(Output(self.HALF))
        self.assertEqual(code, 0)
        self.assertIn("== Session 1 · build ==", out)
        plain = sentences(out[re.search(r"(?m)^\d\d:\d\d \|  ", out).start() :])
        self.assertIn(self.HALF, plain[0])
        self.assertEqual(plain[1], "Warning: the viewer failed: the console is gone. The run goes on with plain lines.")
        self.assertEqual(plain, self.report()[-len(plain) :])


class ReadAnswerTest(unittest.TestCase):
    """read_answer with a real child process."""

    def run_child(self, typed):
        """The line that read_answer gives in a process with this standard input, as ASCII."""
        code = (
            f"import sys; sys.path.insert(0, {FOLDER!r}); import auto_loop;"
            " auto_loop.forget_typed = lambda: None; print(ascii(auto_loop.read_answer(1)))"
        )
        done = subprocess.run(
            [sys.executable, "-c", code], input=typed.encode("utf-8"), capture_output=True, timeout=30, check=True
        )
        return done.stdout.decode("ascii").strip()

    def test_01_it_reads_one_line(self):
        self.assertEqual(self.run_child("  the table, ответ  \nnot this one\n"), ascii("the table, ответ"))

    def test_02_enter_and_the_end_of_the_input_give_nothing(self):
        self.assertEqual(self.run_child("\n"), ascii(""))
        self.assertEqual(self.run_child(""), ascii(""))

    def test_03_the_time_limit_gives_nothing_and_ends_the_child(self):
        clock = FakeClock()
        children = []
        real = subprocess.Popen

        def popen(*args, **kwargs):
            children.append(real(*args, **kwargs))
            return children[-1]

        with (
            mock.patch.object(auto_loop, "READ_LINE", [sys.executable, "-c", "import time; time.sleep(60)"]),
            mock.patch.object(auto_loop, "forget_typed", lambda: None),
            mock.patch.object(auto_loop, "clock", clock),
            mock.patch.object(auto_loop, "sleep", clock.sleep),
            mock.patch.object(auto_loop.subprocess, "Popen", popen),
        ):
            self.assertEqual(auto_loop.read_answer(50), "")
        self.assertEqual(clock.now, BASE + 50 * 60)
        self.assertIsNotNone(children[0].poll())

    def test_04_ctrl_c_ends_the_child_and_goes_through(self):
        children = []
        real = subprocess.Popen

        def popen(*args, **kwargs):
            children.append(real(*args, **kwargs))
            return children[-1]

        def sleep(seconds):
            raise KeyboardInterrupt

        with (
            mock.patch.object(auto_loop, "READ_LINE", [sys.executable, "-c", "import time; time.sleep(60)"]),
            mock.patch.object(auto_loop, "forget_typed", lambda: None),
            mock.patch.object(auto_loop, "sleep", sleep),
            mock.patch.object(auto_loop.subprocess, "Popen", popen),
            self.assertRaises(KeyboardInterrupt),
        ):
            auto_loop.read_answer(50)
        self.assertIsNotNone(children[0].poll())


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

    def test_04_tick_runs_while_the_session_runs(self):
        ticks = []
        command = self.python("import time; time.sleep(1.5); print('done', flush=True)")
        result = auto_loop.start_session(command, dict(os.environ), 1, lambda line: None, lambda: ticks.append(1))
        self.assertEqual(result, (0, ""))
        self.assertGreaterEqual(len(ticks), 1)


class UnitsTest(unittest.TestCase):
    """The run's units count helpers and every `result` event, once (D176)."""

    def setUp(self):
        self.run = auto_loop.Run.__new__(auto_loop.Run)
        self.run.units, self.run.totals, self.run.started_id = 0, {}, None

    def result(self, models=None, session="s1", usage=None):
        event = {"type": "result", "session_id": session, "usage": USAGE if usage is None else usage}
        return {**event, "modelUsage": models} if models is not None else event

    def test_a_model_usage_counts_main_and_helper_of_two_models(self):
        self.assertEqual(auto_loop.units(self.result(MODEL_USAGE)), 56998)
        self.assertEqual(auto_loop.units(self.result({"claude-opus-5-5": MAIN_MODEL})), 39500)
        self.assertEqual(auto_loop.units(self.result({"claude-opus-5-5": {"inputTokens": 7, "outputTokens": "many"}})), 7)

    def test_b_two_results_of_one_session_with_one_total_add_it_once(self):
        self.run.count(self.result(MODEL_USAGE))
        self.run.count(self.result(MODEL_USAGE))
        self.assertEqual(self.run.units, 56998)

    def test_c_a_resumed_part_adds_its_growth(self):
        self.run.count(self.result(MODEL_USAGE))
        self.run.count(self.result(RESUMED_USAGE))
        self.assertEqual(self.run.units, 59820)

    def test_d_a_lower_total_after_a_higher_one_adds_in_full(self):
        self.run.count(self.result(RESUMED_USAGE))
        self.run.count(self.result(MODEL_USAGE))
        self.assertEqual(self.run.units, 59820 + 56998)
        self.run.count(self.result(RESUMED_USAGE))  # the growth over the kept lower total
        self.assertEqual(self.run.units, 59820 + 56998 + 2822)

    def test_e_a_result_without_model_usage_counts_its_usage_once_per_event(self):
        self.run.count(self.result())
        self.run.count(self.result(models={}))  # a modelUsage with no model counts as none
        self.assertEqual(self.run.units, 2 * 71000)
        self.assertEqual(self.run.totals, {})

    def test_sessions_keep_their_own_totals_and_a_missing_id_uses_the_started_one(self):
        self.run.count(self.result(MODEL_USAGE, session="s1"))
        self.run.count(self.result(MODEL_USAGE, session="s2"))
        self.run.started_id = "s1"
        self.run.count(self.result(RESUMED_USAGE, session=None))
        self.assertEqual(self.run.units, 2 * 56998 + 2822)


if __name__ == "__main__":
    unittest.main(verbosity=2)
