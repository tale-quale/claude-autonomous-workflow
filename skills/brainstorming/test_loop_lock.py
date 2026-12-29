"""Tests of loop_lock.sh and loop_lock.py in a temporary folder, no network. Run: python test_loop_lock.py"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import loop_lock  # noqa: E402


def find_bash():
    """Git Bash on Windows: a plain `bash` there can be the one of WSL."""
    if os.name == "nt":
        for parent in Path(shutil.which("git")).resolve().parents:
            if (parent / "bin" / "bash.exe").is_file():
                return str(parent / "bin" / "bash.exe")
    return shutil.which("bash")


class Case(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name)
        self.project = self.temp / "my project"
        (self.project / ".git").mkdir(parents=True)
        self.lock = self.project / ".git" / "auto-loop.lock"
        self.lock.touch()

    def edit(self, path):
        return json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(path)}, "cwd": str(self.project)})


class PythonStep(Case):
    def run_hook(self, text):
        return subprocess.run([sys.executable, str(HERE / "loop_lock.py"), str(self.project)],
                              input=text.encode("utf-8"), capture_output=True)

    def test_a_file_inside_is_refused_and_outside_passes(self):
        for path in (self.project / "a.py", self.project / "ünï" / "b.py", "relative.py"):
            done = self.run_hook(self.edit(path))
            self.assertEqual(done.returncode, 2, path)
            self.assertIn(b"The auto-loop runs in this project (lock touched ", done.stderr)
        notebook = {"tool_name": "NotebookEdit", "tool_input": {"notebook_path": str(self.project / "n.ipynb")}}
        self.assertEqual(self.run_hook(json.dumps(notebook)).returncode, 2)
        for path in (self.temp / "memory.md", self.temp / "my project 2" / "a.py"):
            self.assertEqual(self.run_hook(self.edit(path)).returncode, 0, path)

    def test_a_shell_call_goes_through_the_git_check(self):
        for tool in ("Bash", "PowerShell"):
            for command, code in (("git commit -m x", 2), ("git status", 0)):
                call = {"tool_name": tool, "tool_input": {"command": command}}
                self.assertEqual(self.run_hook(json.dumps(call)).returncode, code, (tool, command))

    def test_unreadable_input_passes(self):
        for text in ("", "{not json", "[]", "{}"):
            self.assertEqual(self.run_hook(text).returncode, 0, text)

    def test_a_stale_lock_passes_and_is_deleted(self):
        old = time.time() - 60
        os.utime(self.lock, (old, old))
        self.assertEqual(self.run_hook(self.edit(self.project / "a.py")).returncode, 0)
        self.assertFalse(self.lock.exists())


class GitCheck(unittest.TestCase):
    def check(self, expected, *lines, powershell=(False, True)):
        for line in lines:
            for shell in powershell:
                self.assertEqual(loop_lock.changes_repo(line, shell), expected, (line, shell))

    def test_changing_commands_are_refused(self):
        for command in ("commit -m x", "add .", "push", "am x.patch", "branch -D x", "shortlog"):
            self.check(True, "git " + command, "git -C x " + command, "git -c a=b --no-pager " + command,
                       "git status && git " + command, "cd x; git " + command, "ls | git " + command,
                       "ls || git " + command, "(git " + command + ")", "git status\ngit " + command)

    def test_reading_commands_pass(self):
        for command in loop_lock.READING:
            self.check(False, "git " + command, "git -C x " + command + " -- a.py", "ls && git " + command)
        self.check(False, "git", "git --version")

    def test_git_that_is_not_a_command_passes(self):
        self.check(False, 'grep "git commit" docs/', 'echo "run git push later"', "python test.py",
                   "echo 'a; git push'", "echo git commit", "ls # then; git push", "")

    def test_a_block_and_the_call_operator_of_powershell(self):
        self.check(True, "git status; if ($?) { git commit -m x }", "& git push", powershell=(True,))
        self.check(True, 'ls "C:\\x\\"; git push', "Set-Content a @'\ndon't\n'@\ngit push", powershell=(True,))
        self.check(False, "Set-Content a @'\ngit push\n'@", powershell=(True,))

    def test_a_shell_word_before_the_command(self):
        self.check(True, "for r in a b; do git -C $r push; done", "if true; then git add .; fi",
                   "GIT_EDITOR=true git rebase x", powershell=(False,))

    def test_the_text_of_a_heredoc_is_not_a_command(self):
        self.check(False, "cat > a <<'EOF'\ngit push\nEOF", "cat <<EOF\ngit push\nEOF\nls", powershell=(False,))
        self.check(True, "cat > a <<'EOF'\ndon't\nEOF\ngit push", "cat > a <<EOF && git push\ndon't\nEOF",
                   "git commit -m \"$(cat <<'EOF'\nit's done\nEOF\n)\"", powershell=(False,))


class ShellStep(Case):
    def run_hook(self, folder=None, **extra):
        env = {k: v for k, v in os.environ.items() if k != "AUTO_LOOP_WORKER"}
        env["CLAUDE_PROJECT_DIR"] = str(folder or self.project)
        return subprocess.run([find_bash(), str(HERE / "loop_lock.sh")], env={**env, **extra},
                              input=self.edit(self.project / "a.py").encode("utf-8"), capture_output=True)

    def test_no_lock_passes(self):
        self.lock.unlink()
        self.assertEqual(self.run_hook().returncode, 0)

    def test_a_fresh_lock_refuses(self):
        done = self.run_hook()
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertIn(b"The auto-loop runs in this project", done.stderr)

    def test_a_session_of_the_loop_passes(self):
        self.assertEqual(self.run_hook(AUTO_LOOP_WORKER="1").returncode, 0)

    def test_a_subfolder_finds_the_lock(self):
        folder = self.project / "a" / "b"
        folder.mkdir(parents=True)
        self.assertEqual(self.run_hook(folder).returncode, 2)

    def test_a_git_file_passes(self):
        worktree = self.project / "worktree"
        worktree.mkdir()
        (worktree / ".git").write_text("gitdir: x")
        self.assertEqual(self.run_hook(worktree).returncode, 0)

    def test_a_folder_without_git_passes(self):
        self.assertEqual(self.run_hook(self.temp).returncode, 0)


if __name__ == "__main__":
    unittest.main()
