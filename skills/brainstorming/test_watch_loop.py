"""Tests of watch_loop.py: a report and a transcript in a temporary folder, no network. Run: python test_watch_loop.py"""

import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import watch_loop  # noqa: E402

BASE = datetime(2026, 12, 28, 23, 40).timestamp()
STAMP = "20261228-2335"
START = [
    "23:35 |  Run started in GTB. It runs until the weekly limit reaches 100%, and it",
    "      |  waits for each reset of the 5-hour limit.",
    "23:35 |  Plan used now: 5-hour 1%, week 55%.",
    "23:35 |  Process id: 1234.",
]
SESSION = ["23:36 |  Session 4 started: build of 14 open items. Opus.", "23:36 |  Session 4 id: aaa-1"]
END = ["23:39 |  Run stopped: no work is left.", "23:39 |  The report is saved in C:\\reports\\GTB.txt"]


def stamp(seconds):
    """A time as a transcript writes it: UTC."""
    return datetime.fromtimestamp(BASE + seconds).astimezone(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%S.000Z"
    )


def local(seconds):
    return datetime.fromtimestamp(BASE + seconds).strftime("%H:%M:%S")


def message(role, *blocks, at=0, **more):
    return {"type": role, "timestamp": stamp(at), "isSidechain": False, "message": {"role": role, "content": list(blocks)}} | more


def text(words, at=0, **more):
    return message("assistant", {"type": "text", "text": words}, at=at, **more)


def call(tool, number="t1", at=0, more=None, **given):
    return message("assistant", {"type": "tool_use", "id": number, "name": tool, "input": given}, at=at, **(more or {}))


def result(content, number="t1", at=0, failed=False):
    return message("user", {"type": "tool_result", "tool_use_id": number, "content": content, "is_error": failed}, at=at)


class ViewerTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.reports, self.projects = self.root / "reports", self.root / "projects"
        self.reports.mkdir()
        (self.projects / "C--GTB").mkdir(parents=True)
        for name, value in (("REPORTS", self.reports), ("PROJECTS", self.projects)):
            patch = mock.patch.object(watch_loop, name, value)
            patch.start()
            self.addCleanup(patch.stop)
        self.now, self.columns, self.shown = BASE, 100, []
        self.there, self.checks, self.bottom = True, [], []
        self.report = self.reports / f"GTB-{STAMP}.txt"

    def viewer(self, project="GTB", terminal=False, path=None):
        return watch_loop.Viewer(
            project,
            out=self.shown.append,
            clock=lambda: self.now,
            width=lambda: self.columns,
            status=(lambda words, code="": self.bottom.append((words, code))) if terminal else None,
            there=lambda process: self.checks.append(process) or self.there,
            path=path,
        )

    def write(self, lines, path=None, end="\n"):
        path = path or self.report
        with open(path, "ab") as file:
            file.write(("\n".join(lines) + end).encode("utf-8"))
        os.utime(path, (self.now, self.now))

    def log(self, *lines, session="aaa-1"):
        self.write(
            [line if isinstance(line, str) else json.dumps(line) for line in lines],
            self.projects / "C--GTB" / f"{session}.jsonl",
        )

    def tick(self, viewer, times=1):
        """Look `times` times; what the last looks printed."""
        before = len(self.shown)
        for _ in range(times):
            self.now += 1
            viewer.tick()
        return self.shown[before:]

    def following(self, terminal=False):
        """A viewer in the middle of session 4, with everything up to here printed."""
        self.write(START + SESSION)
        viewer = self.viewer(terminal=terminal)
        self.tick(viewer, 3)
        self.assertIn("Session 4 id: aaa-1", self.shown[-1])
        return viewer

    def after(self, *lines):
        """What these transcript lines print, without the bar."""
        viewer = self.following()
        self.log(*lines)
        return [line.removeprefix("| ") for line in self.tick(viewer)]

    def test_01_a_half_written_last_line_waits_for_its_end(self):
        tail = watch_loop.Tail(self.report)
        self.assertEqual(tail.read(), [])  # no file yet
        self.write(["one", "tw"], end="")
        self.assertEqual(tail.read(), ["one"])
        self.assertEqual(tail.read(), [])
        self.write(["o é"])
        self.assertEqual(tail.read(), ["two é"])
        self.assertEqual(tail.read(), [])
        with open(self.report, "ab") as file:
            file.write(b"bad \xff byte\n")
        self.assertEqual(tail.read(), ["bad � byte"])

    def test_02_report_sentences_are_printed_once_and_whole(self):
        report = watch_loop.Report(self.report)
        self.write(["10:00 |  One goes", "      |    on.", "10:01 |  Two goes"])
        self.assertEqual(report.read(), [("10:00", "One goes on.")])
        self.write(["      |  on too."])
        self.assertEqual(report.read(), [])
        self.assertEqual(report.read(), [("10:01", "Two goes on too.")])
        self.assertEqual(report.read(), [])

    def test_03_the_facts_of_the_report(self):
        viewer = self.following()
        self.assertEqual((viewer.session, viewer.step, viewer.id, viewer.process), (4, "build", "aaa-1", 1234))
        self.assertEqual((viewer.plan, viewer.plan_time), ("5-hour 1%, week 55%", "23:35"))
        self.write(["23:37 |  Session 4 id: bbb-2", "23:37 |  An unknown sentence: it stays."])
        self.assertEqual(self.tick(viewer, 2)[-1], "| 23:37     An unknown sentence: it stays.")
        self.assertEqual(viewer.id, "bbb-2")
        self.write(["23:38 |  Session 4 finished after 2 minutes: 1 item closed. Plan used: 5-hour 2%, week 56%."])
        self.tick(viewer, 2)
        self.assertEqual((viewer.live, viewer.plan, viewer.plan_time), (False, "5-hour 2%, week 56%", "23:38"))
        self.write(["23:39 |  Session 5 started: design of one queue entry. Fable.", "23:39 |  Entry: [phase 2] The map"])
        self.tick(viewer, 2)
        self.assertEqual((viewer.session, viewer.step, viewer.entry), (5, "design", "[phase 2] The map"))
        self.assertFalse(viewer.end_line)
        self.write(END)
        self.tick(viewer, 2)
        self.assertEqual((viewer.session, viewer.end_line), (None, True))

    def test_04_the_newest_report_of_this_project(self):
        self.assertIsNone(watch_loop.newest_report("GTB"))
        for name in ("GTB-tools-20270101-0000.txt", "GTB-20261228-2335.jev", "GTB-20261228-2335.txt", "GTB-20261227-2359-9.txt"):
            self.write(["x"], self.reports / name)
        self.assertEqual(watch_loop.newest_report("GTB").name, "GTB-20261228-2335.txt")
        for number in (2, 10):
            self.write(["x"], self.reports / f"GTB-20261228-2335-{number}.txt")
        self.assertEqual(watch_loop.newest_report("GTB").name, "GTB-20261228-2335-10.txt")

    def test_05_lines_that_do_not_count_print_nothing(self):
        copy = text("a copy")
        del copy["timestamp"]
        lines = [
            copy,
            text("a helper", isSidechain=True),
            text("another type") | {"type": "api-request-blob"},
            text("a bad time") | {"timestamp": "yesterday"},
            text("a number as time") | {"timestamp": 5},
            "no JSON",
            "[1, 2]",
            "[" * 100_000,
            {"type": "user", "timestamp": stamp(0), "message": {"content": "a text, not a list"}},
            {"type": "user", "timestamp": stamp(0), "message": None},
            message("assistant", "a text", None, {}, {"type": "text"}, {"type": "text", "text": 5}, {"type": "new"}),
            message("assistant", {"type": "tool_use"}, {"type": "tool_use", "id": "t", "name": "Bash", "input": "ls"}),
            message("user", {"type": "tool_result"}, {"type": "tool_result", "tool_use_id": "unknown", "is_error": True}),
        ]
        self.assertEqual(self.after(*lines), [])

    def test_06_a_tool_call_is_one_line(self):
        folder = self.root / "GTB"
        inside, outside = str(folder / "src" / "car.gd"), str(self.root / "other.txt")
        cases = [
            ("Bash", {"command": "python x.py", "description": "Run the\nreplay tests"}, "Bash    Run the replay tests"),
            ("Bash", {"command": "cd a\n  ls"}, "Bash    cd a ls"),
            ("Read", {"file_path": inside}, "Read    src/car.gd"),
            ("Read", {"file_path": outside}, f"Read    {outside}"),
            ("Grep", {"path": "src", "pattern": "def x"}, "Grep    def x"),
            ("Skill", {"args": "1", "skill": "find-skill"}, "Skill   find-skill"),
            ("Agent", {"prompt": "Look at it"}, "Agent   Look at it"),
            ("NotebookEdit", {"count": 3, "cell": "c1"}, "NotebookEdit c1"),
            ("ListAgents", {}, "ListAgents"),
        ]
        self.columns = 300
        shown = self.after(*(call(tool, f"t{n}", at=n, more={"cwd": str(folder)}, **given) for n, (tool, given, _) in enumerate(cases)))
        self.assertEqual(shown, [f"{local(n)}      {said}" for n, (_, _, said) in enumerate(cases)])

    def test_06b_a_long_command_is_cut_to_one_row(self):
        self.columns = 60
        shown = self.after(call("Bash", command="echo " + "x" * 5000))
        self.assertEqual(len(shown), 1)
        self.assertEqual(len("| " + shown[0]), 59)
        self.assertTrue(shown[0].endswith("x…"))

    def test_07_the_marks(self):
        self.columns = 400
        commit = {"command": "git add -- a ; git commit -m x", "description": "Commit"}
        done = "[main 0f3a9bc] 1.8 The bot steals a car\n 2 files changed"
        blocks = [{"type": "text", "text": "Exit code 1"}, {"type": "image"}, {"type": "text", "text": "3 != 4 " + "y" * 300}]
        cases = [
            (call("Bash", description="Run the tests"), result("Exit code 1\nAssertionError", failed=True),
             ["FAILED  Bash  Run the tests: Exit code 1 AssertionError"]),
            (call("Bash", description="Run the tests"), result(blocks, failed=True),
             ["FAILED  Bash  Run the tests: " + ("Exit code 1 3 != 4 " + "y" * 300)[:200]]),
            (call("Bash", description="Run the tests"), result("ok"), []),
            (call("Bash", **commit), result(done), ["COMMIT  1.8 The bot steals a car"]),
            (call("PowerShell", **commit), result([{"type": "text", "text": done}]), ["COMMIT  1.8 The bot steals a car"]),
            (call("Bash", command="git commit --dry-run"), result("On branch main\nChanges to be committed:"), []),
            (call("Bash", command="git log"), result(done), []),
            (call("Bash", **commit), result("fatal: no\n" + done, failed=True), [f"FAILED  Bash  Commit: fatal: no {done.replace(chr(10) + ' ', ' ')}"]),
        ]  # fmt: skip
        viewer = self.following()
        for number, (tool, answer, said) in enumerate(cases):
            with self.subTest(number):
                self.log(tool, answer)
                self.assertEqual([line[len("| 23:40:00      ") :] for line in self.tick(viewer)[1:]], said)

    def test_07b_a_worker_that_waits(self):
        viewer = self.following()
        for words, waits in (
            ("Which one?\n\nAWAITING USER DECISION", True),
            ("Which one?\n**AWAITING USER DECISION**\n\n", True),
            ("AWAITING USER DECISION is a line.\nI go on.", False),
        ):
            with self.subTest(words):
                self.log(text(words))
                self.assertEqual(self.tick(viewer)[-1] == f"| {local(0)}      WAITS FOR YOU", waits)

    def test_08_progress_lines_are_left_out(self):
        self.assertEqual(
            self.after(text("I start.\nPROGRESS: The car is built.\nNow the tests."), text("PROGRESS: Only this.")),
            [f"{local(0)}    I start.", "            Now the tests."],
        )

    def test_09_the_last_text_stands_above_the_end_sentence(self):
        viewer = self.following()
        self.log(call("Bash", description="Wait"))
        self.tick(viewer)
        self.assertEqual(len(viewer.calls), 1)
        self.write(["23:40 |  Session 4 finished after 4 minutes: 1 item closed."])
        self.tick(viewer)  # the end sentence is not complete yet
        self.log(text("The last words."))
        shown = self.tick(viewer)
        self.assertEqual(shown, [f"| {local(0)}    The last words.", "| 23:40     Session 4 finished after 4 minutes: 1 item closed."])
        self.assertEqual(viewer.calls, {})

    def test_09b_a_replaced_id_reads_the_old_transcript_first(self):
        viewer = self.following()
        self.write(["23:41 |  Session 4 id: bbb-2"])
        self.log(text("Old."))
        self.log(text("New."), session="bbb-2")
        self.assertEqual(
            [line.split("  ")[-1].strip() for line in self.tick(viewer, 3)], ["Old.", "Session 4 id: bbb-2", "New."]
        )

    def test_09c_a_cut_session_that_goes_on_is_followed_again(self):
        # The loop prints no new id line when a resumed session keeps its id.
        for ended, goes_on in (
            ("Session 4 was cut by the 5-hour limit. The run waits.", "Session 4 goes on after the reset."),
            ("Session 4 finished after 2 minutes: it waits for you.", "Session 4 goes on with your answer."),
        ):
            with self.subTest(goes_on):
                self.report.unlink(missing_ok=True)
                (self.projects / "C--GTB" / "aaa-1.jsonl").unlink(missing_ok=True)
                viewer = self.following()
                self.log(text("Before."))
                self.write([f"23:41 |  {ended}"])
                self.tick(viewer, 2)
                self.write([f"23:59 |  {goes_on}"])
                self.log(text("After."))
                shown = self.tick(viewer, 3)
                self.assertEqual(shown, [f"| 23:59     {goes_on}", f"| {local(0)}    After."])

    def test_10_a_viewer_without_a_transcript_says_so_once(self):
        viewer = self.following()
        self.now += 50
        self.assertEqual(self.tick(viewer), [])
        self.now += 10
        shown = self.tick(viewer, 5)
        self.assertEqual(len(shown), 1)
        self.assertIn("finds no transcript for the id aaa-1", shown[0])
        self.log(text("Here it is."))
        self.assertIn("Here it is.", self.tick(viewer)[0])

    def test_10b_a_viewer_that_understands_no_line_says_so_once(self):
        viewer = self.following()
        self.log(*[{"type": "new"}] * (watch_loop.BLIND_LINES - 1))
        self.assertEqual(self.tick(viewer), [])
        self.log({"type": "new"})
        self.assertIn("understands no line of the transcript", self.tick(viewer)[0])
        self.log(*[{"type": "new"}] * 30)
        self.assertEqual(self.tick(viewer), [])

    def test_10c_one_line_that_counts_is_enough(self):
        viewer = self.following()
        self.log(text("Hello."), *[{"type": "new"}] * watch_loop.BLIND_LINES)
        self.assertEqual(len(self.tick(viewer)), 1)

    def test_10d_the_start_of_a_real_transcript_gives_no_warning(self):
        viewer = self.following()
        self.log(*[{"type": "new"}] * 37)  # the largest start of 638 measured sessions (D208)
        self.assertEqual(self.tick(viewer), [])
        self.log(text("Hello."))
        self.assertEqual(len(self.tick(viewer)), 1)
        self.log(*[{"type": "new"}] * 100)
        self.assertEqual(self.tick(viewer), [])

    def test_10e_the_lines_are_counted_over_all_reads(self):
        viewer = self.following()
        shown = []
        for count in (30, 30, watch_loop.BLIND_LINES - 60):
            self.assertEqual(shown, [])
            self.log(*[{"type": "new"}] * count)
            shown = self.tick(viewer)
        self.assertEqual("\n".join(shown).count("understands no line of the transcript"), 1)
        self.assertEqual(self.tick(viewer), [])

    def test_11_the_levels(self):
        self.columns = 50
        self.write(START + SESSION)
        self.log(text("I start item 1.8. First I read the tests of the car model.\n\n    code"), call("Read", file_path="TODO.md"))
        viewer = self.viewer()
        self.tick(viewer, 3)
        self.write(["23:39 |  Session 4 finished after 3 minutes: done.", "23:39 |  - Closed item: 1.8", "23:39 |    Done: it drives.", *END])
        self.tick(viewer, 2)
        when = local(0)
        self.assertEqual(
            self.shown,
            [
                "== Session 4 · build ==",
                "| 23:36     Session 4 started: build of 14 open",
                "|           items. Opus.",
                "| 23:36     Session 4 id: aaa-1",
                f"| {when}    I start item 1.8. First I read the",
                "|             tests of the car model.",
                "|",
                "|                 code",
                f"| {when}      Read    TODO.md",
                "| 23:39     Session 4 finished after 3 minutes:",
                "|           done.",
                "| 23:39     - Closed item: 1.8",
                "| 23:39       Done: it drives.",
                "23:39     Run stopped: no work is left.",
                "23:39     The report is saved in",
                "          C:\\reports\\GTB.txt",
            ],
        )

    def test_11b_which_sentences_are_warnings(self):
        for sentence in (
            "Warning: the 5-hour limit is 90% used.",
            "Run stopped: you pressed Ctrl+C.",
            "Waits for you:",
            "Session 4 was cut by the 5-hour limit. The run waits for its reset at 01:00.",
            "Session 4 stopped by Ctrl+C after 2 minutes.",
            "Session 4 asks: Which one?",
            "Session 4 finished after 9 minutes, cut 1 time by the 5-hour limit: it failed with exit code 1.",
            "Session 4 finished after 9 minutes: it ran over its time limit of 60 minutes.",
            "Session 4 finished after 9 minutes: it ended without a result.",
            "Session 4 finished after 9 minutes: it left uncommitted changes in a.py.",
            "Session 4 finished after 9 minutes: it left new untracked files: a.py.",
            "Session 4 finished after 9 minutes: it asked for its review twice.",
            "Session 4 finished after 9 minutes: its session id is unknown.",
            "Session 4 finished after 9 minutes: its reset time is unknown.",
            "Session 4 finished after 9 minutes: a session may be cut 5 times.",
            "Session 4 finished after 9 minutes: the weekly limit is reached. To go on by hand: claude --resume x.",
        ):
            with self.subTest(sentence):
                self.assertTrue(watch_loop.is_warning(sentence))
        for sentence in (
            "No test failed.",
            "Two tasks: it failed, then it passed.",
            "Session 4 finished after 9 minutes: 1 item closed.",
            "Session 4 finished after 9 minutes: decided D7: it failed before.",
            "Session 4 started: build of 2 open items.",
            "Nothing waits for you.",
        ):
            with self.subTest(sentence):
                self.assertFalse(watch_loop.is_warning(sentence))

    def test_11c_terminal_codes_of_a_command_do_not_reach_the_terminal(self):
        shown = self.after(text("\x1b[31mred\x1b[0m\x07 \x1b]0;title\x07words"))
        self.assertEqual(shown, [f"{local(0)}    red words"])

    def test_12_the_colours_of_the_lines(self):
        viewer = self.following(terminal=True)
        self.assertEqual(self.shown[0], "\x1b[96m" + "━━ Session 4 · build ".ljust(99, "━") + "\x1b[0m")
        bar, when = "\x1b[96m│\x1b[0m ", f"\x1b[90m{local(0)}\x1b[0m"
        self.assertEqual(self.shown[-1], f"{bar}\x1b[90m23:36\x1b[0m     \x1b[1mSession 4 id: aaa-1\x1b[0m")
        for tool, code in (
            *((tool, "1;97") for tool in ("Bash", "PowerShell")),
            *((tool, "38;5;208") for tool in ("Edit", "Write", "NotebookEdit")),
            *((tool, "38;5;141") for tool in ("Skill", "Agent")),
        ):
            with self.subTest(tool):
                self.log(call(tool, description="Do it"))
                gap = " " * max(8 - len(tool), 1)
                self.assertEqual(self.tick(viewer), [f"{bar}{when}      \x1b[{code}m{tool}\x1b[0m{gap}Do it"])
        for tool in ("Read", "Grep", "Glob"):
            with self.subTest(tool):
                self.log(call(tool, pattern="x"))
                self.assertEqual(self.tick(viewer), [f"{bar}{when}      \x1b[90m{tool:<7} x\x1b[0m"])
        self.log(call("Other", description="Do it"))
        self.assertEqual(self.tick(viewer), [f"{bar}{when}      Other   Do it"])
        self.log(text("Hello."))
        self.assertEqual(self.tick(viewer), [f"{bar}{when}    \x1b[97mHello.\x1b[0m"])

    def test_12b_the_colours_of_the_marks(self):
        viewer = self.following(terminal=True)
        self.log(
            call("Bash", command="git commit"), result("[main 0f3a9bc] Done"),
            call("Bash", description="Run"), result("no", failed=True),
            text("Which?\nAWAITING USER DECISION"),
        )  # fmt: skip
        shown = "\n".join(self.tick(viewer))
        for part in ("\x1b[92mCOMMIT  Done\x1b[0m", "\x1b[91mFAILED  Bash  Run: no\x1b[0m", "\x1b[1;93mWAITS FOR YOU\x1b[0m"):
            self.assertIn(part, shown)
        self.write(["23:40 |  Warning: the 5-hour limit is 90% used."])
        self.assertIn("\x1b[1;93mWarning: the 5-hour limit is 90% used.\x1b[0m", self.tick(viewer, 2)[0])
        self.log(*[{"type": "new"}] * (watch_loop.BLIND_LINES - 1), session="bbb-2")
        self.write(["23:40 |  Session 4 id: bbb-2"])
        self.assertNotIn("understands no line", "\n".join(self.tick(viewer, 3)))
        self.log({"type": "new"}, session="bbb-2")
        self.assertIn("\x1b[1;93mThe viewer understands no line", "\n".join(self.tick(viewer, 3)))
        self.write(["23:40 |  Session 4 id: ccc-3"])
        self.tick(viewer, 2)
        self.now += 60
        self.assertIn("\x1b[1;93mThe viewer finds no transcript", self.tick(viewer)[0])
        self.write(END)
        self.assertEqual(self.tick(viewer, 9)[-1], "\x1b[1mRUN ENDED  2026-12-28 23:41\x1b[0m")

    def test_12c_the_colours_of_sessions_differ_and_are_no_marks(self):
        codes = []
        for number in range(1, 8):
            viewer = self.viewer()
            viewer.session = number
            codes.append(viewer.colour())
        self.assertEqual(codes[:4], ["96", "95", "94", "96"])
        self.assertTrue(all(one != two for one, two in zip(codes, codes[1:])))
        marks = {"91", "92", "93", "31", "32", "33"}
        for code in (*codes, *watch_loop.TOOLS.values(), watch_loop.GREY):
            self.assertFalse(marks & set(code.split(";")), code)

    def test_13_the_status_line_of_a_build(self):
        folder = self.root / "GTB"
        folder.mkdir()
        self.write(
            ["# TODO", "- [ ] Not this", "## Now", "- [x] **1.7 Old**", "- [ ] [phase 1] **1.8 Steal", "  a car** — D1.", "- [ ] **1.9 Later**"],
            folder / "TODO.md",
        )
        viewer = self.following(terminal=True)
        self.assertEqual(self.bottom[-1], ("Session 4 · build · 4 min · quiet 0:03 · plan: 5-hour 1%, week 55% (23:35)", "96"))
        self.now = BASE + 730
        self.log(text("I start.", cwd=str(folder)), text("On.", at=690))
        os.utime(self.report, (BASE, BASE))
        self.tick(viewer)
        start = "Session 4 · build · likely: 1.8 Steal a car · 12 min · "
        self.assertEqual(self.bottom[-1][0], start + "quiet 0:41 · plan: 5-hour 1%, week 55% (23:35)")
        (folder / "TODO.md").write_text("## Now\n- [ ] **1.9 Later**\n", encoding="utf-8")  # it is read once
        self.log(call("Bash", at=700, description="Run the tests"), call("Read", "t2", at=690, file_path="a"))
        self.now = BASE + 819
        self.tick(viewer)
        self.assertTrue(self.bottom[-1][0].endswith("(23:35) · still running: a, 2 min"))
        self.tick(viewer)
        self.assertTrue(self.bottom[-1][0].endswith("(23:35) · still running: Run the tests, 2 min"))
        self.write(["23:55 |  Session 4 finished after 13 minutes: done."])
        self.tick(viewer, 2)
        self.assertEqual(self.bottom[-1][0], "between sessions · quiet 0:02 · plan: 5-hour 1%, week 55% (23:35)")
        self.write(["23:55 |  Session 5 started: design of one queue entry.", "23:55 |  Entry: [phase 2] " + "x" * 50])
        self.tick(viewer, 2)
        self.assertIn("Session 5 · design · [phase 2] " + "x" * 30 + " · ", self.bottom[-1][0])
        self.assertEqual(self.bottom[-1][1], "95")
        self.write(["23:55 |  Session 6 started: triage of 2 entries."])
        self.tick(viewer, 2)
        self.assertRegex(self.bottom[-1][0], r"^Session 6 · triage · \d+ min · quiet")

    def test_13b_the_title_of_an_item(self):
        for lines, title in (
            ("## Now\n- [ ] **A** b", "A"),
            ("## Now\n- [ ] " + "y" * 50, "y" * 40),
            ("## Now\n- [ ] first\n- [ ] **second**", "first"),
            ("## Now\n\n## Discovered\n- [ ] **no**", ""),
            ("no section", ""),
        ):
            with self.subTest(lines):
                (self.root / "TODO.md").write_text(lines, encoding="utf-8")
                self.assertEqual(watch_loop.likely_item(str(self.root)), title)
        self.assertEqual(watch_loop.likely_item(str(self.root / "none")), "")

    def test_13c_the_time_over_midnight(self):
        viewer = self.following(terminal=True)
        self.now = datetime(2026, 12, 29, 0, 6).timestamp()
        self.tick(viewer)
        self.assertIn(" · 30 min · quiet 26:01 · ", self.bottom[-1][0])

    def test_13d_the_screen_cuts_the_status_line_at_every_drawing(self):
        stream, columns = io.StringIO(), [21]
        screen = watch_loop.Screen(stream, width=lambda: columns[0])
        clear = "\r\x1b[0m\x1b[2K"
        screen.status("x" * 50, "94")
        self.assertEqual(stream.getvalue(), f"{clear}\x1b[?7l\x1b[94m{'x' * 19}…\x1b[0m\x1b[?7h")
        columns[0] = 11
        stream.truncate(0), stream.seek(0)
        screen.line("A line")
        self.assertEqual(stream.getvalue(), f"{clear}A line\n\x1b[?7l\x1b[94m{'x' * 9}…\x1b[0m\x1b[?7h")
        stream.truncate(0), stream.seek(0)
        screen.status("")
        self.assertEqual(stream.getvalue(), clear)

    def test_14_a_dead_loop(self):
        self.there = False
        viewer = self.following(terminal=True)
        self.assertEqual(self.checks, [1234])
        self.assertNotIn("GONE", "\n".join(self.shown))
        self.log(text("The last words."))
        shown = self.tick(viewer, 15)
        self.assertEqual(self.checks, [1234, 1234])
        self.assertIn("The last words.", shown[0])
        self.assertEqual(shown[1:], [f"\x1b[1;91mLOOP PROCESS IS GONE  The run died. Its report: {self.report}\x1b[0m"])
        self.assertEqual(self.bottom[-1][0], "")
        self.assertEqual(self.tick(viewer, 40), [])

    def test_14b_only_two_misses_in_a_row_count(self):
        viewer = self.following()
        self.log(text("Hello."))
        self.tick(viewer)
        for answer in (False, None, False, True, False, None, None):
            self.there = answer
            self.assertEqual(self.tick(viewer, 15), [])
        self.assertGreaterEqual(len(self.checks), 7)

    def test_14c_the_last_read_finds_the_end_line(self):
        self.there = False
        viewer = self.following()
        self.tick(viewer, 12)
        self.write(END)
        shown = self.tick(viewer, 20)
        self.assertNotIn("GONE", "\n".join(shown))
        self.assertTrue(shown[-1].startswith("RUN ENDED"))

    def test_14d_who_is_not_asked(self):
        self.write(START[:3] + SESSION)  # a report of an older loop
        self.tick(self.viewer(), 40)
        self.write(START[3:] + END)  # an ended run
        self.tick(self.viewer(), 40)
        self.assertEqual(self.checks, [])

    def test_14e_the_answer_of_windows(self):
        ours = b'"python.exe","1234","Console","1","11,628 K"\r\n'
        for output, code, there in (
            (ours, 0, True),
            (ours.replace(b"python", b"chrome"), 0, False),
            (ours.replace(b"1234", b"12345"), 0, False),
            (b"INFO: No tasks are running which match the specified criteria.\r\n", 0, False),
            (b"", 0, None),
            (b"ERROR", 1, None),
        ):
            with (
                self.subTest(output),
                mock.patch.object(watch_loop.sys, "platform", "win32"),
                mock.patch.object(watch_loop.subprocess, "run", return_value=mock.Mock(stdout=output, returncode=code)) as run,
            ):
                self.assertIs(watch_loop.process_there(1234), there)
                self.assertEqual(run.call_args.args[0], ["tasklist", "/FI", "PID eq 1234", "/FO", "CSV", "/NH"])
        for error in (OSError(), subprocess.TimeoutExpired("tasklist", 10)):
            with mock.patch.object(watch_loop.sys, "platform", "win32"), mock.patch.object(watch_loop.subprocess, "run", side_effect=error):
                self.assertIsNone(watch_loop.process_there(1234))
        self.assertTrue(watch_loop.process_there(os.getpid()))  # the real check, on this Python

    def test_16_without_a_terminal_a_long_call_is_a_line(self):
        viewer = self.following()
        self.log(call("Bash", description="Run the tests"))
        self.now = BASE + 10
        self.tick(viewer)
        shown = self.tick(viewer, 111)
        self.assertEqual(shown, ["| 23:42     still running: Run the tests, 2 min"])
        self.assertEqual(self.tick(viewer, 298), [])
        self.assertEqual(self.tick(viewer), ["| 23:47     still running: Run the tests, 7 min"])
        self.log(result("ok"))
        self.assertEqual(self.tick(viewer, 400), [])
        self.write(END)
        self.tick(viewer, 9)
        self.assertNotIn("\x1b", "\n".join(self.shown))

    def test_16b_who_gets_colours(self):
        terminal, pipe = mock.Mock(), mock.Mock()
        terminal.isatty.return_value, pipe.isatty.return_value = True, False
        self.assertFalse(watch_loop.turn_on_ansi(pipe))
        kernel = mock.Mock()
        with (
            mock.patch.object(watch_loop.sys, "platform", "win32"),
            mock.patch.object(watch_loop.ctypes, "WinDLL", create=True, return_value=kernel) as load,
        ):
            kernel.GetStdHandle.return_value = 7
            kernel.GetConsoleMode.return_value = kernel.SetConsoleMode.return_value = 1
            self.assertTrue(watch_loop.turn_on_ansi(terminal))
            kernel.SetConsoleMode.return_value = 0
            self.assertFalse(watch_loop.turn_on_ansi(terminal))
            load.side_effect = OSError
            self.assertFalse(watch_loop.turn_on_ansi(terminal))

    def test_16c_a_failed_ansi_call_gives_plain_output(self):
        self.write(START + SESSION)
        for ansi in (False, True):
            stream = io.StringIO()
            stream.reconfigure = lambda **_: None
            with (
                self.subTest(ansi),
                mock.patch.object(watch_loop, "turn_on_ansi", return_value=ansi),
                mock.patch.object(watch_loop.time, "sleep", side_effect=KeyboardInterrupt),
                mock.patch.object(watch_loop, "process_there", return_value=True),
                mock.patch.object(watch_loop.sys, "stdout", stream),
            ):
                self.assertEqual(watch_loop.main(["GTB"]), 0)
            self.assertIn("Session 4", stream.getvalue())
            self.assertEqual("\x1b" in stream.getvalue(), ansi)

    def test_15_a_start_beside_a_live_run(self):
        old = ["23:35 |  Session 3 started: build of 15 open items.", "23:35 |  Session 3 id: old-1", "23:35 |  Session 3 finished after 1 minute: done."]
        self.write(START + old + SESSION + ["23:38 |  The car is built."])
        self.log(text("Too old."), session="old-1")
        self.log(text("I start."))
        viewer = self.viewer()
        self.tick(viewer, 2)
        self.assertEqual(
            self.shown,
            [
                "== Session 4 · build ==",
                "| 23:36     Session 4 started: build of 14 open items. Opus.",
                "| 23:36     Session 4 id: aaa-1",
                f"| {local(0)}    I start.",
                "| 23:38     The car is built.",
            ],
        )
        self.assertEqual((viewer.process, viewer.plan), (1234, "5-hour 1%, week 55%"))

    def test_15b_a_start_before_the_first_session_prints_the_whole_report(self):
        self.write(START)
        self.tick(self.viewer(), 2)
        self.assertEqual(len(self.shown), 4)  # the first sentence takes two rows
        self.assertTrue(self.shown[0].startswith("23:35     Run started in GTB."))

    def test_15c_a_start_after_the_end(self):
        self.write(START + SESSION + ["23:39 |  Session 4 finished after 3 minutes: done.", *END, "23:39 |  Waits for you:", "23:39 |  - Session 4: Which one?"])
        self.log(text("Not shown."))
        self.now += 3600
        viewer = self.viewer()
        self.tick(viewer, 5)
        self.assertEqual(self.shown[0], "== Session 4 · build ==")
        self.assertNotIn("Not shown.", "\n".join(self.shown))
        self.assertEqual(self.shown[-2:], ["23:39     - Session 4: Which one?", "RUN ENDED  2026-12-28 23:40"])

    def test_15d_the_end_waits_for_a_quiet_report(self):
        viewer = self.following()
        self.write(END)
        self.assertNotIn("RUN ENDED", "\n".join(self.tick(viewer, 4)))
        self.assertEqual(self.tick(viewer, 5), ["RUN ENDED  2026-12-28 23:40"])

    def test_15e_no_report_and_then_a_new_run(self):
        viewer = self.viewer()
        self.assertEqual(self.tick(viewer, 3), ["Waiting for a run of GTB."])
        self.write(START + SESSION + END)
        self.assertEqual(self.tick(viewer)[0], "New run")
        self.now += 60
        self.tick(viewer, 2)
        self.assertTrue(self.shown[-1].startswith("RUN ENDED"))
        self.write(START, self.reports / "GTB-20261229-0100.txt")
        shown = self.tick(viewer, 2)
        self.assertEqual(shown[0], "New run")
        self.assertTrue(shown[1].startswith("23:35     Run started in GTB."))
        self.assertFalse(viewer.over)

    def test_15f_ctrl_c_closes_the_viewer(self):
        with (
            mock.patch.object(watch_loop.time, "sleep", side_effect=KeyboardInterrupt),
            mock.patch.object(watch_loop.sys, "stdout", mock.Mock()) as out,
        ):
            self.assertEqual(watch_loop.main(["GTB"]), 0)
        out.reconfigure.assert_called_once_with(encoding="utf-8", errors="replace")

    # Inside the loop: `auto_loop.py --watch`.

    def test_17_a_given_report_is_the_only_one(self):
        self.write(START + SESSION)
        self.write(["23:50 |  Another run."], self.reports / "GTB-20261229-0100.txt")
        viewer = self.viewer(path=self.report)
        self.tick(viewer, 3)
        self.assertEqual(viewer.report.path, self.report)
        self.write(["23:51 |  A third run."], self.reports / "GTB-20261229-0200.txt")
        self.write(["23:37 |  It goes on.", *END])
        self.tick(viewer, 30)
        shown = "\n".join(self.shown)
        self.assertIn("It goes on.", shown)
        for words in ("Another run.", "A third run.", "New run", "RUN ENDED"):
            self.assertNotIn(words, shown)
        self.write(["23:59 |  A sentence after the end line."])  # a worker's text can look like the end line
        self.assertIn("A sentence after the end line.", "\n".join(self.tick(viewer, 2)))

    def test_18_show_prints_the_newest_sentence_at_once_and_once(self):
        viewer = self.viewer(path=self.report, terminal=True)
        for lines in (START[:2], START[2:3], SESSION[:1], SESSION[1:]):
            self.write(lines)
            before = len(self.shown)
            viewer.show()
            self.assertIn(lines[0].split("|  ")[1], "\n".join(self.shown[before:]))
        shown = list(self.shown)
        viewer.show()
        self.tick(viewer, 3)
        self.assertEqual(self.shown, shown)
        self.assertTrue(self.bottom[-1][0].startswith("Session 4 · build"))
        viewer.clear()
        self.assertEqual(self.bottom[-1][0], "")


if __name__ == "__main__":
    unittest.main()
