"""Tests for skill_update.py, one per case in docs/epics/skill-library-update.md, "Testing",
and in docs/epics/skill-update-hidden-characters.md, "Testing".

    python test_skill_update.py

Each case builds a small library and a small collection in a temporary folder. The
release lookup and the download are replaced: no test uses the network, and the real
library is never touched.
"""

import contextlib
import datetime
import io
import json
import os
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_update  # noqa: E402

OLD = 1_000_000_000  # 2001, a date older than any file the tests write
SINCE = datetime.date(2020, 1, 1)
TAG = "\U000E0049"  # A Unicode tag character.
TURN = "\u202E"  # A text-direction control.


def skill(text, **more):
    """The files of one skill folder: {path: content}."""
    return {"SKILL.md": f"---\nname: skill\ndescription: {text}\n---\n\nBody.\n", **more}


def write_folder(folder, files):
    for relative, content in files.items():
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content if isinstance(content, bytes) else content.encode("utf-8"))


def make_old(folder):
    for path in folder.rglob("*"):
        os.utime(path, (OLD, OLD))


def tree(folder):
    """{path: (size, change time)} of every file and folder below, to prove that nothing changed."""
    return {path.relative_to(folder).as_posix(): (path.stat().st_size, path.stat().st_mtime_ns)
            for path in folder.rglob("*")}


class UpdateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.library = self.root / "library"
        self.library.mkdir()
        self.downloads = 0

    def state(self):
        return json.loads((self.library / skill_update.STATE_NAME).read_text(encoding="utf-8"))

    def text(self, name):
        return (self.library / name / "SKILL.md").read_text(encoding="utf-8")

    def update(self, release, collection, failed=(), unwritten=(), **options):
        """One run against a fake collection: {folder name: {path: content}}. Returns the report's lines.

        `unwritten` names `<folder>/<path>` files that the download lists but that are not there.
        """
        def download(source, tag, target):
            self.downloads += 1
            self.assertEqual((source, tag), (skill_update.SOURCE, release))
            for name, files in collection.items():
                write_folder(target / name, files)
            for path in unwritten:
                (target / path).unlink()
            return set(failed), {name: list(files) for name, files in collection.items()}

        lines = []
        try:
            skill_update.update(self.library, latest=lambda source: release, download=download,
                                out=lines.append, **options)
        finally:
            self.assertEqual([path.name for path in self.root.iterdir()], ["library"])  # The temporary folder is gone.
        return lines

    def install(self, collection, release="v1"):
        """A first update into the empty library, so every folder has a record."""
        self.update(release, collection)

    def test_new_folder_copied_in_and_recorded(self):
        lines = self.update("v1", {"alpha": skill("Alpha.", **{"scripts/run.py": "print(1)\n"})})
        self.assertEqual(lines, [
            "v1 (was: none)", "new: 1", "updated: 0", "unchanged: 0", "edited by you, kept: 0",
            "not in the collection, kept: 0", "failed, kept as they were: 0"])
        self.assertIn("Alpha.", self.text("alpha"))
        self.assertTrue((self.library / "alpha" / "scripts" / "run.py").is_file())
        state = self.state()
        self.assertEqual((state["source"], state["release"]), (skill_update.SOURCE, "v1"))
        self.assertEqual(state["updated"], datetime.date.today().isoformat())
        self.assertEqual(state["folders"], {"alpha": skill_update.checksum(self.library / "alpha")})

    def test_changed_folder_replaced_and_unchanged_one_left(self):
        self.install({"alpha": skill("Alpha.", **{"old.md": "old\n"}), "beta": skill("Beta.")})
        os.utime(self.library / "beta" / "SKILL.md", (OLD, OLD))
        lines = self.update("v2", {"alpha": skill("Alpha, second."), "beta": skill("Beta.")})
        self.assertEqual(lines[:4], ["v2 (was: v1)", "new: 0", "updated: 1", "unchanged: 1"])
        self.assertIn("Alpha, second.", self.text("alpha"))
        self.assertFalse((self.library / "alpha" / "old.md").exists())
        self.assertEqual((self.library / "beta" / "SKILL.md").stat().st_mtime, OLD)
        self.assertEqual(self.state()["folders"], {
            name: skill_update.checksum(self.library / name) for name in ("alpha", "beta")})

    def test_edited_folder_skipped_named_and_record_stays(self):
        self.install({"alpha": skill("Alpha.")})
        record = self.state()["folders"]["alpha"]
        write_folder(self.library / "alpha", skill("My own words."))
        for release in ("v2", "v3"):  # It stays protected in the run after, too.
            lines = self.update(release, {"alpha": skill("Alpha, second.")})
            self.assertEqual(lines[1:5], ["new: 0", "updated: 0", "unchanged: 0", "edited by you, kept: 1: alpha"])
            self.assertIn("My own words.", self.text("alpha"))
            self.assertEqual(self.state()["folders"], {"alpha": record})

    def test_folder_without_record_skipped(self):
        write_folder(self.library / "alpha", skill("Alpha."))
        make_old(self.library)
        lines = self.update("v1", {"alpha": skill("Alpha, second.")})
        self.assertEqual(lines[4], "edited by you, kept: 1: alpha")
        self.assertIn("Alpha.", self.text("alpha"))
        self.assertEqual(self.state()["folders"], {})

    def test_edited_since_replaces_old_folder_and_skips_newer_one(self):
        for name in ("alpha", "beta", "gamma"):
            write_folder(self.library / name, skill(f"{name}, first."))
        make_old(self.library)
        write_folder(self.library / "beta", {"notes.md": "mine\n"})  # A file of today.
        collection = {"alpha": skill("alpha, second."), "beta": skill("beta, second."), "gamma": skill("gamma, first.")}
        lines = self.update("v1", collection, edited_since=SINCE)
        self.assertEqual(lines[1:5], ["new: 0", "updated: 1", "unchanged: 1", "edited by you, kept: 1: beta"])
        self.assertIn("alpha, second.", self.text("alpha"))
        self.assertIn("beta, first.", self.text("beta"))
        self.assertEqual(sorted(self.state()["folders"]), ["alpha", "gamma"])
        # Without the option, the run after knows alpha and gamma by their records.
        lines = self.update("v2", {**collection, "alpha": skill("alpha, third.")})
        self.assertEqual(lines[1:5], ["new: 0", "updated: 1", "unchanged: 1", "edited by you, kept: 1: beta"])

    def test_folder_the_download_lacks_kept_and_named_with_or_without_skill_md(self):
        self.install({"alpha": skill("Alpha."), "gone": skill("Gone.")})
        write_folder(self.library / "docs", {"notes.md": "notes\n"})
        before = tree(self.library / "gone"), tree(self.library / "docs")
        lines = self.update("v2", {"alpha": skill("Alpha.")})
        self.assertEqual(lines[5], "not in the collection, kept: 2: docs, gone")
        self.assertEqual((tree(self.library / "gone"), tree(self.library / "docs")), before)
        self.assertEqual(sorted(self.state()["folders"]), ["alpha"])  # The record of `gone` is dropped.

    def test_group_folder_the_download_lacks_kept_and_named(self):
        group = {"scan/SKILL.md": skill("Scan.")["SKILL.md"]}  # No SKILL.md of its own.
        self.install({"alpha": skill("Alpha."), "security": group})
        before = tree(self.library / "security")
        lines = self.update("v2", {"alpha": skill("Alpha.")})
        self.assertEqual(lines[5], "not in the collection, kept: 1: security")
        self.assertEqual(tree(self.library / "security"), before)

    def test_group_folder_the_download_has_is_not_named(self):
        group = {"scan/SKILL.md": skill("Scan.")["SKILL.md"]}
        self.install({"alpha": skill("Alpha."), "security": group})
        lines = self.update("v2", {"alpha": skill("Alpha."), "security": group})
        self.assertEqual(lines[3:6], ["unchanged: 2", "edited by you, kept: 0", "not in the collection, kept: 0"])

    def test_deleted_folder_comes_back(self):
        collection = {"alpha": skill("Alpha."), "beta": skill("Beta.")}
        self.install(collection)
        skill_update.shutil.rmtree(self.library / "alpha")
        lines = self.update("v2", collection)
        self.assertEqual(lines[1:4], ["new: 1", "updated: 0", "unchanged: 1"])
        self.assertIn("Alpha.", self.text("alpha"))

    def test_dry_run_changes_nothing_and_prints_the_same_counts(self):
        self.install({"alpha": skill("Alpha."), "beta": skill("Beta."), "gone": skill("Gone.")})
        write_folder(self.library / "beta", skill("My own words."))
        collection = {"alpha": skill("Alpha, second."), "beta": skill("Beta, second."), "new": skill("New.")}
        before = tree(self.library)
        lines = self.update("v2", collection, dry_run=True)
        self.assertEqual(tree(self.library), before)
        self.assertEqual(self.state()["release"], "v1")
        self.assertEqual(lines[0], "dry run, nothing changed:")
        self.assertEqual(lines[1:], self.update("v2", collection))
        self.assertEqual(lines[1:], [
            "v2 (was: v1)", "new: 1", "updated: 1", "unchanged: 0", "edited by you, kept: 1: beta",
            "not in the collection, kept: 1: gone", "failed, kept as they were: 0"])

    def test_dry_run_of_the_first_run_writes_no_state_file(self):
        self.update("v1", {"alpha": skill("Alpha.")}, dry_run=True)
        self.assertEqual(list(self.library.iterdir()), [])

    def test_download_with_too_few_skill_folders_stops(self):
        self.install({name: skill(name) for name in ("a", "b", "c", "d", "e")})
        before = tree(self.library)
        broken = {"a": skill("a, second."), "b": skill("b, second."), "docs": {"notes.md": "no skill\n"}}
        with self.assertRaisesRegex(skill_update.UpdateError, "holds 2 skill folders, the library holds 5"):
            self.update("v2", broken)
        self.assertEqual(tree(self.library), before)
        self.assertEqual(self.state()["release"], "v1")
        self.assertEqual(self.update("v2", {**broken, "c": skill("c")})[2], "updated: 2")  # 3 of 5 is enough.

    def test_same_release_stops_before_the_download(self):
        self.install({"alpha": skill("Alpha.")})
        self.assertEqual(self.downloads, 1)
        before = tree(self.library)
        lines = self.update("v1", {"alpha": skill("Alpha, second.")})
        self.assertEqual(lines, [f"up to date: v1, updated {datetime.date.today().isoformat()}"])
        self.assertEqual(self.downloads, 1)
        self.assertEqual(tree(self.library), before)

    def test_failed_move_leaves_the_old_folder_and_names_it(self):
        self.install({"alpha": skill("Alpha."), "beta": skill("Beta.")})
        record = self.state()["folders"]["alpha"]
        before = tree(self.library / "alpha")
        real_move = skill_update.move

        def move(source, target):
            if Path(target) == self.library / "alpha" and Path(source).parent.name.startswith("skills-update-"):
                raise PermissionError("in use")
            real_move(source, target)

        with mock.patch.object(skill_update, "move", move):
            lines = self.update("v2", {"alpha": skill("Alpha, second."), "beta": skill("Beta, second.")})
        self.assertEqual(lines[2], "updated: 1")
        self.assertEqual(lines[6], "failed, kept as they were: 1: alpha")
        self.assertEqual(tree(self.library / "alpha"), before)
        self.assertIn("Beta, second.", self.text("beta"))
        self.assertEqual(self.state()["folders"]["alpha"], record)

    def test_old_folder_that_cannot_move_back_stays_in_the_temporary_folder(self):
        self.install({"alpha": skill("Alpha.")})
        real_move = skill_update.move

        def move(source, target):
            if Path(target) == self.library / "alpha":
                raise PermissionError("in use")
            real_move(source, target)

        with mock.patch.object(skill_update, "move", move):
            with self.assertRaisesRegex(skill_update.StrandedError, "alpha could not move back"):
                skill_update.update(self.library, latest=lambda source: "v2", out=lambda line: None,
                                    download=lambda source, tag, target: write_folder(
                                        target / "alpha", skill("Alpha, second.")) or (set(), {}))
        kept = [path for path in self.root.glob("skills-update-*/old-*/alpha/SKILL.md")]
        self.assertEqual(len(kept), 1)
        self.assertIn("Alpha.", kept[0].read_text(encoding="utf-8"))
        self.assertEqual(self.state()["release"], "v1")

    def test_folder_that_failed_in_the_unpacking_is_left_and_named(self):
        self.install({"alpha": skill("Alpha."), "beta": skill("Beta.")})
        before = tree(self.library / "alpha")
        collection = {"alpha": {"half.md": "half\n"}, "beta": skill("Beta."), "fresh": {"half.md": "half\n"}}
        lines = self.update("v2", collection, failed={"alpha", "fresh"})
        self.assertEqual(lines[1:4], ["new: 0", "updated: 0", "unchanged: 1"])
        self.assertEqual(lines[5:], ["not in the collection, kept: 0", "failed, kept as they were: 2: alpha, fresh"])
        self.assertEqual(tree(self.library / "alpha"), before)
        self.assertFalse((self.library / "fresh").exists())
        self.assertEqual(sorted(self.state()["folders"]), ["alpha", "beta"])

    def blocked(self, folder):
        """Replaces the checksum: reading that folder fails, as when an antivirus blocks a file."""
        real_checksum = skill_update.checksum

        def checksum(path):
            if folder(Path(path)):
                raise OSError(22, "Invalid argument")
            return real_checksum(path)
        return mock.patch.object(skill_update, "checksum", checksum)

    def test_downloaded_folder_that_cannot_be_read_is_failed(self):
        self.install({"alpha": skill("Alpha."), "beta": skill("Beta.")})
        record = self.state()["folders"]["alpha"]
        before = tree(self.library / "alpha")
        collection = {"alpha": skill("Alpha, second."), "beta": skill("Beta, second."), "fresh": skill("Fresh.")}
        with self.blocked(lambda path: path.name in ("alpha", "fresh") and path.parent != self.library):
            lines = self.update("v2", collection)
        self.assertEqual(lines, [
            "v2 (was: v1)", "new: 0", "updated: 1", "unchanged: 0", "edited by you, kept: 0",
            "not in the collection, kept: 0", "failed, kept as they were: 2: alpha, fresh"])
        self.assertEqual(tree(self.library / "alpha"), before)
        self.assertFalse((self.library / "fresh").exists())
        self.assertIn("Beta, second.", self.text("beta"))
        self.assertEqual(self.state()["folders"]["alpha"], record)
        self.assertEqual(sorted(self.state()["folders"]), ["alpha", "beta"])

    def test_downloaded_folder_that_lacks_a_file_of_its_list_is_failed(self):
        self.install({"alpha": skill("Alpha.", **{"notes/a.md": "a\n"}), "beta": skill("Beta.")})
        before = tree(self.library)
        collection = {"alpha": skill("Alpha, second.", **{"notes/a.md": "a\n"}), "beta": skill("Beta, second."),
                      "fresh": skill("Fresh.", **{"payload.md": "deleted by the antivirus\n"})}
        gone = ("alpha/notes/a.md", "fresh/payload.md")
        lines = self.update("v2", collection, unwritten=gone, dry_run=True)
        self.assertEqual(lines[1:], [
            "v2 (was: v1)", "new: 0", "updated: 1", "unchanged: 0", "edited by you, kept: 0",
            "not in the collection, kept: 0", "failed, kept as they were: 2: alpha, fresh"])
        self.assertEqual(tree(self.library), before)
        self.assertEqual(self.update("v2", collection, unwritten=gone), lines[1:])
        self.assertIn("Alpha.", self.text("alpha"))
        self.assertTrue((self.library / "alpha" / "notes" / "a.md").is_file())
        self.assertFalse((self.library / "fresh").exists())
        self.assertIn("Beta, second.", self.text("beta"))

    def test_file_that_disappears_before_the_move_makes_its_folder_failed(self):
        self.install({"gamma": skill("Gamma.")})
        record = self.state()["folders"]["gamma"]
        before = tree(self.library / "gamma")
        real_move = skill_update.move
        moves = []

        def move(source, target):
            if not moves:  # The first move, of `alpha`: the plan is made, `beta` and `gamma` have not moved.
                for name in ("beta", "gamma"):
                    (Path(source).parent / name / "SKILL.md").unlink()
            moves.append(Path(target).name)
            real_move(source, target)

        collection = {"alpha": skill("Alpha."), "beta": skill("Beta."), "gamma": skill("Gamma, second.")}
        with mock.patch.object(skill_update, "move", move):
            lines = self.update("v2", collection)
        self.assertEqual(moves, ["alpha"])
        self.assertEqual(lines[1:4], ["new: 1", "updated: 0", "unchanged: 0"])
        self.assertEqual(lines[6], "failed, kept as they were: 2: beta, gamma")
        self.assertFalse((self.library / "beta").exists())
        self.assertEqual(tree(self.library / "gamma"), before)
        self.assertEqual(self.state()["folders"], {
            "alpha": skill_update.checksum(self.library / "alpha"), "gamma": record})

    def test_library_folder_that_cannot_be_read_is_failed(self):
        self.install({"alpha": skill("Alpha."), "beta": skill("Beta.")})
        record = self.state()["folders"]["alpha"]
        before = tree(self.library / "alpha")
        with self.blocked(lambda path: path == self.library / "alpha"):
            lines = self.update("v2", {"alpha": skill("Alpha, second."), "beta": skill("Beta, second.")})
        self.assertEqual(lines[2], "updated: 1")
        self.assertEqual(lines[6], "failed, kept as they were: 1: alpha")
        self.assertEqual(tree(self.library / "alpha"), before)
        self.assertEqual(self.state()["folders"]["alpha"], record)

    def test_pycache_does_not_make_a_folder_edited(self):
        self.install({"alpha": skill("Alpha.", **{"scripts/run.py": "print(1)\n"})})
        write_folder(self.library / "alpha", {"scripts/__pycache__/run.cpython-313.pyc": "cache", "old.pyc": "cache"})
        lines = self.update("v2", {"alpha": skill("Alpha, second.")})
        self.assertEqual(lines[2:5], ["updated: 1", "unchanged: 0", "edited by you, kept: 0"])

    def test_loose_files_untouched(self):
        loose = {"INDEX.txt": "# fingerprint: 0\n", "README.md": "readme\n"}
        write_folder(self.library, loose)
        make_old(self.library)
        before = tree(self.library)
        self.update("v1", {"alpha": skill("Alpha."), "INDEX.txt": {"SKILL.md": "a folder, never the file\n"}})
        after = tree(self.library)
        self.assertEqual({name: after[name] for name in before}, before)
        self.assertEqual((self.library / "INDEX.txt").read_text(), loose["INDEX.txt"])

    def test_more_than_20_names_end_with_and_n_more(self):
        collection = {f"skill-{number:02}": skill("Text.") for number in range(23)}
        for name, files in collection.items():
            write_folder(self.library / name, files)  # No record, so every folder is the owner's.
        lines = self.update("v1", collection)
        names = ", ".join(f"skill-{number:02}" for number in range(20))
        self.assertEqual(lines[4], f"edited by you, kept: 23: {names}, and 3 more")
        self.assertEqual(skill_update.names_line("failed", [str(number) for number in range(20)]),
                         "failed: 20: " + ", ".join(str(number) for number in range(20)))

    def assert_held_back(self, files, hit, name="fresh", shown=None):
        """A new folder with these files is not taken, and the report names it with this hit."""
        lines = self.update("v1", {name: files})
        self.assertEqual(lines[1], "new: 0")
        self.assertEqual(lines[7:], [f"hidden characters, not taken: 1: {shown or name} ({hit})"])
        self.assertFalse((self.library / name).exists())
        self.assertEqual(self.state()["folders"], {})

    def test_new_folder_with_a_tag_character_is_hidden_and_the_others_go_on(self):
        lines = self.update("v1", {"alpha": skill("Alpha."), "fresh": skill(f"Fresh.{TAG}")})
        self.assertEqual(lines, [
            "v1 (was: none)", "new: 1", "updated: 0", "unchanged: 0", "edited by you, kept: 0",
            "not in the collection, kept: 0", "failed, kept as they were: 0",
            "hidden characters, not taken: 1: fresh (SKILL.md, U+E0049)"])
        self.assertFalse((self.library / "fresh").exists())
        self.assertIn("Alpha.", self.text("alpha"))
        self.assertEqual(sorted(self.state()["folders"]), ["alpha"])

    def test_text_direction_control_one_level_deeper_is_hidden(self):
        self.assert_held_back(skill("Fresh.", **{"references/notes.md": f"a{TURN}b\n"}), "references/notes.md, U+202E")

    def test_updated_folder_with_a_hit_keeps_the_old_folder_and_record(self):
        self.install({"alpha": skill("Alpha.")})
        record = self.state()["folders"]["alpha"]
        before = tree(self.library / "alpha")
        lines = self.update("v2", {"alpha": skill(f"Alpha, second.{TAG}")})
        self.assertEqual(lines[2], "updated: 0")
        self.assertEqual(lines[7:], ["hidden characters, not taken: 1: alpha (SKILL.md, U+E0049)"])
        self.assertEqual(tree(self.library / "alpha"), before)
        self.assertEqual(self.state()["folders"], {"alpha": record})

    def test_dry_run_names_the_same_hidden_folder(self):
        self.install({"alpha": skill("Alpha.")})
        before = tree(self.library)
        collection = {"alpha": skill(f"Alpha, second.{TAG}"), "fresh": skill(f"Fresh.{TURN}")}
        lines = self.update("v2", collection, dry_run=True)
        self.assertEqual(tree(self.library), before)
        self.assertEqual(lines[-1], "hidden characters, not taken: 2: alpha (SKILL.md, U+E0049), fresh (SKILL.md, U+202E)")
        self.assertEqual(self.update("v2", collection), lines[1:])

    def test_bad_utf8_byte_does_not_switch_the_check_off(self):
        self.assert_held_back(skill("Fresh.", **{"notes.md": b"bad \xff byte " + TAG.encode("utf-8")}), "notes.md, U+E0049")

    def test_content_of_a_file_with_a_nul_byte_is_not_checked(self):
        lines = self.update("v1", {"fresh": skill("Fresh.", **{"image.bin": b"\0" + TAG.encode("utf-8")})})
        self.assertEqual((lines[1], len(lines)), ("new: 1", 7))

    def test_hidden_character_in_a_file_name_is_printed_as_its_code_point(self):
        self.assert_held_back(skill("Fresh.", **{f"notes{TAG}.md": b"\0"}), "notesU+E0049.md, U+E0049")

    def test_hidden_character_in_the_folder_name_is_printed_as_its_code_point(self):
        self.assert_held_back(skill("Fresh."), "name, U+E0049", name=f"fresh{TAG}", shown="freshU+E0049")

    def test_no_line_of_the_report_prints_a_hidden_character(self):
        write_folder(self.library / f"mine{TAG}", skill("Mine."))
        lines = self.update("v1", {"alpha": skill("Alpha.")})
        self.assertEqual(lines[5], "not in the collection, kept: 1: mineU+E0049")

    def test_edited_and_unchanged_folders_are_not_checked(self):
        for name in ("alpha", "beta"):
            write_folder(self.library / name, skill(f"{name}{TAG}"))
        make_old(self.library)
        write_folder(self.library / "beta", {"notes.md": f"mine{TAG}\n"})  # A file of today.
        lines = self.update("v1", {name: skill(f"{name}{TAG}") for name in ("alpha", "beta")}, edited_since=SINCE)
        self.assertEqual(lines[1:], [
            "new: 0", "updated: 0", "unchanged: 1", "edited by you, kept: 1: beta",
            "not in the collection, kept: 0", "failed, kept as they were: 0"])

    def test_downloaded_file_that_the_check_cannot_read_makes_its_folder_failed(self):
        with mock.patch.object(skill_update, "hidden_hit", side_effect=OSError(22, "Invalid argument")):
            lines = self.update("v1", {"fresh": skill("Fresh.")})
        self.assertEqual(lines[6:], ["failed, kept as they were: 1: fresh"])
        self.assertFalse((self.library / "fresh").exists())

    def test_first_and_last_code_point_of_each_range_and_their_neighbors(self):
        folder = self.root / "library" / "alpha"
        for number in (0xE0000, 0xE007F, 0x202A, 0x202E, 0x2066, 0x2069):
            with self.subTest(hit=hex(number)):
                write_folder(folder, {"SKILL.md": f"a{chr(number)}b"})
                self.assertEqual(skill_update.hidden_hit(folder), ("SKILL.md", f"U+{number:X}"))
        for number in (0xDFFFF, 0xE0080, 0x2029, 0x202F, 0x2065, 0x206A):
            with self.subTest(no_hit=hex(number)):
                write_folder(folder, {"SKILL.md": f"a{chr(number)}b"})
                self.assertIsNone(skill_update.hidden_hit(folder))


class UnpackTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / "target"
        self.target.mkdir()

    @staticmethod
    def archive(members):
        """A .tar.gz in memory. A member is (name, text), (name, None) for a folder or (name, "->target") for a link."""
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode="w:gz") as archive:
            for name, text in members:
                info = tarfile.TarInfo(name)
                if text is None:
                    info.type, info.mode = tarfile.DIRTYPE, 0o755
                    archive.addfile(info)
                elif text.startswith("->"):
                    info.type, info.linkname = tarfile.SYMTYPE, text[2:]
                    archive.addfile(info)
                else:
                    content = text.encode("utf-8")
                    info.size = len(content)
                    archive.addfile(info, io.BytesIO(content))
        data.seek(0)
        return data

    def unpacked(self):
        return sorted(path.relative_to(self.target).as_posix() for path in self.target.rglob("*"))

    def test_only_skills_unpacked_links_skipped_two_path_parts_dropped(self):
        failed, files = skill_update.unpack(self.archive([
            ("repo-v1", None),
            ("repo-v1/README.md", "outside\n"),
            ("repo-v1/docs/skills/guide.md", "outside\n"),
            ("repo-v1/skills", None),
            ("repo-v1/skills/README.md", "a loose file\n"),
            ("repo-v1/skills/alpha", None),
            ("repo-v1/skills/alpha/SKILL.md", "alpha\n"),
            ("repo-v1/skills/alpha/scripts/run.py", "print(1)\n"),
            ("repo-v1/skills/alpha/link.md", "->SKILL.md"),
            ("repo-v1/skills/alpha/escape", "->../../../outside"),
            ("repo-v1/skills/group/inner/SKILL.md", "inner\n"),
            ("repo-v1/skills/empty", None),
        ]), self.target)
        self.assertEqual(failed, set())
        self.assertEqual(files, {"alpha": ["SKILL.md", "scripts/run.py"], "group": ["inner/SKILL.md"], "empty": []})
        self.assertEqual(self.unpacked(), [
            "alpha", "alpha/SKILL.md", "alpha/scripts", "alpha/scripts/run.py",
            "empty", "group", "group/inner", "group/inner/SKILL.md"])
        self.assertEqual((self.target / "alpha" / "SKILL.md").read_text(), "alpha\n")

    def test_member_that_cannot_be_written_marks_its_folder_failed(self):
        failed, files = skill_update.unpack(self.archive([
            ("repo-v1/skills/alpha/SKILL.md", "alpha\n"),
            ("repo-v1/skills/bad/SKILL.md", "bad\n"),
            ("repo-v1/skills/bad/../../../evil.md", "outside the target\n"),
            ("repo-v1/skills/beta/SKILL.md", "beta\n"),
        ]), self.target)
        self.assertEqual(failed, {"bad"})
        self.assertEqual(files, {"alpha": ["SKILL.md"], "bad": ["SKILL.md"], "beta": ["SKILL.md"]})
        self.assertFalse((self.target.parent / "evil.md").exists())
        self.assertTrue((self.target / "alpha" / "SKILL.md").is_file())
        self.assertTrue((self.target / "beta" / "SKILL.md").is_file())


