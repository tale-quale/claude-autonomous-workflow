"""Tests for cut_plan.py, one per case in the design's "Testing" section.
Case 9 stands in test_move_done.py. Every test works in its own temporary folder.

    python test_cut_plan.py
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut_plan  # noqa: E402

TOP = "# Plan\n\nIntro with a [link](docs/intro.md).\n\n---\n\n"
DONE1 = (
    "## Phase 1 — First · done 2026-01-01\n\n"
    "A goal sentence.\n\n"
    "- An outcome —\n  [one](docs/one.md),\n  manual: [two\n  words](docs/two.md) · done 2026-01-01\n"
    "- Another — [three](docs/three_(x).md)\n\n"
    "**Done when:** it works — [first again](docs/one.md), \"Proof\".\n\n"
)
DONE1_CUT = (
    "## Phase 1 — First · done 2026-01-01\n\n"
    "- [one](docs/one.md)\n- [two words](docs/two.md)\n- [three](docs/three_(x).md)\n\n"
)
OPEN = (
    "## Phase 2 — Second\n\nAn open goal.\n\n"
    "- An outcome — [four](docs/four.md) · done 2026-01-02\n\n"
    "**Done when:** it works.\n\n"
)
DONE3 = "## Phase 3 — Third · done\n\nA goal.\n\n- An outcome — [five](docs/five.md)\n"
DONE3_CUT = "## Phase 3 — Third · done\n\n- [five](docs/five.md)\n"
PLAN = TOP + DONE1 + OPEN + DONE3
PLAN_CUT = TOP + DONE1_CUT + OPEN + DONE3_CUT


def encode(text, eol="\n"):
    return text.replace("\n", eol).encode("utf-8")


class CutPlanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.plan = self.root / "PLAN.md"

    def git(self, *args):
        options = ["-c", "user.name=test", "-c", "user.email=test@example.com",
                   "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false"]
        subprocess.run(["git", "-C", str(self.root), *options, *args], check=True, capture_output=True)

    def commit(self, text, eol="\n"):
        self.plan.write_bytes(encode(text, eol))
        if not (self.root / ".git").exists():
            self.git("init", "-q")
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "plan")

    def assertCut(self, before, after):
        self.commit(before)
        code, line = cut_plan.cut(self.root)
        self.assertEqual(code, 0, line)
        self.assertEqual(self.plan.read_bytes().decode("utf-8"), after)
        return line

    def test_01_done_phase_is_cut_and_open_phase_stays(self):
        line = self.assertCut(PLAN, PLAN_CUT)
        before, after = PLAN.count("\n"), PLAN_CUT.count("\n")
        self.assertEqual(line, f"PLAN.md: cut 2 done phases, {before} to {after} lines")
        self.assertTrue(line.isascii())

    def test_02_a_target_twice_gives_one_link_with_its_first_text(self):
        self.assertCut(PLAN, PLAN_CUT)
        text = self.plan.read_text("utf-8")
        self.assertEqual(text.count("(docs/one.md)"), 1)
        self.assertNotIn("first again", text)

    def test_03_done_phase_without_link_is_unchanged(self):
        text = TOP + "## Phase 1 — First · done 2026-01-01\n\nA goal, `docs/one.md`.\n\n" + OPEN
        self.assertEqual(self.assertCut(text, text), "")

    def test_04_second_run_changes_no_byte(self):
        self.assertCut(PLAN, PLAN_CUT)
        for state in ("not committed", "committed"):
            with self.subTest(state):
                if state == "committed":
                    self.git("commit", "-q", "-am", "cut")
                mtime = self.plan.stat().st_mtime_ns
                self.assertEqual(cut_plan.cut(self.root), (0, ""))
                self.assertEqual(self.plan.stat().st_mtime_ns, mtime)
                self.assertEqual(self.plan.read_bytes(), encode(PLAN_CUT))

    def test_05_phase_with_an_uncommitted_line_is_unchanged(self):
        self.commit(PLAN)
        edited = DONE1.replace("A goal sentence.", "A goal sentence, edited.")
        self.plan.write_bytes(encode(TOP + edited + OPEN + DONE3))
        code, line = cut_plan.cut(self.root)
        self.assertEqual(code, 0)
        self.assertIn("cut 1 done phase,", line)
        self.assertEqual(self.plan.read_bytes(), encode(TOP + edited + OPEN + DONE3_CUT))

    def test_06_no_repo_no_commit_or_no_plan_cuts_nothing(self):
        self.assertEqual(cut_plan.cut(self.root), (0, ""))
        self.plan.write_bytes(encode(PLAN))
        with mock.patch.dict(os.environ, {"GIT_CEILING_DIRECTORIES": str(self.root.parent)}):
            self.assertEqual(cut_plan.cut(self.root), (0, ""))
        self.git("init", "-q")
        self.assertEqual(cut_plan.cut(self.root), (0, ""))
        self.assertEqual(self.plan.read_bytes(), encode(PLAN))

    def test_07_crlf_stays_and_lf_in_git_does_not_block(self):
        for in_git in ("\r\n", "\n"):
            with self.subTest(in_git=in_git):
                self.commit(PLAN, in_git)
                self.plan.write_bytes(encode(PLAN, "\r\n"))
                self.assertEqual(cut_plan.cut(self.root)[0], 0)
                self.assertEqual(self.plan.read_bytes(), encode(PLAN_CUT, "\r\n"))

    def test_08_line_limit_is_named_from_150_lines_on(self):
        for total in (149, 150):
            with self.subTest(total=total):
                filler = "Text.\n" * (total - PLAN_CUT.count("\n"))
                line = self.assertCut(TOP + filler + DONE1 + OPEN + DONE3,
                                      TOP + filler + DONE1_CUT + OPEN + DONE3_CUT)
                self.assertIn("cut 2 done phases", line)
                warning = "PLAN.md has 150 lines; the rule says under 150"
                self.assertEqual(warning in line, total == 150)
                # Nothing is left to cut: the owner still hears of the limit.
                self.assertEqual(cut_plan.cut(self.root), (0, warning if total == 150 else ""))

    def test_10_done_in_the_middle_stays_and_the_last_phase_ends_the_file(self):
        middle = DONE1.replace("· done 2026-01-01\n\nA goal", "· done and open items\n\nA goal")
        self.assertCut(TOP + middle + DONE3, TOP + middle + DONE3_CUT)
        for end in ("", "\n\n\n"):
            with self.subTest(end=end):
                self.assertCut(TOP + DONE3.rstrip("\n") + end, TOP + DONE3_CUT)

    def test_dry_run_and_failed_write_change_nothing(self):
        self.commit(PLAN)
        code, line = cut_plan.cut(self.root, dry_run=True)
        self.assertEqual(code, 0)
        self.assertIn("dry run", line)
        with mock.patch.object(cut_plan, "replace_file", side_effect=OSError("disk full")):
            code, line = cut_plan.cut(self.root)
        self.assertEqual((code, line), (1, "PLAN.md: nothing written, disk full"))
        self.assertEqual(self.plan.read_bytes(), encode(PLAN))


if __name__ == "__main__":
    unittest.main(verbosity=2)
