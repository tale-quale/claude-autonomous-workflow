"""Tests for auto_loop.py, one per line of the design's "Checks", part 3. No network and no session.

    python test_auto_loop.py
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import auto_loop  # noqa: E402
import judge  # noqa: E402

KEY = "sk-or-v1-0123456789abcdef"
CLAUDE = "C:/bin/claude.exe"
STAMP = "20261008-0142"
FOLDER = Path(auto_loop.__file__).absolute().parent.as_posix()
DESIGN = f'/brainstorming auto design: read "{FOLDER}/auto-design.md" in your first turn and follow it.'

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

# 1,000 + 100,000 x 0.1 + 20,000 x 2 + 4,000 x 5 = 71,000 units
USAGE = {
    "input_tokens": 1000,
    "cache_read_input_tokens": 100000,
    "cache_creation_input_tokens": 20000,
    "output_tokens": 4000,
}
COST = "  $0.84  71,000 units"  # the end of the report line of a session with this usage


def todo(items=(), entries=()):
    """A TODO.md with these items under `## Now` and these entries under `## Discovered`."""
    now = "".join(f"{item}\n" for item in items)
    return f"# TODO\n\n## Now\n\n{now}\n## Discovered\n\n" + "".join(f"{entry}\n" for entry in entries)


def text(entry):
    """An entry as the script names it: no list mark and none of its marks."""
    return auto_loop.unmarked(entry[2:])


def reply(result="Done.", cost=0.84, usage=USAGE, code=0, **more):
    """What a session leaves: its exit code and the one JSON object it printed."""
    printed = {"type": "result", "is_error": False, "result": result, "total_cost_usd": cost, "usage": usage, **more}
    return code, json.dumps(printed)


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
        hashes = [name for name, _ in self.commits]
        if args[:3] == ("log", "--reverse", "--format=%h %s"):
            first, last = (hashes.index(name) for name in args[3].split(".."))
            return "\n".join(f"{name} {subject}" for name, subject in self.commits[first + 1 : last + 1])
        if args[:2] == ("diff", "--shortstat") and all(name in hashes for name in args[2].split("..")):
            return " 3 files changed, 41 insertions(+), 2 deletions(-)"
        raise AssertionError(f"a git command that the script should not run: {args}")


class FakeClaude:
    """Stands in for auto_loop.start_session: runs the given sessions in order and keeps what it was sent."""

    def __init__(self, *sessions):
        self.sessions = list(sessions)
        self.calls = []  # the command, the environment and the minutes of each session

    def __call__(self, command, env, minutes):
        self.calls.append((command, env, minutes))
        session = self.sessions.pop(0)  # a session that the test did not expect is an error
        return session() if callable(session) else session

    def prompts(self):
        return [command[2] for command, _, _ in self.calls]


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
        self.git = FakeGit()
        self.write([ITEM], [MAIN])

    def write(self, items=(), entries=()):
        self.items, self.entries = list(items), list(entries)
        (self.root / "TODO.md").write_bytes(todo(items, entries).encode("utf-8"))

    def then(self, result="Done.", items=None, entries=None, commit=(), decision=None, **more):
        """A session that leaves these items and entries in TODO.md, commits and replies."""

        def session():
            self.write(self.items if items is None else items, self.entries if entries is None else entries)
            if decision:
                with open(auto_loop.DECISION_LOG, "ab") as log:
                    log.write(f"\n### {decision}\n\n**Short:** Decided by the model.\n".encode("utf-8"))
            for subject in [commit] if isinstance(commit, str) else commit:
                self.git.commit(subject)
            return reply(result, **more)

        return session

    def run_loop(self, *args, sessions=(), key=KEY, claude=CLAUDE):
        """Run main() in the test project. A session that the test did not give is an error."""
        self.claude = FakeClaude(*sessions)
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(os.environ),
            mock.patch.object(auto_loop, "start_session", self.claude),
            mock.patch.object(auto_loop, "git", self.git),
            mock.patch.object(auto_loop.shutil, "which", lambda name: claude),
            mock.patch.object(auto_loop, "SKILL_FILE", self.skill),
            mock.patch.object(auto_loop, "REPORTS", self.reports),
            mock.patch.object(auto_loop, "stamp", lambda: STAMP),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            os.environ.pop(judge.KEY_VAR, None)
            if key:
                os.environ[judge.KEY_VAR] = key
            code = auto_loop.main(list(args))
        self.assertNotIn(KEY, out.getvalue() + err.getvalue())
        return code, out.getvalue(), err.getvalue()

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
                cost=1.12,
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
                    cost=0.95,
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
                self.then(
                    entries=[LATER, SWEEP_DRAFT],
                    commit="Triage: one entry dropped",
                    cost=0.1,
                    usage={"output_tokens": 1000},
                ),
            ],
        )

    def test_01_step_choice(self):
        def choose(items=(), entries=(), skipped=(), drafts=()):
            return auto_loop.choose_step(todo(items, entries), set(skipped), list(drafts))

        only_drafts = ("end", "only entries that wait for you are left")
        phase_draft = ("end", "a phase design waits for you as a draft")
        self.assertEqual(choose([ITEM], [NEW, MAIN]), ("build", ""))
        self.assertEqual(choose([ITEM.replace("[ ]", "[x]")], [NEW, MAIN]), ("triage", ""))
        self.assertEqual(choose([], [MAIN, NEW]), ("triage", ""))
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
            code, out, _ = self.run_loop()
            self.assertEqual(code, 0)
            self.assertEqual(
                out.splitlines()[:2],
                ["stopped: only entries that wait for you are left", "total: 0 sessions, $0.00, 0 units"],
            )
            self.assertEqual(self.claude.calls, [])
        with self.subTest("a draft file in docs/epics/: the run ends with no session"):
            self.write()
            Path("docs/epics/phase-2.md").write_bytes(f"# Phase 2\n\n{DRAFT_LINE}\n\nIt waits: money.\n".encode())
            Path("docs/epics/notes.md").write_bytes(b"# Notes\n\nThe line `Status: draft by the model` in a sentence.\n")
            code, out, _ = self.run_loop()
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[0], "stopped: a phase design waits for you as a draft")
            self.assertEqual(out.splitlines()[2:4], ["waits for you:", "- phase draft: docs/epics/phase-2.md"])
            self.assertEqual(self.claude.calls, [])
        with self.subTest("an empty queue and no draft file: a phase session"):
            Path("docs/epics/phase-2.md").unlink()
            code, out, _ = self.run_loop(sessions=[self.then("AUTO DESIGN nothing: every phase is done.")])
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[0], "1 phase   " + "nothing".ljust(45) + COST)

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
            self.assertFalse(self.reports.exists())

        for given in ("0", "-1", "1.5", "abc", ""):
            with self.subTest(sessions=given):
                check(f"bad number of sessions: {given}", given)
        with self.subTest("a bad line"):
            check("bad pass line: 1.5", "--pass", "1.5")
            check("bad review line: 0", "2", "--review", "0")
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
        with self.subTest("no skill file"):
            self.skill.unlink()
            check(f"cannot read the /goal line from {self.skill}")

    def test_04_limit_stops_the_run_and_names_the_next_step(self):
        self.write([ITEM, ITEM_2], [MAIN])
        code, out, _ = self.run_loop("2", sessions=[self.then(items=[ITEM_2]), self.then(items=[])])
        self.assertEqual(code, 0)
        self.assertEqual(len(self.claude.calls), 2)
        self.assertEqual(
            out.splitlines()[2:5],
            [
                "stopped: the limit of 2 sessions",
                "next: design [phase 1] `main.py` holds the greeting",
                "total: 2 sessions, $1.68, 142,000 units",
            ],
        )
        with self.subTest("a limit of 1"):
            self.write([ITEM, ITEM_2], [MAIN])
            code, out, _ = self.run_loop("1", sessions=[self.then(items=[ITEM_2])])
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[1:3], ["stopped: the limit of 1 session", "next: build"])
        with self.subTest("without a number the limit is 4"):
            items = [ITEM_2.replace("D2", f"D{number}") for number in range(2, 8)]
            self.write(items)
            code, out, _ = self.run_loop(sessions=[self.then(items=items[number:]) for number in range(1, 5)])
            self.assertEqual(code, 0)
            self.assertEqual(len(self.claude.calls), 4)
            self.assertEqual(out.splitlines()[4:6], ["stopped: the limit of 4 sessions", "next: build"])
        with self.subTest("nothing is left after the last allowed session: the limit still stops the run"):
            self.write([ITEM], [DRAFT])
            code, out, _ = self.run_loop("1", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(
                out.splitlines()[1:3],
                ["stopped: the limit of 1 session", "next: nothing: only entries that wait for you are left"],
            )
        with self.subTest("nothing is left below the limit: that ends the run, and no next step is named"):
            self.write([ITEM], [DRAFT])
            code, out, _ = self.run_loop("2", sessions=[self.then(items=[])])
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[1], "stopped: only entries that wait for you are left")
            self.assertNotIn("\nnext:", out)

    def test_05_failed_session_stops_the_run_with_exit_code_1(self):
        def raises(error):
            def session():
                self.git.status = [" M README.md", "?? notes.txt"]
                raise error

            return session

        long = "The account's session limit is reached. " * 10
        failures = {
            "an exit code": (reply("Credit balance is too low", code=1), "failed: Credit balance is too low", True),
            "is_error": (reply("The session\nlimit is reached.", is_error=True), "failed: The session limit is reached.", True),
            "is_error and no text": (reply("", is_error=True), "failed: is_error", True),
            "an exit code and no text": (reply("", code=3), "failed: exit code 3", True),
            "the first 200 characters": (reply(long, code=1), "failed: " + long[:200], True),
            "output that is not JSON": ((0, "Segmentation fault\n"), "failed: Segmentation fault", False),
            "no output": ((0, ""), "failed: no JSON object", False),
            "a JSON list": ((0, "[1, 2]"), "failed: [1, 2]", False),
            "it could not start": (raises(OSError("no such program")), "failed: could not start: no such program", False),
        }
        for name, (session, line, cost) in failures.items():
            with self.subTest(name):
                self.git = FakeGit()
                code, out, _ = self.run_loop(sessions=[session])
                self.assertEqual(code, 1)
                self.assertEqual(
                    out.splitlines()[:3],
                    [
                        "1 build   " + (line.ljust(45) + COST if cost else line),
                        "stopped: a session failed",
                        "total: 1 session, $0.84, 71,000 units" if cost else "total: 1 session, $0.00, 0 units",
                    ],
                )
                # One session, no retry; and a build is started without a time limit.
                self.assertEqual([minutes for _, _, minutes in self.claude.calls], [None])
        with self.subTest("the time limit"):
            self.git = FakeGit()
            self.write([], [MAIN])
            code, out, _ = self.run_loop(sessions=[raises(TimeoutError())])
            self.assertEqual(code, 1)
            self.assertEqual(
                out.splitlines()[:5],
                [
                    "1 design  failed: time limit, cost unknown",
                    "   M README.md",
                    "  ?? notes.txt",
                    "stopped: a session failed",
                    "total: 1 session, $0.00, 0 units",
                ],
            )
            self.assertEqual([minutes for _, _, minutes in self.claude.calls], [90])
        with self.subTest("the last allowed session is the one that failed"):
            self.git = FakeGit()
            self.write([ITEM], [MAIN])
            code, out, _ = self.run_loop("1", sessions=[reply("No.", is_error=True)])
            self.assertEqual(code, 1)
            self.assertEqual(out.splitlines()[1], "stopped: a session failed")
            self.assertNotIn("\nnext:", out)

    def test_06_uncommitted_changes_or_a_new_untracked_file_stop_the_run(self):
        def leaves(*status):
            def session():
                self.git.status = list(status)
                return self.then(items=[])()

            return session

        runs = {
            "a tracked file with changes": ([], [" M README.md"], "failed: uncommitted changes"),
            "a staged file": ([], ["A  main.py", "?? notes.txt"], "failed: uncommitted changes"),
            "new untracked files": ([], ["?? notes.txt", "?? tmp/x.log"], "failed: new untracked files: notes.txt, tmp/x.log"),
            "one new untracked file beside an old one": (["?? old.txt"], ["?? old.txt", "?? new.txt"], "failed: new untracked files: new.txt"),
        }
        for name, (before, after, line) in runs.items():
            with self.subTest(name):
                self.write([ITEM, ITEM_2])
                self.git.status = before
                code, out, _ = self.run_loop(sessions=[leaves(*after)])
                self.assertEqual(code, 1)
                self.assertEqual(out.splitlines()[:2], ["1 build   " + line.ljust(45) + COST, "stopped: a session failed"])
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("an untracked file from before the run does not stop it"):
            self.write([ITEM, ITEM_2])
            self.git.status = ["?? old.txt"]
            code, out, _ = self.run_loop("1", sessions=[leaves("?? old.txt")])
            self.assertEqual(code, 0)
            self.assertEqual(
                out.splitlines()[:2],
                ["1 build   " + "ok: 2 items closed".ljust(45) + COST, "stopped: the limit of 1 session"],
            )

    def test_07_build_that_waits_stops_the_run_with_exit_code_0(self):
        waits = (
            "I measured both options.\n\n1. Keep the list.\n2. Use a table.\nI would pick the table.\n"
            "  The table costs one migration.\nWhich one do you want?\n\nAWAITING USER DECISION\n\n"
        )
        for name, items in {"it closed nothing": None, "it closed an item": []}.items():
            with self.subTest(name):
                self.write([ITEM], [MAIN])
                code, out, _ = self.run_loop(sessions=[self.then(waits, items=items)])
                self.assertEqual(code, 0)
                self.assertEqual(
                    out.splitlines()[:10],
                    [
                        "1 build   waits for you" + " " * 34 + COST[2:],
                        "stopped: a build waits for your decision",
                        "total: 1 session, $0.84, 71,000 units",
                        "waits for you:",
                        "- build:",
                        "    1. Keep the list.",
                        "    2. Use a table.",
                        "    I would pick the table.",
                        "    The table costs one migration.",
                        "    Which one do you want?",
                    ],
                )
                self.assertEqual(len(self.claude.calls), 1)
        with self.subTest("the line inside the reply is no stop"):
            self.write([ITEM], [MAIN])
            said = "The line AWAITING USER DECISION ends a reply that waits.\nAWAITING USER DECISION\nDone."
            code, out, _ = self.run_loop("1", sessions=[self.then(said, items=[])])
            self.assertEqual(out.splitlines()[0], "1 build   ok: 1 item closed" + " " * 30 + COST[2:])
            self.assertNotIn("waits for you", out)

    def test_08_no_progress(self):
        with self.subTest("a build that closes no item stops the run at once"):
            code, out, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(out.splitlines()[:2], ["1 build   " + "no item closed".ljust(45) + COST, "stopped: no progress"])
        with self.subTest("a triage that handles no entry stops the run at once"):
            self.write([], [NEW, MAIN])
            code, out, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(out.splitlines()[:2], ["1 triage  " + "no progress".ljust(45) + COST, "stopped: no progress"])
            self.assertEqual(self.claude.prompts(), ["/brainstorming triage auto"])
        with self.subTest("a triage that handles entries goes on"):
            self.write([], [NEW, NEW.replace("no tests", "no docs"), MAIN])
            owner = NEW.replace("[phase 2]", "[phase 2] [owner]")
            code, out, _ = self.run_loop("1", sessions=[self.then(entries=[owner, MAIN])])
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[0], "1 triage  " + "ok: 2 entries handled".ljust(45) + COST)
        with self.subTest("one design that leaves its entry unchanged is skipped, and the run goes on"):
            self.write([], [MAIN, SWEEP, TAGS])
            sessions = [self.then(), self.then(entries=[MAIN, TAGS]), self.then()]
            code, out, _ = self.run_loop(sessions=sessions)
            self.assertEqual(code, 0)
            self.assertEqual(
                out.splitlines()[:4],
                [
                    "1 design  " + "entry unchanged: [phase 1] `main.py` holds the greeting".ljust(45) + COST,
                    "2 design  " + "decided: [phase 5] Every sweep parses views".ljust(45) + COST,
                    "3 design  " + "entry unchanged: [phase 8] 18 of 124 proposed".ljust(45) + COST,
                    "stopped: only entries that wait for you are left",
                ],
            )
            starts = [prompt.split(" Entry: ")[1].split()[0] for prompt in self.claude.prompts()]
            self.assertEqual(starts, ["`main.py`", "Every", "18"])
        with self.subTest("the second such design in a row stops the run"):
            self.write([], [MAIN, SWEEP, TAGS])
            code, out, _ = self.run_loop(sessions=[self.then(), self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(out.splitlines()[2], "stopped: no progress")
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
                # The session writes a new item. The run still ends after it, far below its limit.
                session = self.then(f"The design is written.\n\n  {line}\n", items=[ITEM_2], commit="Phase 2")
                code, out, _ = self.run_loop(sessions=[session])
                self.assertEqual(code, 0)
                self.assertEqual(
                    out.splitlines()[:6],
                    [
                        "1 phase   " + word.ljust(45) + COST,
                        f"  {line}",
                        "stopped: a phase session ran",
                        "total: 1 session, $0.84, 71,000 units",
                        "waits for you:",
                        f"- phase: {line}",
                    ],
                )
                self.assertEqual(self.claude.prompts(), [f"{DESIGN} Review line: 0.70. No entry: take the next phase."])
                self.assertEqual([minutes for _, _, minutes in self.claude.calls], [120])
        for name, said in {"no report line": "The design is written.", "an unknown word": "AUTO DESIGN done: all."}.items():
            with self.subTest(name):
                self.write()
                code, out, _ = self.run_loop(sessions=[self.then(said, commit="Phase 2")])
                self.assertEqual(code, 1)
                self.assertEqual(out.splitlines()[0], "1 phase   " + "failed: no report line".ljust(45) + COST)
                self.assertIn("stopped: a session failed", out.splitlines()[1:3])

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
        def command(prompt):
            return [
                CLAUDE, "-p", prompt,
                "--permission-mode", "acceptEdits",
                "--allowedTools", "Bash,PowerShell,Read",
                "--add-dir", FOLDER,
                "--add-dir", f"{Path.home().as_posix()}/.claude/skills-archive/multi-agent-brainstorming",
                "--output-format", "json",
            ]  # fmt: skip

        def sessions():
            self.write([ITEM], [NEW, MAIN])
            return [
                self.then(items=[]),
                self.then(entries=[MAIN]),
                self.then(entries=[]),
                self.then("AUTO DESIGN nothing: every phase is done."),
            ]

        entry = "`main.py` holds the greeting text, the reading of the arguments and the"
        self.run_loop(sessions=sessions())
        self.assertEqual(
            [given for given, _, _ in self.claude.calls],
            [
                command(GOAL),
                command("/brainstorming triage auto"),
                command(f"{DESIGN} Review line: 0.70. Entry: {entry}"),
                command(f"{DESIGN} Review line: 0.70. No entry: take the next phase."),
            ],
        )
        self.assertNotIn("\\", FOLDER)
        self.assertEqual([minutes for _, _, minutes in self.claude.calls], [None, 30, 90, 120])
        # The key is Jev's: a build runs without it, and the other sessions need it.
        self.assertEqual([env.get(judge.KEY_VAR) for _, env, _ in self.claude.calls], [None, KEY, KEY, KEY])
        self.assertTrue(all("PATH" in env for _, env, _ in self.claude.calls))
        with self.subTest("the lines that the owner gave"):
            self.run_loop("--pass", "0,5", "--review", "0.01", sessions=sessions())
            self.assertEqual(
                self.claude.prompts()[1:],
                [
                    "/brainstorming triage auto 0.5",
                    f"{DESIGN} Review line: 0.01. Entry: {entry}",
                    f"{DESIGN} Review line: 0.01. No entry: take the next phase.",
                ],
            )

        process = mock.Mock(returncode=0, pid=4242)
        process.communicate.return_value = ('{"result": "Done."}', "a warning")
        with self.subTest("standard input closed, in the project root"):
            with mock.patch.object(auto_loop.subprocess, "Popen", return_value=process) as popen:
                self.assertEqual(auto_loop.start_session(["claude", "-p", "x"], {"A": "b"}, 30), (0, '{"result": "Done."}'))
            args, given = popen.call_args
            self.assertEqual(args, (["claude", "-p", "x"],))
            self.assertEqual(given["stdin"], subprocess.DEVNULL)
            self.assertEqual(given["env"], {"A": "b"})
            self.assertEqual(Path(given["cwd"]), Path.cwd())
            process.communicate.assert_called_once_with(timeout=1800)
        with self.subTest("no time limit"):
            process.communicate.reset_mock()
            with mock.patch.object(auto_loop.subprocess, "Popen", return_value=process):
                auto_loop.start_session(["claude"], {}, None)
            process.communicate.assert_called_once_with(timeout=None)
        with self.subTest("at the time limit the session is stopped with all its processes"):
            process.communicate.side_effect = subprocess.TimeoutExpired("claude", 1800)
            with (
                mock.patch.object(auto_loop.subprocess, "Popen", return_value=process),
                mock.patch.object(auto_loop.subprocess, "run") as run,
                mock.patch.object(auto_loop.os, "killpg", create=True) as killpg,
                self.assertRaises(TimeoutError),
            ):
                auto_loop.start_session(["claude"], {}, 30)
            if os.name == "nt":
                self.assertEqual(run.call_args[0][0], ["taskkill", "/PID", "4242", "/T", "/F"])
            else:
                self.assertEqual(killpg.call_args[0][0], 4242)

    def test_12_report(self):
        code, out, _ = self.five_sessions()
        self.assertEqual(code, 0)
        self.assertTrue(out.isascii())
        decided = "AUTO DESIGN decided D70: the 18 candidates enter the seed vocabulary by a migration that only adds rows."
        self.assertEqual(
            out.splitlines()[:13],
            [
                "1 build   ok: 1 item closed                              $0.84  71,000 units",
                "2 design  draft: [phase 5] Every sweep parses views      $1.12  334,000 units",
                "  AUTO DESIGN draft docs/epics/sweep-counts.md: wait lost 0.81",
                "3 design  " + "decided: [phase 8] 18 of 124 proposed".ljust(45) + "  $0.95  283,000 units",
                f"  {decided}",
                "4 build   ok: 1 item closed                              $0.84  71,000 units",
                "5 triage  " + "ok: 1 entry handled".ljust(45) + "  $0.10  5,000 units",
                "stopped: the limit of 5 sessions",
                "next: design [phase 9] The log has no",
                "total: 5 sessions, $3.85, 764,000 units",
                "waits for you:",
                "- draft: [phase 5] Every sweep parses views - docs/epics/sweep-counts.md",
                "what the run did:",
            ],
        )
        Path("docs/epics/sweep-counts.md").unlink()  # the draft file of the run above would end every later run
        with self.subTest("parked, and a line that is not ASCII"):
            self.write([], [LATER])
            line = "AUTO DESIGN parked D71: the log stays as it is — old lines are lost at each start."
            session = self.then(f"Nothing changes.\n{line}", entries=[], commit="Parked: the log (D71)")
            code, out, _ = self.run_loop("1", sessions=[session])
            self.assertEqual(code, 0)
            self.assertEqual(
                out.splitlines()[:5],
                [
                    "1 design  " + "parked: [phase 9] The log has no".ljust(45) + COST,
                    "  " + line.replace("—", "\\u2014"),
                    "stopped: the limit of 1 session",
                    "next: phase",
                    "total: 1 session, $0.84, 71,000 units",
                ],
            )
            self.assertTrue(out.isascii())
            # With nothing that waits, the part is left out.
            self.assertEqual(out.splitlines()[5], "what the run did:")
        with self.subTest("a missing number counts as 0"):
            self.write([ITEM])
            session = self.then(items=[], usage={"input_tokens": 7, "output_tokens": "many"}, cost=None)
            code, out, _ = self.run_loop("1", sessions=[session])
            self.assertEqual(out.splitlines()[0], "1 build   ok: 1 item closed" + " " * 30 + "$0.00  7 units")
            self.write([ITEM])
            code, out, _ = self.run_loop("1", sessions=[self.then(items=[], usage=None)])
            self.assertEqual(out.splitlines()[0], "1 build   ok: 1 item closed" + " " * 30 + "$0.84  0 units")
        with self.subTest("Ctrl+C stops the run and prints the totals"):
            self.write([ITEM, ITEM_2])

            def interrupted():
                raise KeyboardInterrupt

            code, out, _ = self.run_loop(sessions=[self.then(items=[ITEM_2]), interrupted])
            self.assertEqual(code, 1)
            self.assertEqual(
                out.splitlines()[:4],
                [
                    "1 build   ok: 1 item closed" + " " * 30 + COST[2:],
                    "2 build   stopped by Ctrl+C, cost unknown",
                    "stopped: Ctrl+C",
                    "total: 2 sessions, $0.84, 71,000 units",
                ],
            )

    def test_13_summary(self):
        code, out, _ = self.five_sessions()
        lines = out.splitlines()
        self.assertEqual(
            lines[lines.index("what the run did:") :],
            [
                "what the run did:",
                "1 build   ok: 1 item closed                              $0.84  71,000 units",
                "    commit 0000001 The README names the right command (D1)",
                "    closed [phase 1] The README names the right command \\u2014 D1.",
                "2 design  draft: [phase 5] Every sweep parses views      $1.12  334,000 units",
                "    commit 0000002 Draft design: the sweep keeps its counts",
                "3 design  " + "decided: [phase 8] 18 of 124 proposed".ljust(45) + "  $0.95  283,000 units",
                "    commit 0000003 The tag candidates enter the seed vocabulary (D70)",
                "    new item [phase 8] The 18 candidates enter the seed vocabulary \\u2014 D70.",
                "    decision D70 \\u2014 The 18 candidates enter the seed vocabulary",
                "4 build   ok: 1 item closed                              $0.84  71,000 units",
                "    commit 0000004 The seed vocabulary holds the 18 candidates (D70)",
                "    commit 0000005 TODO: the item is closed",
                "    closed [phase 8] The 18 candidates enter the seed vocabulary \\u2014 D70.",
                "    new entry [phase 2] The folder has no tests, so nothing checks what `main.py`",
                "5 triage  " + "ok: 1 entry handled".ljust(45) + "  $0.10  5,000 units",
                "    commit 0000006 Triage: one entry dropped",
                "git log 56fc961..0000006",
                " 3 files changed, 41 insertions(+), 2 deletions(-)",
                f"saved: {self.report_file}",
            ],
        )
        with self.subTest("the file holds every printed line, and `saved:` is the last one"):
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), out)
        Path("docs/epics/sweep-counts.md").unlink()  # the draft file of the run above would wait in every later run
        self.report_file.unlink()  # the report of the run above would give the next run a name with `-2`
        with self.subTest("no commit in the run"):
            self.git = FakeGit()
            self.write([ITEM])
            code, out, _ = self.run_loop(sessions=[self.then()])
            self.assertEqual(code, 1)
            self.assertEqual(
                out.splitlines()[3:],
                [
                    "what the run did:",
                    "1 build   " + "no item closed".ljust(45) + COST,
                    "no commit in this run",
                    f"saved: {self.report_file}",
                ],
            )
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), out)
        with self.subTest("a file that cannot be written does not change the exit code"):
            self.reports = self.skill / "reports"  # a folder inside a file
            for expected, session in {0: self.then(items=[]), 1: self.then()}.items():
                self.write([ITEM])
                code, out, _ = self.run_loop("1", sessions=[session])
                self.assertEqual(code, expected)
                self.assertTrue(out.splitlines()[-1].startswith(f"not saved: {self.reports / f'toy-{STAMP}.txt'}: "), out)
                self.assertNotIn("\nsaved:", out)
        with self.subTest("a failed start check writes no file"):
            self.reports = self.root.parent / "other-reports"
            self.assertEqual(self.run_loop("0"), (2, "", "bad number of sessions: 0\n"))
            self.assertFalse(self.reports.exists())

    def test_14_report_name_exists(self):
        second, third = (self.reports / f"toy-{STAMP}-{number}.txt" for number in (2, 3))
        _, first_out, _ = self.run_loop("1", sessions=[self.then(items=[])])
        self.assertEqual(first_out.splitlines()[-1], f"saved: {self.report_file}")
        self.git = FakeGit()
        self.write([ITEM])
        _, out, _ = self.run_loop("1", sessions=[self.then()])
        self.assertEqual(out.splitlines()[-1], f"saved: {second}")
        self.assertNotEqual(out, first_out)
        self.assertEqual(sorted(self.reports.iterdir()), [second, self.report_file])
        with self.subTest("each file holds the lines of its own run"):
            self.assertEqual(self.report_file.read_bytes().decode("utf-8"), first_out)
            self.assertEqual(second.read_bytes().decode("utf-8"), out)
        with self.subTest("the third run of the same minute"):
            self.write([ITEM])
            _, out, _ = self.run_loop("1", sessions=[self.then()])
            self.assertEqual(out.splitlines()[-1], f"saved: {third}")
            self.assertEqual(second.read_bytes().decode("utf-8").splitlines()[-1], f"saved: {second}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
