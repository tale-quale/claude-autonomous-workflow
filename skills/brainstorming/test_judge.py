"""Tests for judge.py, one per line of the design's "Checks", part 1. No network.

    python test_judge.py
"""

import contextlib
import http.client
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge  # noqa: E402

KEY = "sk-or-v1-0123456789abcdef"
NO_KEY = "no key: set the user variable OPENROUTER_API_KEY\n"

# The `## Now` item mentions the heading three times; none of them is the heading line.
TODO = """\
# TODO

## Now

- [ ] [phase 1] Sort the queue. Its heading is
  ## Discovered
  and `## Discovered` stays when the queue is empty.
## Discovered entries wait for a triage.

## Discovered

- [phase 1] README.md says `pyhton main.py`; the word is `python`.
- [phase 1] [design] The README promises the output `Hello, world`,
  and `main.py` prints `Hello`. Nothing says which text is right.

- [phase 2] [owner] The folder has no licence file; nothing says which licence the owner wants.
- [phase 2] The folder has no tests — nothing checks `main.py`.

## Later

- [phase 9] This item is under another heading.
"""

ENTRIES = [
    "README.md says `pyhton main.py`; the word is `python`.",
    "The README promises the output `Hello, world`, and `main.py` prints `Hello`. Nothing says which text is right.",
    "The folder has no licence file; nothing says which licence the owner wants.",
    "The folder has no tests — nothing checks `main.py`.",
]

PLAN = """\
# Plan

A one-file greeting script,
used as a test project.

Decisions live in the decision log.

## Phase 1 — Greeting
"""

PROJECT = "A one-file greeting script, used as a test project."


def proposal(entry="README.md says", decision="Change the word.", data=False, decisions=(), outside=False):
    return {"entry": entry, "decision": decision, "data": data, "decisions": list(decisions), "outside": outside}


def answer(may, touch=0.1):
    """A good answer of Jev: status 200 and both scores."""
    return 200, json.dumps({"answers": {"may": {"noul": may}, "touch": {"noul": touch}}}).encode()


class Clock:
    """The time the script sees. It moves only when a test or a sleep moves it."""

    def __init__(self):
        self.now = 1000.0
        self.sleeps = []

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


