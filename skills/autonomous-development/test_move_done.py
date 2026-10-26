"""Tests for move_done.py, one per case in the "Testing" sections of
docs/epics/todo-done-split.md and docs/epics/one-item-sessions.md.

    python test_move_done.py
"""

import contextlib
import io
import os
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

# HANDOVER.md sections. The waiting item keeps its own while another item closes.
WAITING = """\
## [phase 4b] Hundred daily pictures.

Part 1 of this item. Code at commit 1a2b3c4.

- Done: the picture list.
- Read first: `tools/list.py`, `pick()`, lines 1–40.

"""

SHADED = """\
## [phase 4b] Shaded grids in the pipeline.

Part 2 of this item. Code at commit 5d6e7f8.

- Done: the shrink step.
- Left: the merge.
- Read first: `tools/pipeline/shrink.py`, `merge_shades()`, lines 120–185;
  `docs/epics/shaded-grids.md`, section 2.

"""

PLAIN = """\
## [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.

Part 1 of this item. Code at commit 9a8b7c6.

- Done: the match.
"""

STALE = "## [phase 3] A renamed item.\n\nPart 1 of this item. Code at commit 0f0f0f0.\n\n"

CLOSED_SHADED = "- [x] **[phase 4b] Shaded grids in the pipeline.** (D106)\n  its detail line\n"

HANDOVER_TODO = (
    "# TODO\n\n## Now\n\n"
    "- [ ] **[phase 4b] Hundred daily pictures.** (D37) — *waits for the owner*\n"
    + CLOSED_SHADED
    + "- [ ] [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.\n"
    "\n## Discovered\n\n- [phase 4b] a finding\n"
)

