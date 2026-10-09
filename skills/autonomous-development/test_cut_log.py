"""Tests for cut_log.py, one per case in the design's "Testing" section.
Every test works in its own temporary git repo.

    python test_cut_log.py
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut_log  # noqa: E402
import move_done  # noqa: E402

TOP = "# Decision log\n\nIntro text at the top.\n\n"
SESSION = (
    "## 2026-01-01 — First session\n\n"
    "Epic: [first.md](first.md)\n\n"
    "From an old finding.\n\n"
    "### Understanding summary\n\n- A summary line.\n\n"
)
SESSION_CUT = "## 2026-01-01 — First session\n\nEpic: [first.md](first.md)\n\n"
D1 = (
    "### D1 — First decision\n\n"
    "**Short:** First short, on\ntwo lines. Rejected: other (cost).\n\n"
    "- **Decided:** long text one.\n- **Why:** reason one.\n\n"
)
D1_CUT = "### D1 — First decision\n\n**Short:** First short, on\ntwo lines. Rejected: other (cost).\n\n"
D10 = "### D10 — Tenth decision\n\n**Short:** Tenth short.\n\n- **Decided:** long text ten.\n"
D10_CUT = "### D10 — Tenth decision\n\n**Short:** Tenth short.\n"
LOG = TOP + SESSION + D1 + D10
LOG_CUT = TOP + SESSION_CUT + D1_CUT + D10_CUT
TODO = "# TODO\n\n## Now\n\n- [ ] open item\n\n## Discovered\n"


def decision(key, short=True, body="- **Decided:** long text.\n"):
    paragraph = f"**Short:** Short of {key}.\n\n" if short else ""
    return f"### {key} — Title of {key}\n\n{paragraph}{body}\n"


def cut_decision(key):
    return f"### {key} — Title of {key}\n\n**Short:** Short of {key}.\n\n"


def encode(text, eol="\n"):
    return text.replace("\n", eol).encode("utf-8")


class CutLogTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / cut_log.LOG
        self.todo = self.root / "TODO.md"

    def git(self, *args):
        options = ["-c", "user.name=test", "-c", "user.email=test@example.com",
                   "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
        subprocess.run(["git", "-C", str(self.root), *options, *args], check=True, capture_output=True)

    def repo(self, log=LOG, todo=TODO, eol="\n"):
        """A git repo whose last commit holds the log and TODO.md."""
        self.log.parent.mkdir(parents=True, exist_ok=True)
        self.log.write_bytes(encode(log, eol))
        self.todo.write_bytes(encode(todo, eol))
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "start")

    def run_cut(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cut_log.main(["--dir", str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def shorts(self, text):
        path = self.root / "shorts.txt"
        path.write_bytes(text.encode("utf-8"))
        return str(path)

    def assertLog(self, text, eol="\n"):
        self.assertEqual(self.log.read_bytes().decode("utf-8"), encode(text, eol).decode("utf-8"))

    def test_01_closed_committed_decision_is_cut_to_two_parts(self):
        self.repo()
        self.assertEqual(self.run_cut(), (0, "decision log: cut 2, 1 session text\n", ""))
        self.assertLog(LOG_CUT)
        self.assertEqual(sorted(os.listdir(self.log.parent)), ["decision-log.md"])

    def test_02_decision_named_in_todo_stays_whole(self):
        self.repo(todo=TODO.replace("open item", "open item, builds D1."))
        self.assertEqual(self.run_cut(), (0, "decision log: cut 1; kept 1 named in TODO.md\n", ""))
        # D1 in TODO.md does not protect D10.
        self.assertLog(TOP + SESSION + D1 + D10_CUT)

    def test_03_range_in_todo_protects_every_number(self):
        log = TOP + "## Session\n\n" + "".join(decision(f"D{n}") for n in (27, 28, 29, 30, 31, 32))
        for dash in ("–", "-"):
            with self.subTest(dash=dash):
                self.repo(log, TODO.replace("open item", f"open item — D28{dash}D31 in the log"))
                code, out, _ = self.run_cut()
                self.assertEqual((code, out), (0, "decision log: cut 2; kept 4 named in TODO.md\n"))
                middle = "".join(decision(f"D{n}") for n in (28, 29, 30, 31))
                self.assertLog(TOP + "## Session\n\n" + cut_decision("D27") + middle + cut_decision("D32"))
                self.git("commit", "-q", "-am", "cut")

    def test_04_decision_without_short_stays_whole(self):
        log = TOP + "## Session\n\n" + decision("D1", short=False) + decision("D2")
        self.repo(log)
        self.assertEqual(self.run_cut(), (0, "decision log: cut 1; kept 1 without Short\n", ""))
        self.assertLog(TOP + "## Session\n\n" + decision("D1", short=False) + cut_decision("D2"))

    def test_05_uncommitted_or_changed_decision_stays_whole(self):
        self.repo()
        changed = D1.replace("reason one", "a reason nobody committed")
        new = "\n" + decision("D11")
        self.log.write_bytes(encode(TOP + SESSION + changed + D10 + new))
        self.assertEqual(self.run_cut(), (0, "decision log: cut 1; kept 2 not committed\n", ""))
        self.assertLog(TOP + SESSION + changed + D10_CUT + new)

    def test_06_crlf_file_against_lf_commit_is_cut_and_stays_crlf(self):
        self.repo()
        self.log.write_bytes(encode(LOG, "\r\n"))
        self.assertEqual(self.run_cut()[:2], (0, "decision log: cut 2, 1 session text\n"))
        self.assertLog(LOG_CUT, "\r\n")

    def test_07_second_run_changes_nothing(self):
        self.repo()
        self.assertEqual(self.run_cut()[0], 0)
        for committed in (False, True):
            with self.subTest(committed=committed):
                if committed:
                    self.git("commit", "-q", "-am", "cut")
                mtime = self.log.stat().st_mtime_ns
                self.assertEqual(self.run_cut(), (0, "decision log: cut 0\n", ""))
                self.assertLog(LOG_CUT)
                self.assertEqual(self.log.stat().st_mtime_ns, mtime)

    def test_08_superseded_line_after_a_blank_line_stays(self):
        superseded = "Superseded by D10: the tenth one is cheaper.\n\n"
        self.repo(TOP + SESSION + D1 + superseded + D10)
        self.assertEqual(self.run_cut()[:2], (0, "decision log: cut 2, 1 session text\n"))
        self.assertLog(TOP + SESSION_CUT + D1_CUT + superseded + D10_CUT)

    def test_09_session_text_goes_only_when_all_cut_and_committed(self):
        with self.subTest("a decision under the heading stays whole"):
            self.repo(todo=TODO.replace("open item", "open item (D10)"))
            self.assertEqual(self.run_cut()[0], 0)
            self.assertLog(TOP + SESSION + D1_CUT + D10)
        with self.subTest("the session text is not in the last commit"):
            session = SESSION.replace("A summary line.", "A summary line nobody committed.")
            self.log.write_bytes(encode(TOP + session + D1 + D10))
            self.todo.write_bytes(encode(TODO))
            self.assertEqual(self.run_cut()[:2], (0, "decision log: cut 2\n"))
            self.assertLog(TOP + session + D1_CUT + D10_CUT)
        with self.subTest("all cut and committed: the text goes, the Epic line stays"):
            self.git("commit", "-q", "-am", "cut")
            self.assertEqual(self.run_cut()[:2], (0, "decision log: cut 0, 1 session text\n"))
            self.assertLog(LOG_CUT)

    def test_10_hyphen_heading_is_a_decision_and_top_text_stays(self):
        d12 = "### D12 - Hyphen decision\n\n- **Decided:** no Short here.\n\n"
        log = "Text above the first heading.\n\n" + TOP + "## Session\n\nSession text.\n\n" + d12 + decision("D13")
        self.repo(log)
        self.assertEqual(self.run_cut(), (0, "decision log: cut 1; kept 1 without Short\n", ""))
        self.assertLog(log.replace(decision("D13"), cut_decision("D13")))
        # With its Short paragraph in, D12 is cut like any decision.
        code, out, _ = self.run_cut("--add-shorts", self.shorts("D12\tHyphen short.\n"))
        self.assertEqual((code, out), (0, "decision log: added 1 Short paragraph\n"))
        self.git("commit", "-q", "-am", "shorts")
        self.assertEqual(self.run_cut()[:2], (0, "decision log: cut 1, 1 session text\n"))
        self.assertLog(
            "Text above the first heading.\n\n" + TOP + "## Session\n\n"
            "### D12 - Hyphen decision\n\n**Short:** Hyphen short.\n\n" + cut_decision("D13")
        )

    def test_11_all_three_layouts(self):
        layouts = {
            "### D27 under a dated heading": (LOG, LOG_CUT),
            "### ADR-001 under a topic heading": (
                TOP + "## Product\n\n"
                "### ADR-001 — Desk · accepted\n\n**Short:** A desk.\n\nLong text.\n\n"
                "### ADR-002: Preview · accepted\n\n**Short:** A preview.\n\n**Why:** long.\n\n"
                "## Storage\n\n### ADR-010 — Files\nNo Short here.\n",
                TOP + "## Product\n\n"
                "### ADR-001 — Desk · accepted\n\n**Short:** A desk.\n\n"
                "### ADR-002: Preview · accepted\n\n**Short:** A preview.\n\n"
                "## Storage\n\n### ADR-010 — Files\nNo Short here.\n",
            ),
            "## D57 with ### parts inside": (
                TOP + "## D57 — Big one\n\n**Short:** Big short.\n\n"
                "### Context\n\nLong context.\n\n### D57 options\n\nMore text.\n\n"
                "## D58 — Next one\n\n**Short:** Next short.\n\n```\n## D99 in a code block\n```\n",
                TOP + "## D57 — Big one\n\n**Short:** Big short.\n\n"
                "## D58 — Next one\n\n**Short:** Next short.\n",
            ),
        }
        for name, (log, expected) in layouts.items():
            with self.subTest(name):
                self.repo(log)
                code, out, _ = self.run_cut()
                self.assertEqual(code, 0)
                self.assertTrue(out.startswith("decision log: cut 2"), out)
                self.assertLog(expected)
                self.git("commit", "-q", "-am", "cut")

    def test_12_no_log_no_repo_or_untracked_log_writes_nothing(self):
        with self.subTest("no log"):
            code, out, err = self.run_cut()
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(os.listdir(self.root), [])
        with self.subTest("no git repo"):
            self.log.parent.mkdir(parents=True)
            self.log.write_bytes(encode(LOG))
            outside = {"GIT_CEILING_DIRECTORIES": str(self.root.parent)}
            with mock.patch.dict(os.environ, outside):
                code, out, err = self.run_cut()
            self.assertEqual((code, err), (0, ""))
            self.assertLog(LOG)
        with self.subTest("the log is not tracked"):
            self.todo.write_bytes(encode(TODO))
            self.git("init", "-q")
            self.git("add", "TODO.md")
            self.git("commit", "-q", "-m", "start")
            code, out, err = self.run_cut()
            self.assertEqual((code, err), (0, ""))
            self.assertLog(LOG)

    def test_13_add_shorts(self):
        log = TOP + "## Session\n\n" + "".join(decision(f"D{n}", short=False) for n in (1, 2, 3))
        with self.subTest("lines land under the right headings; a missing one is listed"):
            self.repo(log)
            code, out, _ = self.run_cut("--add-shorts", self.shorts("D3\tShort of D3.\r\nD1\tShort of D1.\n"))
            self.assertEqual((code, out), (0, "decision log: added 2 Short paragraphs; no line for D2\n"))
            self.assertLog(TOP + "## Session\n\n" + decision("D1") + decision("D2", short=False) + decision("D3"))
        broken = {
            "a line without a tab": ("D1 Short of D1.\n", "no tab or no text"),
            "a line without text": ("D1\t \n", "no tab or no text"),
            "an unknown ID": ("D1\tShort.\nD7\tShort.\n", "unknown ID D7"),
            "a double ID": ("D1\tShort.\nD2\tShort.\nD1\tAgain.\n", "D1 comes twice"),
        }
        for name, (text, problem) in broken.items():
            with self.subTest(name):
                self.log.write_bytes(encode(log))
                mtime = self.log.stat().st_mtime_ns
                code, out, err = self.run_cut("--add-shorts", self.shorts(text))
                self.assertEqual((code, out), (1, ""))
                self.assertIn(problem, err)
                self.assertLog(log)
                self.assertEqual(self.log.stat().st_mtime_ns, mtime)

    def test_14_dry_run_writes_nothing(self):
        self.repo()
        mtime = self.log.stat().st_mtime_ns
        code, out, _ = self.run_cut("--dry-run")
        self.assertEqual((code, out), (0, "decision log: cut 2, 1 session text (dry run, nothing written)\n"))
        code, out, _ = self.run_cut("--dry-run", "--add-shorts", self.shorts("D1\tAgain.\n"))
        self.assertEqual((code, out), (1, ""))
        self.assertLog(LOG)
        self.assertEqual(self.log.stat().st_mtime_ns, mtime)

    def test_15_move_done_runs_the_cut_and_prints_its_line(self):
        todo = TODO.replace("- [ ] open item", "- [x] closed item, built D1\n- [ ] open item, builds D10")
        self.repo(todo=todo)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = move_done.main(["--dir", str(self.root)])
        lines = out.getvalue().splitlines()
        self.assertEqual(code, 0)
        self.assertTrue(lines[1].startswith("moved 1 item"), lines)
        self.assertEqual(lines[2:], ["decision log: cut 1; kept 1 named in TODO.md"])
        self.assertLog(TOP + SESSION + D1_CUT + D10)

    def test_16_short_decisions_named_in_todo_keep_their_session_text(self):
        log = TOP + SESSION + D1_CUT + D10_CUT
        self.repo(log, TODO.replace("open item", "open item, builds D1 and D10."))
        self.assertEqual(self.run_cut(), (0, "decision log: cut 0\n", ""))
        self.assertLog(log)
        # The item closes: TODO.md no longer names them.
        self.todo.write_bytes(encode(TODO))
        code, out, _ = self.run_cut("--dry-run")
        self.assertEqual((code, out), (0, "decision log: cut 0, 1 session text (dry run, nothing written)\n"))
        self.assertLog(log)
        self.assertEqual(self.run_cut(), (0, "decision log: cut 0, 1 session text\n", ""))
        self.assertLog(LOG_CUT)


if __name__ == "__main__":
    unittest.main(verbosity=2)