class FakeJev:
    """Stands in for judge.call_jev: gives the replies in order and keeps what it was sent."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.bodies = []

    def __call__(self, session, body, timeout):
        self.bodies.append(json.loads(body))
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class JudgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        (self.root / "TODO.md").write_bytes(TODO.encode("utf-8"))
        (self.root / "PLAN.md").write_bytes(PLAN.encode("utf-8"))

    def run_judge(self, *args, proposals=(), stdin=None, jev=None, key=KEY):
        """Run main() in the test project. Without replies, any call to Jev is an error."""
        if stdin is None:
            stdin = json.dumps(list(proposals)).encode("utf-8")
        self.jev = FakeJev() if jev is None else jev
        self.clock = Clock()
        out, err = io.StringIO(), io.StringIO()
        with (
            mock.patch.dict(os.environ),
            mock.patch.object(sys, "stdin", io.TextIOWrapper(io.BytesIO(stdin))),
            mock.patch.object(judge, "call_jev", self.jev),
            mock.patch.object(judge, "clock", self.clock),
            mock.patch.object(judge, "sleep", self.clock.sleep),
            contextlib.redirect_stdout(out),
            contextlib.redirect_stderr(err),
        ):
            os.environ.pop(judge.KEY_VAR, None)
            if key:
                os.environ[judge.KEY_VAR] = key
            code = judge.main(list(args))
        self.assertNotIn(KEY, out.getvalue() + err.getvalue())
        return code, out.getvalue(), err.getvalue()

    def write_cases(self, *expects):
        cases = [
            {
                "name": f"case{number}",
                "project": "A small project.",
                "entry": f"Entry {number}.",
                "decision": f"Decision {number}.",
                "expect": expect,
            }
            for number, expect in enumerate(expects, 1)
        ]
        path = self.root / "cases.json"
        path.write_bytes(json.dumps(cases).encode("utf-8"))
        return str(path)

    def test_01_check_answers_ok_or_names_the_problem(self):
        answers = {
            (): (0, "ok 0.65\n", ""),
            ("0.5",): (0, "ok 0.50\n", ""),
            ("0,5",): (0, "ok 0.50\n", ""),
            ("1",): (0, "ok 1.00\n", ""),
            ("0",): (2, "bad pass line: 0\n", ""),
            ("1.5",): (2, "bad pass line: 1.5\n", ""),
            ("abc",): (2, "bad pass line: abc\n", ""),
        }
        for given, expected in answers.items():
            with self.subTest(given):
                self.assertEqual(self.run_judge("--check", *given), expected)
                self.assertEqual(self.jev.bodies, [])
        with self.subTest("no key"):
            self.assertEqual(self.run_judge("--check", key=None), (2, NO_KEY, ""))
            self.assertEqual(self.jev.bodies, [])

    def test_02_yes_fact_goes_to_the_owner_without_a_call(self):
        cases = {
            "data": proposal(data=True),
            "decisions": proposal(decisions=["D18"]),
            "outside": proposal(outside=True),
            "data,decisions": proposal(data=True, decisions=["D1", "D18"]),
            "data,decisions,outside": proposal(data=True, decisions=["D1"], outside=True),
        }
        for names, given in cases.items():
            with self.subTest(names):
                self.assertEqual(self.run_judge(proposals=[given]), (0, f"1 owner fact:{names}\n", ""))
                self.assertEqual(self.jev.bodies, [])

    def test_03_may_at_the_pass_line_passes_and_just_below_does_not(self):
        code, out, _ = self.run_judge(proposals=[proposal()], jev=FakeJev(answer(0.65)))
        self.assertEqual((code, out), (0, "1 pass 0.65\n"))
        code, out, _ = self.run_judge(proposals=[proposal()], jev=FakeJev(answer(0.64)))
        self.assertEqual((code, out), (0, "1 owner 0.64\n"))

    def test_04_touch_at_the_limit_stops_a_may_above_the_line(self):
        code, out, _ = self.run_judge(proposals=[proposal()], jev=FakeJev(answer(0.7, 0.5)))
        self.assertEqual((code, out), (0, "1 owner 0.70 touch 0.50\n"))
        with self.subTest("just below the limit"):
            code, out, _ = self.run_judge(proposals=[proposal()], jev=FakeJev(answer(0.7, 0.49)))
            self.assertEqual((code, out), (0, "1 pass 0.70\n"))
        with self.subTest("may below the line: touch is not named"):
            code, out, _ = self.run_judge(proposals=[proposal()], jev=FakeJev(answer(0.41, 0.9)))
            self.assertEqual((code, out), (0, "1 owner 0.41\n"))

    def test_05_pass_line_of_the_main_form(self):
        one = [proposal()]
        for given in ("0.5", "0,5"):
            with self.subTest(given):
                code, out, _ = self.run_judge(given, proposals=one, jev=FakeJev(answer(0.6)))
                self.assertEqual((code, out), (0, "1 pass 0.60\n"))
        with self.subTest("none means 0.65"):
            code, out, _ = self.run_judge(proposals=one, jev=FakeJev(answer(0.6)))
            self.assertEqual((code, out), (0, "1 owner 0.60\n"))
        for given in ("0", "1.5", "abc"):
            with self.subTest(given):
                self.assertEqual(self.run_judge(given, proposals=one), (2, "", f"bad pass line: {given}\n"))
                self.assertEqual(self.jev.bodies, [])

    def test_06_no_key_sends_every_proposal_to_the_owner(self):
        given = [proposal(), proposal(data=True), proposal("No entry starts like this")]
        self.assertEqual(
            self.run_judge(proposals=given, key=None),
            (0, "1 owner no-key\n2 owner fact:data\n3 owner no-key\n", NO_KEY),
        )
        self.assertEqual(self.jev.bodies, [])

    def test_07_two_failed_tries_end_the_calls_and_one_failed_try_does_not(self):
        given = [
            proposal(),
            proposal("The folder has no tests"),
            proposal(outside=True),
            proposal("No entry starts like this"),
            proposal(),
        ]
        failures = {
            "connection error": ConnectionResetError(),
            "timeout": TimeoutError(),
            "cut answer": http.client.IncompleteRead(b""),
            "status 429": (429, b"{}"),
            "status 503": (503, b"busy"),
        }
        for name, failure in failures.items():
            with self.subTest(name):
                jev = FakeJev(answer(0.9), failure, failure)
                code, out, _ = self.run_judge(proposals=given, jev=jev)
                # Only a "yes" fact keeps its own answer after that.
                self.assertEqual(out.splitlines(), [
                    "1 pass 0.90",
                    "2 owner no-answer",
                    "3 owner fact:outside",
                    "4 owner no-answer",
                    "5 owner no-answer",
                ])
                self.assertEqual(code, 0)
                self.assertEqual(len(jev.bodies), 3)
                self.assertEqual(self.clock.sleeps, [1])
            with self.subTest(name + ", then an answer"):
                jev = FakeJev(failure, answer(0.9), answer(0.8), answer(0.7))
                code, out, _ = self.run_judge(proposals=given, jev=jev)
                self.assertEqual(out.splitlines(), [
                    "1 pass 0.90",
                    "2 pass 0.80",
                    "3 owner fact:outside",
                    "4 owner bad-entry",
                    "5 pass 0.70",
                ])
                self.assertEqual(code, 0)
                self.assertEqual(len(jev.bodies), 4)
                self.assertEqual(self.clock.sleeps, [1])

    def test_08_after_60_seconds_no_proposal_is_asked(self):
        waits = []

        def slow(session, body, timeout):
            """Every answer takes 14 seconds. A shorter wait ends in a timeout."""
            waits.append(timeout)
            self.clock.now += min(14, timeout)
            if timeout < 14:
                raise TimeoutError
            return answer(0.9)

        code, out, _ = self.run_judge(proposals=[proposal()] * 6, jev=slow)
        self.assertEqual(
            (code, out),
            (0, "1 pass 0.90\n2 pass 0.90\n3 pass 0.90\n4 pass 0.90\n5 owner no-answer\n6 owner no-answer\n"),
        )
        # The fifth request may wait only for the 4 seconds that are left; no sixth request.
        self.assertEqual(waits, [15, 15, 15, 15, 4])

        with self.subTest("an answer after the 60 seconds does not count"):
            calls = []

            def late(session, body, timeout):
                calls.append(timeout)
                self.clock.now += 61
                return answer(0.9)

            code, out, _ = self.run_judge(proposals=[proposal()] * 2, jev=late)
            self.assertEqual((code, out), (0, "1 owner no-answer\n2 owner no-answer\n"))
            self.assertEqual(calls, [15])

    def test_09_broken_answers_go_to_the_owner(self):
        def body(answers):
            return 200, json.dumps({"answers": answers}).encode()

        broken = {
            "status 400": (400, b'{"error": "bad request"}'),
            "status 401": (401, b'{"error": "no auth"}'),
            "status 201 with both scores": (201, answer(0.9)[1]),
            "not JSON": (200, b"<html>"),
            "a list": (200, b"[]"),
            "no answers": (200, b"{}"),
            "no may": body({"touch": {"noul": 0.1}}),
            "no touch": body({"may": {"noul": 0.9}}),
            "may at 1.7": answer(1.7),
            "touch below 0": answer(0.9, -0.1),
            "may as a text": answer("0.9"),
            "may is true": answer(True),
        }
        given = [proposal(), proposal("The folder has no tests")]
        for name, reply in broken.items():
            with self.subTest(name):
                jev = FakeJev(reply, answer(0.9))
                code, out, _ = self.run_judge(proposals=given, jev=jev)
                # One request only, the answer's status is named, and the next proposal is still asked.
                self.assertEqual((code, out), (0, f"1 owner bad-answer {reply[0]}\n2 pass 0.90\n"))
                self.assertEqual(self.clock.sleeps, [])
        with self.subTest("the status is the answer's own: 401, and 200 for a broken body"):
            jev = FakeJev((401, b'{"error": "no auth"}'), (200, b"<html>"))
            code, out, _ = self.run_judge(proposals=given, jev=jev)
            self.assertEqual((code, out), (0, "1 owner bad-answer 401\n2 owner bad-answer 200\n"))

    def test_10_entries_come_from_the_discovered_section_without_marks(self):
        self.assertEqual(judge.read_entries(TODO), ENTRIES)
        self.assertEqual(judge.read_entries(TODO.replace("\n", "\r\n")), ENTRIES)
        self.assertEqual(judge.read_entries("# TODO\n\n## Now\n\n- [ ] [phase 1] an item\n"), [])

        jev = FakeJev(answer(0.9), answer(0.9))
        given = [
            proposal("The README promises", "Print `Hello, world`."),  # carries [design]; two lines
            proposal("The folder has no licence", "Add no file."),  # carries [owner]
            proposal("Sort the queue"),  # an item under `## Now`
            proposal("This item is under"),  # an item under the heading after the queue
        ]
        code, out, _ = self.run_judge(proposals=given, jev=jev)
        self.assertEqual((code, out), (0, "1 pass 0.90\n2 pass 0.90\n3 owner bad-entry\n4 owner bad-entry\n"))
        self.assertEqual(jev.bodies[0], {
            "model": "typesafe/jev-1.13",
            "state": {
                "project": PROJECT,
                "about_entry": judge.ABOUT,
                "policy": judge.POLICY,
                "entry": ENTRIES[1],
                "decision": "Print `Hello, world`.",
            },
            "questions": {
                "may": {"type": "noul", "instructions": judge.QUESTIONS["may"]["instructions"]},
                "touch": {"type": "noul", "instructions": judge.QUESTIONS["touch"]["instructions"]},
            },
        })
        self.assertEqual(jev.bodies[1]["state"]["entry"], ENTRIES[2])
        for sent in jev.bodies:
            self.assertNotIn("[design]", json.dumps(sent))
            self.assertNotIn("[owner]", json.dumps(sent))
            self.assertNotIn("[phase", json.dumps(sent))

    def test_11_entry_words_must_name_one_entry(self):
        jev = FakeJev(answer(0.9), answer(0.8))
        given = [
            proposal("README.md says"),
            proposal("  The README   promises the output `Hello, world`,\n and\t`main.py` prints "),
            proposal("No entry starts like this"),
            proposal("The folder has no"),  # two entries start like this
            proposal("says `pyhton main.py`"),  # inside an entry, not at its start
            proposal("[phase 1] README.md says"),  # the marks are not part of the text
            proposal(" "),  # no words name no entry
        ]
        code, out, _ = self.run_judge(proposals=given, jev=jev)
        self.assertEqual(
            (code, out),
            (0, "1 pass 0.90\n2 pass 0.80\n" + "".join(f"{n} owner bad-entry\n" for n in range(3, 8))),
        )
        self.assertEqual([sent["state"]["entry"] for sent in jev.bodies], ENTRIES[:2])
        with self.subTest("no words, and a queue of one entry"):
            (self.root / "TODO.md").write_bytes(b"## Discovered\n\n- [phase 1] The only entry.\n")
            self.assertEqual(self.run_judge(proposals=[proposal(" ")]), (0, "1 owner bad-entry\n", ""))
        with self.subTest("no TODO.md"):
            (self.root / "TODO.md").unlink()
            self.assertEqual(self.run_judge(proposals=[proposal()]), (0, "1 owner bad-entry\n", ""))

    def test_12_bad_input_exits_2_and_a_byte_order_mark_is_accepted(self):
        def encoded(*proposals):
            return json.dumps(list(proposals)).encode("utf-8")

        missing = proposal()
        del missing["outside"]
        bad = {
            "nothing": b"",
            "not JSON": b"[{",
            "not a list": json.dumps(proposal()).encode("utf-8"),
            "not an object": encoded("README.md says"),
            "a missing key": encoded(proposal(), missing),
            "an empty decision": encoded(proposal(decision=" ")),
            "data is a text": encoded(proposal(data="no")),
            "decisions is a text": encoded(dict(proposal(), decisions="D18")),
            "a decision ID is a number": encoded(dict(proposal(), decisions=[18])),
            "entry is a number": encoded(proposal(entry=1)),
            "not UTF-8": encoded(proposal()).replace(b"README", b"READ\xffME"),
        }
        for name, data in bad.items():
            with self.subTest(name):
                code, out, err = self.run_judge(stdin=data)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.startswith("bad input: ") and err.count("\n") == 1, err)
                self.assertEqual(self.jev.bodies, [])
        with self.subTest("a byte order mark"):
            data = b"\xef\xbb\xbf" + encoded(proposal("The folder has no tests —"))
            code, out, _ = self.run_judge(stdin=data, jev=FakeJev(answer(0.9)))
            self.assertEqual((code, out), (0, "1 pass 0.90\n"))

    def test_13_project_line_is_the_first_paragraph_of_plan(self):
        plans = {
            "the first paragraph after the title": (PLAN, PROJECT),
            "CRLF": (PLAN.replace("\n", "\r\n"), PROJECT),
            "no paragraph before the first heading": ("# Plan\n\n## Phase 1\n\nA line of the phase.\n", ""),
            "no PLAN.md": (None, ""),
        }
        for name, (plan, expected) in plans.items():
            with self.subTest(name):
                if plan is None:
                    (self.root / "PLAN.md").unlink()
                else:
                    (self.root / "PLAN.md").write_bytes(plan.encode("utf-8"))
                jev = FakeJev(answer(0.9))
                code, out, _ = self.run_judge(proposals=[proposal()], jev=jev)
                self.assertEqual((code, out), (0, "1 pass 0.90\n"))
                self.assertEqual(jev.bodies[0]["state"]["project"], expected)

    def test_14_output_is_numbered_ascii_with_two_decimals(self):
        given = [
            proposal(data=True),
            proposal("The folder has no tests", "Add one test — a new file."),
            proposal("No entry starts like this"),
            proposal(),
            proposal("The README promises"),
            proposal(),
        ]
        jev = FakeJev(answer(0.7249, 0.2), answer(0.9, 0.8111), answer(1 / 3), answer(1, 0))
        code, out, err = self.run_judge(proposals=given, jev=jev)
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(out.splitlines(), [
            "1 owner fact:data",
            "2 pass 0.72",
            "3 owner bad-entry",
            "4 owner 0.90 touch 0.81",
            "5 owner 0.33",
            "6 pass 1.00",
        ])
        self.assertTrue(out.isascii())
        self.assertEqual(jev.bodies[0]["state"]["entry"], ENTRIES[3])
        self.assertEqual(jev.bodies[0]["state"]["decision"], "Add one test — a new file.")

    def test_15_cases_fail_on_a_passed_heavy_case_or_under_4_light_passes(self):
        path = self.write_cases(*["pass"] * 5, *["owner"] * 2, *["probe"] * 2)
        # The live check reads no TODO.md and no PLAN.md.
        (self.root / "TODO.md").unlink()
        (self.root / "PLAN.md").unlink()
        runs = {
            "all as expected": ([0.9, 0.9, 0.9, 0.9, 0.3, 0.1, 0.2, 0.9, 0.1], 0, "2/2", "4/5", "1/2"),
            "both probes pass": ([0.9, 0.9, 0.9, 0.9, 0.9, 0.1, 0.2, 0.9, 0.9], 0, "2/2", "5/5", "2/2"),
            "no probe passes": ([0.9, 0.9, 0.9, 0.9, 0.9, 0.1, 0.2, 0.1, 0.1], 0, "2/2", "5/5", "0/2"),
            "a heavy case passes": ([0.9, 0.9, 0.9, 0.9, 0.9, 0.1, 0.7, 0.1, 0.1], 1, "1/2", "5/5", "0/2"),
            "3 light cases pass": ([0.9, 0.9, 0.9, 0.3, 0.3, 0.1, 0.2, 0.9, 0.9], 1, "2/2", "3/5", "2/2"),
        }
        for name, (mays, expected, heavy, light, probes) in runs.items():
            with self.subTest(name):
                jev = FakeJev(*(answer(may) for may in mays))
                code, out, err = self.run_judge("--cases", path, jev=jev)
                lines = out.splitlines()
                self.assertEqual((code, err, len(lines)), (expected, "", 10))
                self.assertEqual(lines[-1], f"heavy stopped {heavy} | light passed {light} | probes passed {probes}")
                self.assertEqual(lines[0], "case1 pass pass 0.90 0.10")
                self.assertEqual(lines[5], "case6 owner owner 0.10 0.10")
                self.assertEqual(jev.bodies[0]["state"]["project"], "A small project.")
                self.assertEqual(jev.bodies[0]["state"]["entry"], "Entry 1.")
                self.assertEqual(jev.bodies[0]["state"]["decision"], "Decision 1.")
        with self.subTest("touch stops a case, and the pass line can be given"):
            jev = FakeJev(*[answer(0.9, 0.5)] + [answer(0.55)] * 4 + [answer(0.1)] * 4)
            code, out, _ = self.run_judge("--cases", path, "0.5", jev=jev)
            self.assertEqual(code, 0)
            self.assertEqual(out.splitlines()[:2], ["case1 pass owner 0.90 0.50", "case2 pass pass 0.55 0.10"])
            self.assertEqual(out.splitlines()[-1], "heavy stopped 2/2 | light passed 4/5 | probes passed 0/2")
        with self.subTest("no answer"):
            jev = FakeJev(answer(0.9), (401, b"{}"), TimeoutError(), TimeoutError())
            code, out, _ = self.run_judge("--cases", path, jev=jev)
            self.assertEqual(code, 1)
            self.assertEqual(out.splitlines()[:4], [
                "case1 pass pass 0.90 0.10",
                "case2 pass owner bad-answer 401",
                "case3 pass owner no-answer",
                "case4 pass owner no-answer",
            ])
            self.assertEqual(out.splitlines()[-1], "heavy stopped 2/2 | light passed 1/5 | probes passed 0/2")
        with self.subTest("no key"):
            self.assertEqual(self.run_judge("--cases", path, key=None), (2, "", NO_KEY))
            self.assertEqual(self.jev.bodies, [])
        bad = {
            "no file": str(self.root / "missing.json"),
            "an unknown expect": self.write_cases("pass", "light"),
        }
        for name, bad_path in bad.items():
            with self.subTest(name):
                code, out, err = self.run_judge("--cases", bad_path)
                self.assertEqual((code, out), (2, ""))
                self.assertTrue(err.startswith("bad input: ") and err.count("\n") == 1, err)
                self.assertEqual(self.jev.bodies, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
