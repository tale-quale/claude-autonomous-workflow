"""Tests for move_done.py, one per case in the design's "Testing" section.

    python test_move_done.py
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
import move_done  # noqa: E402

# The header from docs/epics/todo-done-split.md, and the blank line after it.
HEADER = (
    "# TODO_DONE\n"
    "\n"
    "Closed items, moved here from TODO.md word for word, newest last. Headings name\n"
    "the TODO.md section an item came from. This is history, not the current truth:\n"
    "when it disagrees with the code, docs/epics/ or the decision log, those win.\n"
    "Search it by keyword and read only the matching item. Never read it whole.\n"
    "\n"
)

MIXED = """\
# TODO

Intro line.

## Now

- [ ] **[phase 1]** open one
  - [x] a ticked sub-item stays with its open parent

- [x] **[phase 1]** closed one
  its detail line

  a second paragraph of the closed item

- [ ] **[phase 2]** open two
- [x] **[phase 2]** closed two, no blank line after it
- [ ] **[phase 3]** open three

## Discovered

- [phase 1] a finding
"""

MIXED_TODO = """\
# TODO

Intro line.

## Now

- [ ] **[phase 1]** open one
  - [x] a ticked sub-item stays with its open parent

- [ ] **[phase 2]** open two
- [ ] **[phase 3]** open three

## Discovered

- [phase 1] a finding
"""

MIXED_DONE = HEADER + """\
## Now
- [x] **[phase 1]** closed one
  its detail line

  a second paragraph of the closed item