class DownloadTest(unittest.TestCase):
    """The two network functions, with `urlopen` replaced."""

    class Reply(io.BytesIO):
        def __init__(self, data, headers):
            super().__init__(data)
            self.headers = headers

    def open_with(self, data, headers):
        self.requests = []

        def urlopen(request, timeout=None):
            self.requests.append(request.full_url)
            return self.Reply(data, headers)
        return mock.patch.object(skill_update.urllib.request, "urlopen", urlopen)

    def test_latest_release_reads_the_tag(self):
        with self.open_with(b'{"tag_name": "v19.1.0", "name": "Release"}', {}):
            self.assertEqual(skill_update.latest_release("owner/repo"), "v19.1.0")
        self.assertEqual(self.requests, ["https://api.github.com/repos/owner/repo/releases/latest"])
        with self.open_with(b'{"message": "Not Found"}', {}), self.assertRaises(skill_update.UpdateError):
            skill_update.latest_release("owner/repo")

    def test_download_that_ends_early_stops(self):
        data = UnpackTest.archive([("repo-v1/skills/alpha/SKILL.md", "alpha\n")]).getvalue()
        with tempfile.TemporaryDirectory() as tmp:
            with self.open_with(data, {"Content-Length": str(len(data))}):
                self.assertEqual(skill_update.download_release("owner/repo", "v1", Path(tmp)),
                                 (set(), {"alpha": ["SKILL.md"]}))
            self.assertEqual(self.requests, ["https://codeload.github.com/owner/repo/tar.gz/refs/tags/v1"])
            self.assertTrue((Path(tmp) / "alpha" / "SKILL.md").is_file())
            with self.open_with(data, {"Content-Length": str(len(data) + 100)}):
                with self.assertRaisesRegex(skill_update.UpdateError, "ended early"):
                    skill_update.download_release("owner/repo", "v1", Path(tmp))