REMOVED_SHADED = "HANDOVER.md: removed the section [phase 4b] Shaded grids in the pipeline."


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
        self.handover = self.root / "HANDOVER.md"

    def run_move(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = move_done.main(["--dir", str(self.root), *extra])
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

    def test_11_closed_item_removes_its_section_and_keeps_every_other_byte(self):
        lf = {"- Left: the merge.", "Part 1 of this item. Code at commit 1a2b3c4."}
        for name, eol, lf_lines in (("LF", "\n", ()), ("CRLF", "\r\n", ()), ("mixed", "\r\n", lf)):
            with self.subTest(name):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode(HANDOVER_TODO, eol))
                self.handover.write_bytes(encode("# Handover\n\n" + WAITING + SHADED + PLAIN, eol, lf_lines))
                code, out, err = self.run_move()
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(self.handover.read_bytes(), encode("# Handover\n\n" + WAITING + PLAIN, eol, lf_lines))
                self.assertEqual(self.todo.read_bytes(), encode(HANDOVER_TODO.replace(CLOSED_SHADED, ""), eol))
                self.assertEqual(self.done.read_bytes(), encode(HEADER + "## Now\n" + CLOSED_SHADED, eol))
                lines = out.splitlines()
                self.assertTrue(lines[1].startswith("moved 1 item,"), lines[1])
                self.assertEqual(lines[2:], [REMOVED_SHADED])
                self.assertFiles("TODO.md", "TODO_DONE.md", "HANDOVER.md")

    def test_12_last_section_deletes_the_file(self):
        closed_plain = "- [x] [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.\n"
        removed_plain = (
            "HANDOVER.md: removed the section [phase 8] `move_done.py` removes a closed item's "
            "`HANDOVER.md` section — D121."
        )
        cases = {
            "one closed item": (CLOSED_SHADED, SHADED, [REMOVED_SHADED]),
            "two closed items": (CLOSED_SHADED + closed_plain, SHADED + PLAIN, [REMOVED_SHADED, removed_plain]),
        }
        for name, (closed, sections, removed) in cases.items():
            with self.subTest(name):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode("# TODO\n\n## Now\n\n- [ ] an open item\n" + closed + "\n## Discovered\n"))
                self.handover.write_bytes(encode("# Handover\n\n" + sections))
                code, out, err = self.run_move()
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(
                    [line for line in out.splitlines() if line.startswith("HANDOVER.md")],
                    removed + ["HANDOVER.md: deleted, no section is left"],
                )
                self.assertFiles("TODO.md", "TODO_DONE.md")

    def test_13_no_handover_file_or_no_move_works_as_today(self):
        with self.subTest("no HANDOVER.md"):
            self.todo.write_bytes(encode(HANDOVER_TODO))
            code, out, err = self.run_move()
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(len(out.splitlines()), 2)
            self.assertFiles("TODO.md", "TODO_DONE.md")
        # Had the script looked at it, it would remove SHADED or warn about STALE.
        handover = encode("# Handover\n\n" + STALE + SHADED)
        with self.subTest("nothing to move"):
            self.todo.write_bytes(encode(HANDOVER_TODO.replace("- [x]", "- [ ]")))
            self.handover.write_bytes(handover)
            mtime = self.handover.stat().st_mtime_ns
            self.assertEqual(self.run_move(), (0, "nothing to move\n", ""))
            self.assertEqual(self.handover.read_bytes(), handover)
            self.assertEqual(self.handover.stat().st_mtime_ns, mtime)
        with self.subTest("a dry run"):
            self.done.unlink()
            self.todo.write_bytes(encode(HANDOVER_TODO))
            code, out, err = self.run_move("--dry-run")
            self.assertEqual((code, err), (0, ""))
            self.assertNotIn("HANDOVER.md", out)
            self.assertEqual(self.handover.read_bytes(), handover)
            self.assertEqual(self.handover.stat().st_mtime_ns, mtime)
            self.assertFiles("TODO.md", "HANDOVER.md")

    def test_14_heading_without_its_period_and_other_loose_forms_match(self):
        self.assertEqual(move_done.clean("  **[phase 4b] Shaded  grids `x`.** : "), "[phase 4b] Shaded grids x")
        self.assertFalse(move_done.names(" .", "anything"))
        plain = "- [x] [phase 8] `move_done.py` removes a closed item's `HANDOVER.md` section — D121.\n"
        cases = {
            "no period": (CLOSED_SHADED, "[phase 4b] Shaded grids in the pipeline"),
            "the bold title word for word": (CLOSED_SHADED, "**[phase 4b] Shaded grids in the pipeline.**"),
            "runs of spaces and a colon": (CLOSED_SHADED, " [phase 4b]  Shaded grids in   the pipeline:"),
            "no backticks": (plain, "[phase 8] move_done.py removes a closed item's HANDOVER.md section — D121"),
        }
        for name, (closed, heading) in cases.items():
            with self.subTest(name):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode(
                    "# TODO\n\n## Now\n\n- [ ] **[phase 4b] Hundred daily pictures.** (D37)\n" + closed
                ))
                self.handover.write_bytes(encode("# Handover\n\n" + WAITING + f"## {heading}\n\nPart 1 of this item.\n"))
                code, out, err = self.run_move()
                self.assertEqual((code, err), (0, ""))
                self.assertEqual(self.handover.read_bytes(), encode("# Handover\n\n" + WAITING))
                self.assertIn(f"HANDOVER.md: removed the section {heading.strip()}", out.splitlines())

    def test_15_section_for_no_open_item_stays_with_a_warning(self):
        warning = "warning: HANDOVER.md holds a section for no open item: [phase 3] A renamed item.\n"
        cases = {
            "among other sections": (STALE + SHADED + WAITING, STALE + WAITING),
            "as the last section": (STALE + SHADED, STALE),
        }
        for name, (before, after) in cases.items():
            with self.subTest(name):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode(HANDOVER_TODO))
                self.handover.write_bytes(encode("# Handover\n\n" + before))
                code, out, err = self.run_move()
                self.assertEqual((code, err), (0, warning))
                self.assertEqual(self.handover.read_bytes(), encode("# Handover\n\n" + after))
                self.assertEqual(out.splitlines()[2:], [REMOVED_SHADED])

    def test_16_section_that_names_two_items_stays_with_an_error(self):
        loop = "## [phase 8] The loop\n\nPart 1 of this item. Code at commit 1234567.\n"
        counts = "[phase 8] The loop counts parts — D122.\n"
        stop = "[phase 8] The loop's part 5 stop — D122.\n"
        cases = {
            "two open items": f"- [x] [phase 1] Done one\n- [ ] {counts}- [ ] {stop}",
            "a closed and an open item": f"- [x] {counts}- [ ] {stop}",
        }
        for name, items in cases.items():
            with self.subTest(name):
                self.done.unlink(missing_ok=True)
                self.todo.write_bytes(encode("# TODO\n\n## Now\n\n" + items))
                self.handover.write_bytes(encode("# Handover\n\n" + loop))
                code, out, err = self.run_move()
                self.assertEqual((code, err), (1, (
                    "error: the HANDOVER.md section [phase 8] The loop names 2 items of ## Now, so it stays\n"
                )))
                self.assertEqual(self.handover.read_bytes(), encode("# Handover\n\n" + loop))
                # The move itself is done.
                self.assertNotIn(b"- [x]", self.todo.read_bytes())


if __name__ == "__main__":
    unittest.main(verbosity=2)
