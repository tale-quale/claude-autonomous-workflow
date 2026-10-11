"""Tests for link.ps1, one per case in docs/epics/workflow-repo.md, "Testing".

    python test_link.py

Each case builds a small repo and a config folder in a scratch directory and runs
link.ps1 with CLAUDE_CONFIG_DIR pointing at that folder. The real ~/.claude is
never touched.
"""

import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = ("autonomous-development", "brainstorming", "find-skill", "genre-research")


def make_repo(path):
    """A minimal repo: link.ps1, a CLAUDE.md and every SKILL.md file."""
    (path / "skills").mkdir(parents=True)
    shutil.copy(HERE / "link.ps1", path / "link.ps1")
    (path / "CLAUDE.md").write_bytes(b"# Rules\n")
    for name in SKILLS:
        (path / "skills" / name).mkdir()
        (path / "skills" / name / "SKILL.md").write_bytes(f"---\nname: {name}\n---\n".encode())
    return path


def files(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def same_path(a, b):
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


class LinkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(os.path.realpath(tmp.name))
        self.config = self.root / "config"
        self.config.mkdir()

    def run_link(self, repo):
        result = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(repo / "link.ps1")],
            env=dict(os.environ, CLAUDE_CONFIG_DIR=str(self.config)),
            capture_output=True,
            text=True,
        )
        return result.returncode, result.stdout + result.stderr

    def snapshot(self):
        """The import file's bytes and time, and the identity of each link."""
        rules = self.config / "CLAUDE.md"
        state = [rules.read_bytes(), rules.stat().st_mtime_ns]
        for name in SKILLS:
            link = os.lstat(self.config / "skills" / name)
            state += [link.st_ino, link.st_mtime_ns]
        return state

    def assertPointsAt(self, repo):
        expected = f"@{(repo / 'CLAUDE.md').as_posix()}\n".encode()
        self.assertEqual((self.config / "CLAUDE.md").read_bytes(), expected)
        for name in SKILLS:
            link = self.config / "skills" / name
            self.assertTrue(os.path.isjunction(link), link)
            self.assertTrue(same_path(link, repo / "skills" / name), link)
            self.assertEqual((link / "SKILL.md").read_bytes(), (repo / "skills" / name / "SKILL.md").read_bytes())

    def test_1_empty_config_gets_import_line_and_junctions(self):
        repo = make_repo(self.root / "repo")
        code, out = self.run_link(repo)
        self.assertEqual(code, 0, out)
        self.assertPointsAt(repo)
        self.assertEqual(out.count("created"), 1 + len(SKILLS), out)

    def test_2_second_run_changes_nothing(self):
        repo = make_repo(self.root / "repo")
        self.assertEqual(self.run_link(repo)[0], 0)
        before = self.snapshot()
        code, out = self.run_link(repo)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("unchanged"), 1 + len(SKILLS), out)
        self.assertEqual(self.snapshot(), before)

    def test_3_moved_repo_moves_all_pointers(self):
        old = make_repo(self.root / "repoA")
        self.assertEqual(self.run_link(old)[0], 0)
        old_files = files(old)
        new = self.root / "repoB"
        shutil.copytree(old, new)
        code, out = self.run_link(new)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("updated"), 1 + len(SKILLS), out)
        self.assertPointsAt(new)
        self.assertEqual(files(old), old_files)

    def test_4_broken_links_get_replaced(self):
        old = make_repo(self.root / "repoA")
        self.assertEqual(self.run_link(old)[0], 0)
        new = old.rename(self.root / "repoB")
        self.assertFalse((self.config / "skills" / "brainstorming" / "SKILL.md").exists())
        code, out = self.run_link(new)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.count("updated"), 1 + len(SKILLS), out)
        self.assertPointsAt(new)

    def test_5_real_rules_text_is_refused(self):
        repo = make_repo(self.root / "repo")
        rules = self.config / "CLAUDE.md"
        rules.write_bytes(b"# My rules\n\nKeep this.\n")
        code, out = self.run_link(repo)
        self.assertEqual(code, 1, out)
        self.assertIn("changed nothing", out)
        self.assertEqual(rules.read_bytes(), b"# My rules\n\nKeep this.\n")
        self.assertFalse((self.config / "skills").exists())

    def test_6_real_skill_folder_is_refused(self):
        repo = make_repo(self.root / "repo")
        real = self.config / "skills" / "brainstorming"
        real.mkdir(parents=True)
        (real / "SKILL.md").write_bytes(b"real\n")
        code, out = self.run_link(repo)
        self.assertEqual(code, 1, out)
        self.assertIn("changed nothing", out)
        self.assertEqual(sorted(os.listdir(self.config)), ["skills"])
        self.assertEqual(sorted(os.listdir(self.config / "skills")), ["brainstorming"])
        self.assertFalse(os.path.isjunction(real))
        self.assertEqual((real / "SKILL.md").read_bytes(), b"real\n")


if __name__ == "__main__":
    unittest.main(verbosity=2)