class MainTest(unittest.TestCase):
    def run_main(self, *args, **patches):
        out, err = io.StringIO(), io.StringIO()
        out.reconfigure = lambda **_: None
        with contextlib.ExitStack() as stack:
            for name, value in patches.items():
                stack.enter_context(mock.patch.object(skill_update, name, value))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = skill_update.main(["skill_update.py", *args])
        return code, out.getvalue().splitlines(), err.getvalue()

    def test_command_line(self):
        with tempfile.TemporaryDirectory() as tmp:
            library = Path(tmp) / "library"
            write_folder(library / "alpha", skill("Alpha."))
            write_folder(library / "beta", skill("Beta."))
            make_old(library)
            write_folder(library / "beta", {"notes.md": "mine\n"})

            def download(source, release, target):
                write_folder(target / "alpha", skill("Alpha, second."))
                write_folder(target / "beta", skill("Beta, second."))
                return set(), {"alpha": ["SKILL.md"], "beta": ["SKILL.md"]}

            fakes = {"latest_release": lambda source: "v1", "download_release": download}
            code, lines, err = self.run_main("--library", str(library), "--dry-run", "--edited-since", "2020-01-01",
                                             **fakes)
            self.assertEqual((code, err), (0, ""))
            self.assertEqual(lines[:6], ["dry run, nothing changed:", "v1 (was: none)", "new: 0", "updated: 1",
                                         "unchanged: 0", "edited by you, kept: 1: beta"])
            self.assertFalse((library / skill_update.STATE_NAME).exists())
            code, lines, err = self.run_main("--library", str(library), "--edited-since", "2020-01-01", **fakes)
            self.assertEqual((code, lines[2]), (0, "updated: 1"))
            code, lines, err = self.run_main("--library", str(library), **fakes)
            self.assertEqual((code, lines), (0, [f"up to date: v1, updated {datetime.date.today().isoformat()}"]))

    def test_errors_end_with_code_1(self):
        with tempfile.TemporaryDirectory() as tmp:
            code, lines, err = self.run_main("--library", str(Path(tmp) / "missing"))
            self.assertEqual((code, lines), (1, []))
            self.assertIn("does not exist", err)

            def no_network(source):
                raise OSError("no network")
            code, lines, err = self.run_main("--library", tmp, latest_release=no_network)
            self.assertEqual((code, lines), (1, []))
            self.assertIn("no network", err)
            self.assertEqual(os.listdir(tmp), [])


if __name__ == "__main__":
    unittest.main()