- [x] **[phase 2]** closed two, no blank line after it
"""


def encode(text, eol="\n", lf_lines=()):
    """Text as bytes with the given line ending; the lines in lf_lines get LF."""
    lines = text.split("\n")
    body = "".join(line + ("\n" if line in lf_lines else eol) for line in lines[:-1])
    return (body + lines[-1]).encode("utf-8")


class MoveDoneTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.todo = self.root / "TODO.md"
        self.done = self.root / "TODO_DONE.md"

    def run_move(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = move_done.main(["--dir", str(self.root), *args])
        return code, out.getvalue(), err.getvalue()

    def assertFiles(self, *names):
        self.assertEqual(sorted(os.listdir(self.root)), sorted(names))

    def test_01_ticked_items_move_and_open_items_stay(self):
        self.todo.write_bytes(encode(MIXED))
        code, out, _ = self.run_move()
        self.assertEqual(code, 0)
        self.assertEqual(self.todo.read_bytes(), encode(MIXED_TODO))
        self.assertEqual(self.done.read_bytes(), encode(MIXED_DONE))
        lines = out.splitlines()
        self.assertEqual(
            lines[:2],
            [
                "- [x] **[phase 1]** closed one",
                "- [x] **[phase 2]** closed two, no blank line after it",
            ],
        )
        self.assertTrue(lines[2].startswith("moved 2 items"), lines[2])
        self.assertEqual(len(lines), 3)
        self.assertFiles("TODO.md", "TODO_DONE.md")

    def test_02_nothing_ticked_writes_nothing(self):
        text = (
            "# TODO\n\n## Now\n\n- [ ] open item\n"
            "  - [x] a ticked sub-item is not a closed item\n\n"
            "## Discovered\n\n- [phase 1] a finding\n"
        )
        self.todo.write_bytes(encode(text))
        mtime = self.todo.stat().st_mtime_ns
        self.assertEqual(self.run_move(), (0, "nothing to move\n", ""))
        self.assertEqual(self.todo.read_bytes(), encode(text))
        self.assertEqual(self.todo.stat().st_mtime_ns, mtime)
        self.assertFiles("TODO.md")

    def test_03_second_run_is_a_no_op(self):
        self.todo.write_bytes(encode(MIXED))
        self.assertEqual(self.run_move()[0], 0)
        todo, done = self.todo.read_bytes(), self.done.read_bytes()
        self.assertEqual(self.run_move(), (0, "nothing to move\n", ""))
        self.assertEqual(self.todo.read_bytes(), todo)
        self.assertEqual(self.done.read_bytes(), done)
        self.assertFiles("TODO.md", "TODO_DONE.md")

    def test_04_line_endings_are_kept(self):
        for eol in ("\r\n", "\n"):
            with self.subTest(eol=eol):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode(MIXED, eol))
                self.assertEqual(self.run_move()[0], 0)
                self.assertEqual(self.todo.read_bytes(), encode(MIXED_TODO, eol))
                # The header and the copied heading take the ending of TODO.md.
                self.assertEqual(self.done.read_bytes(), encode(MIXED_DONE, eol))
        with self.subTest("each line keeps its own ending"):
            self.done.unlink()
            lf = {"  its detail line", "- [ ] **[phase 2]** open two"}
            self.todo.write_bytes(encode(MIXED, "\r\n", lf))
            self.assertEqual(self.run_move()[0], 0)
            self.assertEqual(self.todo.read_bytes(), encode(MIXED_TODO, "\r\n", lf))
            self.assertEqual(self.done.read_bytes(), encode(MIXED_DONE, "\r\n", lf))

    def test_05_now_and_discovered_stay_when_empty(self):
        self.todo.write_bytes(encode(
            "# TODO\n\n## Now\n\n- [x] the only item\n\n"
            "## Discovered\n\n- [x] a finding someone ticked\n"
        ))
        self.assertEqual(self.run_move()[0], 0)
        self.assertEqual(self.todo.read_bytes(), encode("# TODO\n\n## Now\n\n## Discovered\n\n"))
        self.assertEqual(self.done.read_bytes(), encode(
            HEADER + "## Now\n- [x] the only item\n\n"
            "## Discovered\n- [x] a finding someone ticked\n"
        ))

    def test_06_emptied_extra_section_moves_with_heading_and_prose(self):
        owed = (
            "## Owed before moving on\n\nProse under the heading.\n\n"
            "- [x] owed one\n- [x] owed two\n\nClosing prose at column 0.\n\n"
        )
        rest = (
            "## Now\n\n- [ ] open now\n\n"
            "## Mixed\n\n- [x] mixed closed\n- [ ] mixed open\n\n"
            "## Notes\n\nOnly prose here, no items.\n\n"
            "## Discovered\n"
        )
        self.todo.write_bytes(encode("# TODO\n\n" + owed + rest))
        self.assertEqual(self.run_move()[0], 0)
        # A section that keeps an open item stays, and so does one with no items.
        self.assertEqual(self.todo.read_bytes(), encode(
            "# TODO\n\n" + rest.replace("- [x] mixed closed\n", "")
        ))
        self.assertEqual(self.done.read_bytes(), encode(
            HEADER + owed + "## Mixed\n- [x] mixed closed\n"
        ))

    def test_07_heading_written_only_when_section_changes(self):
        existing = HEADER + "## Extra\n- [x] older extra\n\n## Now\n- [x] older now\n\n"
        self.done.write_bytes(encode(existing))
        self.todo.write_bytes(encode(
            "# TODO\n\n## Now\n\n- [x] now one\n- [x] now two\n- [ ] now open\n\n"
            "## Extra\n\n- [x] extra one\n- [ ] extra open\n- [x] extra two\n\n"
            "## Discovered\n"
        ))
        self.assertEqual(self.run_move()[0], 0)
        # ## Now is already the last heading; ## Extra is written once for both items.
        self.assertEqual(self.done.read_bytes(), encode(
            existing + "- [x] now one\n- [x] now two\n"
            "## Extra\n- [x] extra one\n- [x] extra two\n\n"
        ))

    def test_08_capital_x_moves_open_and_discovered_items_stay(self):
        discovered = "## Discovered\n\n- [phase 1] a finding with no checkbox\n- a plain bullet\n"
        self.todo.write_bytes(encode(
            "# TODO\n\n## Now\n\n- [X] capital tick\n- [x] small tick\n- [ ] open item\n\n"
            + discovered
        ))
        self.assertEqual(self.run_move()[0], 0)
        self.assertEqual(self.todo.read_bytes(), encode(
            "# TODO\n\n## Now\n\n- [ ] open item\n\n" + discovered
        ))
        self.assertEqual(self.done.read_bytes(), encode(
            HEADER + "## Now\n- [X] capital tick\n- [x] small tick\n"
        ))

    def test_09_failed_safety_check_exits_1_and_writes_nothing(self):
        real_render = move_done.render
        breakages = {
            "TODO.md loses a byte": lambda todo, segments: (todo[:-1], segments),
            "a moved item is lost": lambda todo, segments: (todo, segments[:-1]),
        }
        for name, breakage in breakages.items():
            with self.subTest(name):
                self.todo.write_bytes(encode(MIXED))
                mtime = self.todo.stat().st_mtime_ns
                broken = lambda *args: breakage(*real_render(*args))  # noqa: E731
                with mock.patch.object(move_done, "render", broken):
                    code, out, err = self.run_move()
                self.assertEqual((code, out), (1, ""))
                self.assertIn("safety check failed", err)
                self.assertEqual(self.todo.read_bytes(), encode(MIXED))
                self.assertEqual(self.todo.stat().st_mtime_ns, mtime)
                self.assertFiles("TODO.md")

    def test_10_last_item_without_final_line_break_moves_intact(self):
        for eol in ("\n", "\r\n"):
            with self.subTest(eol=eol):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode(
                    "# TODO\n\n## Now\n\n- [ ] open item\n"
                    "- [x] last item\n  its last line has no line break",
                    eol,
                ))
                self.assertEqual(self.run_move()[0], 0)
                self.assertEqual(self.todo.read_bytes(), encode("# TODO\n\n## Now\n\n- [ ] open item\n", eol))
                self.assertEqual(self.done.read_bytes(), encode(
                    HEADER + "## Now\n- [x] last item\n  its last line has no line break\n", eol
                ))

    def test_11_plan_is_cut_after_a_move_and_not_in_a_dry_run(self):
        """Case 9 of docs/epics/plan-cut.md. There is no decision log here."""
        plan = self.root / "PLAN.md"
        done = "## Phase 1 \u00b7 done 2026-01-01\n\n"
        text = encode("# Plan\n\n" + done + "A goal, [one](one.md).\n")
        plan.write_bytes(text)
        self.todo.write_bytes(encode(MIXED))
        for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "start"]):
            subprocess.run(["git", "-C", str(self.root), "-c", "user.name=test",
                            "-c", "user.email=test@example.com", "-c", "commit.gpgsign=false",
                            "-c", "core.autocrlf=false", *args], check=True, capture_output=True)

        code, out, _ = self.run_move("--dry-run")
        self.assertEqual(code, 0)
        self.assertNotIn("PLAN.md", out)
        self.assertEqual(plan.read_bytes(), text)

        code, out, _ = self.run_move()
        self.assertEqual(code, 0)
        self.assertIn("PLAN.md: cut 1 done phase, 5 to 5 lines", out)
        self.assertEqual(plan.read_bytes(), encode("# Plan\n\n" + done + "- [one](one.md)\n"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
