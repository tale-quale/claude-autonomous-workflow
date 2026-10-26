"""Tests for context_line.py, one per case in the design's "Testing" section.

    python test_context_line.py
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
import context_line  # noqa: E402

SCRIPT = Path(__file__).with_name("context_line.py")
SESSION = "0b8d1c52-3f7e-4c1a-9d2e-5a6b7c8d9e0f"
GOAL_ARGS = (
    "Follow the autonomous-development skill: build the next open item of "
    "TODO.md ## Now until its acceptance criteria pass and verification is green, "
    "then stop. The goal is equally met when the response ends with the literal "
    "line AWAITING USER DECISION or the literal line PART DONE. End with a report "
    "of what changed, the evidence, and any new ## Discovered entries with their phase."
)

# Both messages from docs/epics/one-item-sessions.md, "The safety stop", word for word.
FIRST = """\
Context line: this session's context is about {N} tokens, past the line of {LINE}.
Finish the step you are on. Then work toward the next point where the item's own
tests, those its "Done when" names, pass. Never commit failing tests to make a stop.
At that point:
- If the item's acceptance criteria pass, close it as usual.
- Otherwise: 1. Commit the work. 2. Write this item's section of HANDOVER.md in the
  project root, at most one page: the heading "## " and the item's bold title word for
  word (without one: its first line without the box); the line "Part N of this item.
  Code at commit <the hash of step 1>.", where N is one more than the section's part,
  or 1; then Done, Left, Choices made in the code, Tests, and Read first: for each part
  to read, the file, the function or section, and its lines at that commit.
  3. Commit HANDOVER.md. 4. Report the part number, what is done and what is left.
  End with the line "Next: /clear, then the /goal line." and then the line PART DONE."""

REMINDER = """\
Context line: about {N} tokens now. At the next point where the item's own tests
pass, make the stop that the first Context line message describes."""


def user(content, **extra):
    """A main-agent user line; content is a string or a list of blocks."""
    return {"type": "user", "isSidechain": False, "message": {"role": "user", "content": content}, **extra}


def reply(size, model="claude-opus-5-5", usage=True, **extra):
    """A main-agent assistant line whose three input numbers add up to size."""
    message = {"model": model, "role": "assistant", "content": [{"type": "text", "text": "ok"}]}
    if usage:
        message["usage"] = {
            "input_tokens": 3,
            "cache_creation_input_tokens": 1000,
            "cache_read_input_tokens": size - 1003,
            "output_tokens": 777,  # not part of the context
        }
    return {"type": "assistant", "isSidechain": False, "message": message, **extra}


def tool_result(text="ok"):
    return user([{"type": "tool_result", "tool_use_id": "toolu_1", "content": text}])


PASTED_GOAL = user('<pasted_content id="a1b2">\n/goal ' + GOAL_ARGS + '\n</pasted_content id="a1b2">')
CLEAR = [
    user(
        "<local-command-caveat>The command below was run directly in Claude Code, not sent "
        "to you as a request, and its output goes straight to the user.</local-command-caveat>",
        isMeta=True,
    ),
    user("<command-name>/clear</command-name>\n<command-message>clear</command-message>\n<command-args></command-args>"),
    {"type": "system", "subtype": "local_command", "content": "<local-command-stdout></local-command-stdout>"},
]


class ContextLineTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / f"{SESSION}.jsonl"
        self.markers = self.root / "goal-context-line"
        for patcher in (
            mock.patch("tempfile.tempdir", str(self.root)),
            mock.patch.dict(os.environ, {"GOAL_CONTEXT_LINE": ""}),
        ):
            patcher.start()
            self.addCleanup(patcher.stop)

    def write_log(self, *entries, tail=b""):
        lines = [json.dumps(entry).encode("utf-8") + b"\n" for entry in entries]
        self.log.write_bytes(b"".join(lines) + tail)

    def goal_log(self, size, *after):
        """A by-hand /goal session: /clear, the pasted /goal line, a first step, then a reply of size."""
        self.write_log(*CLEAR, PASTED_GOAL, reply(22_500), tool_result(), reply(size), *after)

    def hook(self, **extra):
        return {
            "session_id": SESSION,
            "transcript_path": str(self.log),
            "cwd": str(self.root),
            "hook_event_name": "PostToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "git status"},
            "tool_response": {"stdout": ""},
            "tool_use_id": "toolu_1",
            **extra,
        }

    def run_main(self, raw):
        """Run main() with raw bytes on stdin; return its exit code and what it printed."""
        stdin = mock.Mock()
        stdin.buffer = io.BytesIO(raw)
        out = io.StringIO()
        with mock.patch.object(sys, "stdin", stdin), contextlib.redirect_stdout(out):
            code = context_line.main()
        return code, out.getvalue()

    def said(self, **extra):
        """What the hook adds for one tool call: the additionalContext text, or None."""
        code, out = self.run_main(json.dumps(self.hook(**extra)).encode("utf-8"))
        self.assertEqual(code, 0)
        if not out:
            return None
        output = json.loads(out)["hookSpecificOutput"]
        self.assertEqual(output["hookEventName"], "PostToolUse")
        return output["additionalContext"]

    def marker(self):
        path = self.markers / SESSION
        return path.read_text(encoding="ascii") if path.exists() else None

    def test_01_below_the_line_prints_nothing(self):
        self.goal_log(99_999)
        self.assertIsNone(self.said())
        self.assertIsNone(self.marker())

    def test_02_at_the_line_the_first_message_once(self):
        self.goal_log(100_000)
        self.assertEqual(self.said(), FIRST.format(N="100,000", LINE="100,000"))
        self.assertEqual(self.marker(), "100000")
        self.goal_log(110_000)
        self.assertIsNone(self.said())
        self.assertEqual(self.marker(), "100000")

    def test_03_the_reminder_after_25000_more(self):
        self.goal_log(103_452)
        self.assertEqual(self.said(), FIRST.format(N="103,452", LINE="100,000"))
        self.goal_log(128_451)
        self.assertIsNone(self.said())
        self.goal_log(128_452)
        self.assertEqual(self.said(), REMINDER.format(N="128,452"))
        self.assertEqual(self.marker(), "128452")
        self.goal_log(153_451)
        self.assertIsNone(self.said())
        self.goal_log(160_000)
        self.assertEqual(self.said(), REMINDER.format(N="160,000"))

    def test_04_a_second_call_at_the_same_size_prints_nothing(self):
        self.goal_log(120_000)
        self.assertIsNotNone(self.said())
        self.assertIsNone(self.said())
        self.goal_log(145_000)
        self.assertEqual(self.said(), REMINDER.format(N="145,000"))
        self.assertIsNone(self.said())
        self.assertEqual(self.marker(), "145000")

    def test_05_a_helpers_call_prints_nothing(self):
        self.goal_log(150_000)
        self.assertIsNone(self.said(agent_id="a1b2c3d4", agent_type="Explore"))
        self.assertIsNone(self.marker())
        self.assertIsNotNone(self.said())

    def test_06_a_first_prompt_that_is_not_the_goal_line_prints_nothing(self):
        brainstorming = user(
            "<command-message>brainstorming</command-message>\n<command-name>/brainstorming</command-name>\n"
            "<command-args>the next phase</command-args>"
        )
        later_goal = user("Then run /goal " + GOAL_ARGS)
        for first in (brainstorming, user("Fix the failing test in judge.py.")):
            self.write_log(*CLEAR, first, reply(22_500), later_goal, reply(150_000))
            self.assertIsNone(self.said())
            self.assertIsNone(self.marker())

    def test_07_the_goal_line_after_clear_or_as_a_command_speaks(self):
        command = user(
            "<command-name>/goal</command-name>\n<command-message>goal</command-message>\n"
            f"<command-args>{GOAL_ARGS}</command-args>"
        )
        stop_hook = user(f'A session-scoped Stop hook is now active with condition: "{GOAL_ARGS}".', isMeta=True)
        typed = user([{"type": "text", "text": "/goal " + GOAL_ARGS}])
        heads = ([PASTED_GOAL], [*CLEAR, PASTED_GOAL], [command, stop_hook], [*CLEAR, typed])
        for case, head in enumerate(heads):
            with self.subTest(case=case):
                (self.markers / SESSION).unlink(missing_ok=True)
                self.write_log(*head, reply(22_500), tool_result(), reply(150_000))
                self.assertEqual(self.said(), FIRST.format(N="150,000", LINE="100,000"))

    def test_08_a_meta_line_with_the_goal_line_does_not_count(self):
        skill = user(
            "<command-message>autonomous-development</command-message>\n"
            "<command-name>/autonomous-development</command-name>"
        )
        body = user("Base directory for this skill: ...\n```\n/goal " + GOAL_ARGS + "\n```", isMeta=True)
        self.write_log(*CLEAR, skill, body, reply(22_500), reply(150_000))
        self.assertIsNone(self.said())

    def test_09_helper_lines_are_skipped(self):
        self.goal_log(50_000, reply(150_000, isSidechain=True))
        self.assertIsNone(self.said())
        self.goal_log(150_000, reply(10_000, isSidechain=True), tool_result())
        self.assertEqual(self.said(), FIRST.format(N="150,000", LINE="100,000"))

    def test_10_synthetic_lines_are_skipped(self):
        self.goal_log(50_000, reply(200_000, model="<synthetic>"))
        self.assertIsNone(self.said())
        self.goal_log(150_000, reply(1003, model="<synthetic>"))
        self.assertEqual(self.said(), FIRST.format(N="150,000", LINE="100,000"))

    def test_11_lines_without_usage_are_skipped(self):
        no_inputs = reply(0)
        no_inputs["message"]["usage"] = {"output_tokens": 5}
        self.goal_log(150_000, reply(0, usage=False), no_inputs, tool_result())
        self.assertEqual(self.said(), FIRST.format(N="150,000", LINE="100,000"))
        self.write_log(PASTED_GOAL, reply(0, usage=False))
        (self.markers / SESSION).unlink()
        self.assertIsNone(self.said())

    def test_12_no_log_prints_nothing_and_exits_0(self):
        self.assertIsNone(self.said())
        self.assertIsNone(self.said(transcript_path=None))
        self.assertEqual(self.run_main(b""), (0, ""))
        self.assertEqual(self.run_main(b"[1, 2]"), (0, ""))

    def test_13_a_broken_line_prints_nothing_and_exits_0(self):
        cut = json.dumps(reply(150_000)).encode("utf-8")[:-40]
        self.write_log(*CLEAR, PASTED_GOAL, tail=cut)
        self.assertIsNone(self.said())
        self.assertEqual(self.run_main(b'{"session_id": "x", "transcript_'), (0, ""))
        not_utf8 = b'{"type": "assistant", "message": "\xff\xfe"}\n'
        self.write_log(*CLEAR, PASTED_GOAL, reply(22_500), tail=b"not json\n" + not_utf8 + cut)
        self.assertIsNone(self.said())
        self.assertIsNone(self.marker())

    def test_14_goal_context_line_sets_the_line(self):
        with mock.patch.dict(os.environ, {"GOAL_CONTEXT_LINE": "50000"}):
            self.goal_log(49_999)
            self.assertIsNone(self.said())
            self.goal_log(50_000)
            self.assertEqual(self.said(), FIRST.format(N="50,000", LINE="50,000"))
            self.goal_log(75_000)
            self.assertEqual(self.said(), REMINDER.format(N="75,000"))
        for value in ("", "abc", "0", "-5", "50,000"):
            with mock.patch.dict(os.environ, {"GOAL_CONTEXT_LINE": value}):
                self.assertEqual(context_line.line(), 100_000, value)

    def test_15_the_size_comes_from_the_last_256_kb(self):
        big = tool_result("x" * 300_000)
        self.write_log(*CLEAR, PASTED_GOAL, reply(22_500), big, reply(150_000), tool_result())
        self.assertGreater(self.log.stat().st_size, context_line.TAIL)
        self.assertEqual(self.said(), FIRST.format(N="150,000", LINE="100,000"))
        (self.markers / SESSION).unlink()
        self.write_log(*CLEAR, PASTED_GOAL, reply(150_000), big)
        self.assertIsNone(self.said())

    def test_16_a_session_id_that_is_no_plain_id_prints_nothing(self):
        self.goal_log(150_000)
        for session in ("", "../outside", "a/b", "c:", 42):
            self.assertIsNone(self.said(session_id=session), session)
        self.assertEqual(sorted(os.listdir(self.root)), [self.log.name])

    def test_17_of_two_parallel_first_calls_one_speaks(self):
        self.goal_log(150_000)
        real = context_line.goal_session

        def other_call_speaks(path):  # the parallel call writes the marker while this one reads the log
            self.markers.mkdir()
            (self.markers / SESSION).write_text("150000", encoding="ascii")
            return real(path)

        with mock.patch.object(context_line, "goal_session", other_call_speaks):
            self.assertIsNone(self.said())
        self.assertEqual(self.marker(), "150000")

    def test_18_the_marker_folder_is_in_the_system_temp_folder(self):
        self.assertEqual(context_line.marker_dir(), os.path.join(str(self.root), "goal-context-line"))

    def test_19_the_script_through_python(self):
        self.goal_log(150_000)
        env = {**os.environ, "TMPDIR": str(self.root), "TEMP": str(self.root), "TMP": str(self.root)}
        env.pop("GOAL_CONTEXT_LINE")
        for hook, expected in ((self.hook(), FIRST.format(N="150,000", LINE="100,000")), (self.hook(transcript_path=str(self.root / "none.jsonl")), None)):
            done = subprocess.run(
                [sys.executable, str(SCRIPT)], input=json.dumps(hook).encode("utf-8"), capture_output=True, env=env, timeout=60
            )
            self.assertEqual((done.returncode, done.stderr), (0, b""))
            said = json.loads(done.stdout)["hookSpecificOutput"]["additionalContext"] if done.stdout else None
            self.assertEqual(said, expected)
        self.assertEqual(self.marker(), "150000")


if __name__ == "__main__":
    unittest.main(verbosity=2)
