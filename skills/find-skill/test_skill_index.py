"""Tests for skill_index.py, one per case in docs/epics/skill-finder.md and
docs/epics/skill-finder-nested.md, "Testing".

    python test_skill_index.py

Each case builds a small library in a temporary folder. The real library is never
touched, and the model call is replaced: no test calls a model.
"""

import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import skill_index  # noqa: E402

OLD = 1_000_000_000  # 2001, a date older than any file the tests write


def add_skill(library, name, description):
    folder = library / name
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n---\n\nBody.\n")
    return folder


def keywords(prefix, count=20):
    return tuple(f"{prefix}{number}" for number in range(count))


def answer_line(name, words):
    return f"{name}: {', '.join(words)}"


class LibraryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.library = self.root / "library"
        add_skill(self.library, "alpha", "Alpha things.")
        add_skill(self.library, "beta", "Beta things.")

    @property
    def index(self):
        return self.library / skill_index.INDEX_NAME

    def entries(self):
        return skill_index.load(self.library)[1]

    def lines(self):
        """The list file's lines, after the check every command does first."""
        self.entries()
        return self.index.read_text(encoding="utf-8").splitlines()

    def set_keywords(self, name, words):
        stamp, entries = skill_index.load(self.library)
        entries = [entry._replace(keywords=tuple(words)) if entry.name == name else entry for entry in entries]
        skill_index.write_index(self.index, stamp, entries)

    def edit(self, name, old, new):
        path = self.library / name / "SKILL.md"
        path.write_text(path.read_text().replace(old, new))

    def run_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        out.reconfigure = lambda **_: None
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = skill_index.main(["skill_index.py", "--library", str(self.library), *args])
        return code, out.getvalue().splitlines(), err.getvalue()


class ListTest(LibraryTest):
    def assertRebuilt(self, change):
        before = self.lines()[0]
        change()
        after = self.lines()
        self.assertNotEqual(after[0], before)
        return after[1:]

    def test_first_build(self):
        self.assertFalse(self.index.exists())
        lines = self.lines()
        self.assertTrue(lines[0].startswith(skill_index.FINGERPRINT_PREFIX))
        self.assertEqual(lines[1:], ["alpha: Alpha things. ()", "beta: Beta things. ()"])

    def test_no_rebuild_when_nothing_changed(self):
        first = self.lines()
        os.utime(self.index, ns=(OLD * 10**9, OLD * 10**9))
        stamp = self.index.stat().st_mtime_ns
        self.assertEqual(self.lines(), first)
        self.assertEqual(self.index.stat().st_mtime_ns, stamp)

    def test_rebuild_after_skill_added(self):
        lines = self.assertRebuilt(lambda: add_skill(self.library, "gamma", "Gamma things."))
        self.assertIn("gamma: Gamma things. ()", lines)

    def test_rebuild_after_skill_removed(self):
        lines = self.assertRebuilt(lambda: shutil.rmtree(self.library / "beta"))
        self.assertEqual(lines, ["alpha: Alpha things. ()"])

    def test_rebuild_after_skill_edited(self):
        lines = self.assertRebuilt(lambda: self.edit("alpha", "Alpha things.", "Alpha, edited."))
        self.assertIn("alpha: Alpha, edited. ()", lines)

    def test_rebuild_after_skill_copied_in_with_old_dates(self):
        source = add_skill(self.root / "elsewhere", "delta", "Delta things.")
        os.utime(source / "SKILL.md", (OLD, OLD))

        def copy_in():
            shutil.copytree(source, self.library / "delta")  # copies the old dates
        lines = self.assertRebuilt(copy_in)
        self.assertEqual((self.library / "delta" / "SKILL.md").stat().st_mtime, OLD)
        self.assertIn("delta: Delta things. ()", lines)

    def test_folder_without_skill_md_and_loose_files_skipped(self):
        (self.library / "docs").mkdir()
        (self.library / "docs" / "notes.md").write_text("notes\n")
        (self.library / "README.md").write_text("readme\n")
        self.assertEqual(self.lines()[1:], ["alpha: Alpha things. ()", "beta: Beta things. ()"])

    def test_multi_line_descriptions_joined(self):
        shutil.rmtree(self.library)
        cases = {
            "block": "|\n  Builds things.\n  Use when building.",
            "folded": ">-\n  Folds   things.\n\n  Use often.",
            "double": '"Quoted \\"thing\\",\n  over two lines."',
            "single": "'It''s quoted.'",
            "plain": "Plain text\n  that continues.",
        }
        for name, text in cases.items():
            add_skill(self.library, name, text)
        self.assertEqual(self.lines()[1:], [
            "block: Builds things. Use when building. ()",
            'double: Quoted "thing", over two lines. ()',
            "folded: Folds things. Use often. ()",
            "plain: Plain text that continues. ()",
            "single: It's quoted. ()",
        ])

    def test_missing_library_gives_error(self):
        self.library = self.root / "missing"
        for command in (["search", "alpha"], ["keywords"]):
            code, out, err = self.run_main(*command)
            self.assertEqual(code, 1)
            self.assertEqual(out, [])
            self.assertIn("does not exist", err)
        self.assertFalse(self.library.exists())

    def test_description_ending_with_parenthesis_read_back_whole(self):
        add_skill(self.library, "gamma", "Gamma things (all of them)")
        add_skill(self.library, "omega", "Omega (the last one)")
        self.set_keywords("omega", ["final", "end"])
        self.assertIn("gamma: Gamma things (all of them) ()", self.lines())
        self.assertIn("omega: Omega (the last one) (final, end)", self.lines())
        by_name = {entry.name: entry for entry in self.entries()}
        self.assertEqual(by_name["gamma"], ("gamma", "Gamma things (all of them)", (), ()))
        self.assertEqual(by_name["omega"], ("omega", "Omega (the last one)", ("final", "end"), ()))

    def test_list_of_the_first_build_is_rebuilt(self):
        self.lines()
        first_line = self.index.read_text().splitlines()[0]
        self.index.write_text(first_line + "\nalpha: Alpha things.\nbeta: Beta (old)\n")
        os.utime(self.library / "alpha" / "SKILL.md", (OLD, OLD))  # the fingerprint differs
        self.assertEqual(self.lines()[1:], ["alpha: Alpha things. ()", "beta: Beta things. ()"])


class KeywordsTest(LibraryTest):
    def fill(self, answers):
        """Runs `keywords` with a model that gives the next answer per call.

        An answer is its text, a `(text, stops)` pair, or an error to raise.
        """
        prompts, printed = [], []
        answers = iter(answers)

        def ask(prompt):
            prompts.append(prompt)
            answer = next(answers)
            if isinstance(answer, Exception):
                raise answer
            text, stops = answer if isinstance(answer, tuple) else (answer, 0)
            return text, 1000, 0.01, stops
        still_empty = skill_index.fill_keywords(self.library, ask=ask, out=printed.append)
        return still_empty, prompts, printed

    def test_rebuild_keeps_keywords_of_unchanged_skill(self):
        self.set_keywords("alpha", ["first", "one"])
        self.set_keywords("beta", ["second", "two"])
        self.edit("beta", "Beta things.", "Beta, edited.")
        self.assertEqual(self.lines()[1:], ["alpha: Alpha things. (first, one)", "beta: Beta, edited. ()"])

    def test_quote_after_a_blank_line_keeps_keywords_after_a_rebuild(self):
        add_skill(self.library, "gamma", "'Defensive Bash scripting\n\n  for production.\n\n  '")
        self.set_keywords("gamma", ["shell", "sh"])
        os.utime(self.library / "alpha" / "SKILL.md", (OLD, OLD))  # the fingerprint differs
        by_name = {entry.name: entry for entry in self.entries()}
        self.assertEqual(by_name["gamma"].description, "Defensive Bash scripting for production.")
        self.assertEqual(by_name["gamma"].keywords, ("shell", "sh"))

    def test_keywords_fills_only_empty_skills(self):
        self.set_keywords("alpha", ["kept"])
        still_empty, prompts, printed = self.fill([answer_line("beta", keywords("b"))])
        self.assertEqual(still_empty, [])
        self.assertEqual(len(prompts), 1)
        self.assertIn("beta: Beta things.", prompts[0])
        self.assertNotIn("alpha: Alpha things.", prompts[0])
        self.assertEqual(self.lines()[1:], [
            "alpha: Alpha things. (kept)",
            f"beta: Beta things. ({', '.join(keywords('b'))})",
        ])
        self.assertIn("1 of 1 skills filled", printed[0])

    def test_keywords_works_in_batches(self):
        add_skill(self.library, "gamma", "Gamma things.")
        original, skill_index.BATCH_SIZE = skill_index.BATCH_SIZE, 2
        self.addCleanup(setattr, skill_index, "BATCH_SIZE", original)
        still_empty, prompts, printed = self.fill([
            answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("b")),
            answer_line("gamma", keywords("g")),
        ])
        self.assertEqual(still_empty, [])
        self.assertEqual(len(prompts), 2)
        self.assertIn("alpha: Alpha things.\nbeta: Beta things.\n", prompts[0])
        self.assertIn("gamma: Gamma things.\n", prompts[1])
        self.assertTrue(printed[0].startswith("batch 1/2: 2 of 2"))
        self.assertTrue(printed[1].startswith("batch 2/2: 1 of 1"))
        self.assertIn("3 skills filled, 2,000 tokens, $0.02", printed[2])

    def test_too_few_keywords_refused_and_named(self):
        still_empty, _, printed = self.fill([
            answer_line("alpha", keywords("a", 19)) + "\n" + answer_line("beta", keywords("b")),
            answer_line("alpha", keywords("a", 19)),
        ])
        self.assertEqual(still_empty, ["alpha"])
        self.assertIn("alpha: Alpha things. ()", self.lines())
        self.assertEqual(printed[-1], "1 skills still have no keywords: alpha")

    def test_repeated_keywords_count_once(self):
        repeated = answer_line("alpha", keywords("a", 19) + ("a0", "A1"))
        still_empty, _, _ = self.fill([repeated + "\n" + answer_line("beta", keywords("b")), repeated])
        self.assertEqual(still_empty, ["alpha"])

    def test_unknown_name_refused_and_named(self):
        still_empty, _, printed = self.fill([
            answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("b"))
            + "\n" + answer_line("gamma", keywords("g")),
        ])
        self.assertEqual(still_empty, [])
        self.assertEqual(len(self.lines()), 3)
        self.assertIn("  refused, not in the batch: gamma", printed)

    def test_missing_skill_stays_empty_and_is_named(self):
        still_empty, _, printed = self.fill([answer_line("alpha", keywords("a")), ""])
        self.assertEqual(still_empty, ["beta"])
        self.assertEqual(printed[-1], "1 skills still have no keywords: beta")

    def test_second_run_retries_empty_skills(self):
        self.fill([answer_line("alpha", keywords("a")), ""])
        still_empty, prompts, _ = self.fill([answer_line("beta", keywords("b"))])
        self.assertEqual(still_empty, [])
        self.assertNotIn("alpha: Alpha things.", prompts[0])

    def test_keywords_never_hold_parentheses(self):
        words = keywords("a", 19) + ("structured query language (sql)",)
        self.fill([answer_line("alpha", words) + "\n" + answer_line("beta", keywords("b"))])
        alpha = self.entries()[0]
        self.assertEqual(alpha.keywords[-1], "structured query language sql")
        self.assertEqual(alpha.description, "Alpha things.")

    def test_numbers_before_keywords_are_dropped(self):
        numbered = [f"{number} {word}" for number, word in enumerate(keywords("a", 19) + ("3d modeling",), 1)]
        self.fill([answer_line("alpha", numbered) + "\n" + answer_line("beta", keywords("b"))])
        self.assertEqual(self.entries()[0].keywords, keywords("a", 19) + ("3d modeling",))

    def test_failed_model_call_stops_the_run_and_keeps_earlier_batches(self):
        add_skill(self.library, "gamma", "Gamma things.")
        original, skill_index.BATCH_SIZE = skill_index.BATCH_SIZE, 1
        self.addCleanup(setattr, skill_index, "BATCH_SIZE", original)
        still_empty, prompts, printed = self.fill([
            answer_line("alpha", keywords("a")),
            skill_index.ModelError("session limit reached"),
        ])
        self.assertEqual(len(prompts), 2)  # no retry round after a failed call
        self.assertEqual(still_empty, ["beta", "gamma"])
        self.assertIn("session limit reached", printed[1])
        self.assertEqual(self.entries()[0].keywords, keywords("a"))


def assistant(text):
    return {"type": "assistant", "message": {"content": [{"type": "text", "text": text}]}}


def result(**fields):
    usage = {"input_tokens": 10, "cache_creation_input_tokens": 200, "cache_read_input_tokens": 3000,
             "output_tokens": 40000}
    return {"type": "result", "is_error": False, "usage": usage, "total_cost_usd": 0.25, **fields}


def stream(*events):
    """The streamed output of one call: one JSON object per line; a string is a raw line."""
    return "\n".join(event if isinstance(event, str) else json.dumps(event) for event in events) + "\n"


class StoppedAnswerTest(LibraryTest):
    """D79: the streamed output of a call is written by hand; no model is called."""

    def accepted(self, output):
        answer = skill_index.read_stream(output)[0]
        return skill_index.parse_answer(answer, self.entries())[0]

    def test_lines_of_two_answers_are_both_accepted(self):
        first = answer_line("alpha", keywords("a")) + "\naccounting: cut1, cu"
        accepted = self.accepted(stream(assistant(first), assistant(answer_line("beta", keywords("b"))), result()))
        self.assertEqual(accepted, {"alpha": keywords("a"), "beta": keywords("b")})

    def test_cut_last_line_of_the_first_answer_is_dropped_also_with_20_keywords(self):
        first = answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("cut"))
        accepted = self.accepted(stream(assistant(first), assistant("A note, no keyword lines."), result()))
        self.assertEqual(accepted, {"alpha": keywords("a")})

    def test_last_line_of_the_last_answer_is_kept(self):
        last = answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("b"))
        self.assertEqual(self.accepted(stream(assistant(last), result())),
                         {"alpha": keywords("a"), "beta": keywords("b")})

    def test_empty_answer_after_a_stop_does_not_make_the_one_before_it_last(self):
        first = answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("cut"))
        second = answer_line("beta", keywords("b")) + "\n"
        accepted = self.accepted(stream(assistant(first), assistant(""), assistant(second), assistant(""), result()))
        self.assertEqual(accepted, {"alpha": keywords("a"), "beta": keywords("b")})

    def test_later_line_for_the_same_skill_wins(self):
        first = answer_line("alpha", keywords("old")) + "\n" + answer_line("beta", keywords("b")) + "\ncut: c"
        accepted = self.accepted(stream(assistant(first), assistant(answer_line("alpha", keywords("new"))), result()))
        self.assertEqual(accepted, {"alpha": keywords("new"), "beta": keywords("b")})

    def test_line_that_is_not_json_and_other_kinds_are_skipped(self):
        output = stream(
            "Warning: not JSON", {"type": "system", "subtype": "init"}, "[1, 2]", '"text"',
            assistant(answer_line("alpha", keywords("a"))), {"type": "user", "message": {"content": "stopped"}},
            {"type": "assistant", "message": {"content": [{"type": "thinking", "thinking": "beta: no"}]}},
            result(),
        )
        self.assertEqual(skill_index.read_stream(output)[0], answer_line("alpha", keywords("a")))

    def test_text_parts_of_one_answer_are_joined(self):
        line = answer_line("alpha", keywords("a"))
        parts = [{"type": "text", "text": line[:30]}, {"type": "tool_use", "name": "x"},
                 {"type": "text", "text": line[30:]}]
        output = stream({"type": "assistant", "message": {"content": parts}}, result())
        self.assertEqual(skill_index.read_stream(output)[0], line)

    def test_result_text_is_not_read(self):
        output = stream(assistant(answer_line("alpha", keywords("a"))),
                        result(result=answer_line("beta", keywords("b"))))
        self.assertEqual(self.accepted(output), {"alpha": keywords("a")})

    def test_no_result_line_gives_model_error(self):
        with self.assertRaises(skill_index.ModelError):
            skill_index.read_stream(stream(assistant(answer_line("alpha", keywords("a")))))
        with self.assertRaisesRegex(skill_index.ModelError, "not logged in"):
            skill_index.read_stream("", "not logged in")

    def test_is_error_gives_model_error(self):
        output = stream(assistant(answer_line("alpha", keywords("a"))),
                        result(is_error=True, result="session limit reached"))
        with self.assertRaisesRegex(skill_index.ModelError, "session limit reached"):
            skill_index.read_stream(output)

    def test_tokens_cost_and_stops_come_from_the_result_line(self):
        _, tokens, cost, stops = skill_index.read_stream(stream(assistant("x"), result(safety_stops=2)))
        self.assertEqual((tokens, cost, stops), (43210, 0.25, 2))
        self.assertEqual(skill_index.read_stream(stream(assistant("x"), result()))[3], 0)


class RetryRoundTest(LibraryTest):
    """D80: one retry round for the skills the batches of 100 left empty."""

    fill = KeywordsTest.fill

    def test_retry_round_asks_only_the_still_empty_skills_in_batches_of_25_once(self):
        self.assertEqual(skill_index.RETRY_BATCH_SIZE, 25)
        for number in range(30):
            add_skill(self.library, f"more-{number:02}", "More things.")
        filled = "\n".join(answer_line(f"more-{number:02}", keywords("m")) for number in range(24))
        still_empty, prompts, printed = self.fill([
            answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("b", 19)),
            answer_line("beta", keywords("b")) + "\n" + filled,
            "",
        ])
        self.assertEqual(len(prompts), 3)
        asked = [[line.split(":")[0] for line in prompt.split("as `<skill name>: <description>`:\n\n")[1].splitlines()]
                 for prompt in prompts]
        self.assertEqual(len(asked[0]), 32)
        self.assertEqual(asked[1], ["beta"] + [f"more-{number:02}" for number in range(24)])
        self.assertEqual(asked[2], [f"more-{number:02}" for number in range(24, 30)])
        self.assertEqual(printed[:3], [
            "batch 1/1: 1 of 32 skills filled, 1,000 tokens, $0.01",
            "retry 1/2: 25 of 25 skills filled, 1,000 tokens, $0.01",
            "retry 2/2: 0 of 6 skills filled, 1,000 tokens, $0.01",
        ])
        self.assertEqual(printed[3], "26 skills filled, 3,000 tokens, $0.03")
        self.assertEqual(still_empty, [f"more-{number:02}" for number in range(24, 30)])
        self.assertTrue(printed[4].startswith("6 skills still have no keywords: more-24, "))

    def test_no_retry_round_when_nothing_is_empty(self):
        _, prompts, printed = self.fill([
            answer_line("alpha", keywords("a")) + "\n" + answer_line("beta", keywords("b")),
        ])
        self.assertEqual(len(prompts), 1)
        self.assertEqual(printed, ["batch 1/1: 2 of 2 skills filled, 1,000 tokens, $0.01",
                                   "2 skills filled, 1,000 tokens, $0.01"])

    def test_failed_model_call_in_the_retry_round_ends_the_run(self):
        add_skill(self.library, "gamma", "Gamma things.")
        original, skill_index.RETRY_BATCH_SIZE = skill_index.RETRY_BATCH_SIZE, 1
        self.addCleanup(setattr, skill_index, "RETRY_BATCH_SIZE", original)
        still_empty, prompts, printed = self.fill([
            answer_line("alpha", keywords("a")),
            skill_index.ModelError("session limit reached"),
        ])
        self.assertEqual(len(prompts), 2)
        self.assertEqual(still_empty, ["beta", "gamma"])
        self.assertEqual(printed[1], "retry 1/2: stopped, the model call failed: session limit reached")

    def test_stop_line_is_printed_only_for_a_stopped_answer(self):
        add_skill(self.library, "gamma", "Gamma things.")
        _, _, printed = self.fill([
            (answer_line("alpha", keywords("a")), 2),
            (answer_line("beta", keywords("b")), 1),
        ])
        self.assertEqual(printed[:4], [
            "batch 1/1: 1 of 3 skills filled, 1,000 tokens, $0.01",
            "  the safety filter stopped this answer 2 times",
            "retry 1/1: 1 of 2 skills filled, 1,000 tokens, $0.01",
            "  the safety filter stopped this answer 1 time",
        ])
        self.assertFalse(any("safety filter" in line for line in printed[4:]))


class SearchTest(LibraryTest):
    def setUp(self):
        super().setUp()
        shutil.rmtree(self.library)
        add_skill(self.library, "telegram-bot-builder", "Builds bots for a messenger.")
        add_skill(self.library, "postgresql", "Schema design and queries.")
        add_skill(self.library, "docker-expert", "Containers. Also runs a database in one.")
        for name in ("telegram-bot-builder", "postgresql", "docker-expert"):
            self.set_keywords(name, keywords(name[:2]))

    def search(self, *words):
        code, out, _ = self.run_main("search", *words)
        self.assertEqual(code, 0)
        return out

    def names(self, *words):
        return [line.split(":")[0] for line in self.search(*words)]

    def test_match_by_name(self):
        self.assertEqual(self.search("telegram"), ["telegram-bot-builder: Builds bots for a messenger."])

    def test_match_by_description(self):
        self.assertEqual(self.names("containers"), ["docker-expert"])

    def test_match_by_keyword(self):
        self.set_keywords("postgresql", keywords("x") + ("relational database",))
        self.assertEqual(self.names("relational"), ["postgresql"])

    def test_word_start_matches_and_case_does_not_matter(self):
        self.assertEqual(self.names("Postgres"), ["postgresql"])
        self.assertEqual(self.names("gresql"), ["none"])

    def test_query_words_under_three_letters_ignored(self):
        self.assertEqual(self.search("bo", "a"), ["none"])
        self.assertEqual(self.names("bot"), ["telegram-bot-builder"])

    def test_more_query_words_matched_comes_first(self):
        # docker-expert matches two words in its description (2 points);
        # postgresql matches one word in its name (3 points).
        self.assertEqual(self.names("containers", "database", "postgresql"), ["docker-expert", "postgresql"])

    def test_name_beats_keyword_beats_description(self):
        add_skill(self.library, "database-design", "Tables.")
        self.set_keywords("database-design", keywords("dd"))
        self.set_keywords("postgresql", keywords("x") + ("database",))
        self.assertEqual(self.names("database"), ["database-design", "postgresql", "docker-expert"])

    def test_equal_rank_sorted_by_name(self):
        add_skill(self.library, "zeta", "Containers too.")
        add_skill(self.library, "aaa", "Containers first.")
        self.assertEqual(self.names("containers")[:3], ["aaa", "docker-expert", "zeta"])

    def test_at_most_eight_results(self):
        for number in range(10):
            add_skill(self.library, f"extra-{number}", "Containers again.")
        self.assertEqual(len([line for line in self.search("containers") if "no keywords yet" not in line]), 8)

    def test_long_description_gives_name_only(self):
        add_skill(self.library, "long", "Widgets " + "x" * 293)
        add_skill(self.library, "short", "Widgets " + "x" * 292)
        self.set_keywords("long", keywords("l"))
        self.set_keywords("short", keywords("s"))
        self.assertEqual(self.search("widgets"), ["long", "short: Widgets " + "x" * 292])

    def test_no_match_prints_none(self):
        self.assertEqual(self.search("kubernetes"), ["none"])

    def test_no_keywords_line_only_when_some_skill_lacks_them(self):
        self.assertEqual(len(self.search("telegram")), 1)
        add_skill(self.library, "new-one", "New.")
        add_skill(self.library, "new-two", "New.")
        waiting = "2 skills have no keywords yet: /find-skill --keywords"
        self.assertEqual(self.search("telegram")[1:], [waiting])
        self.assertEqual(self.search("kubernetes"), ["none", waiting])

    def test_search_calls_no_model(self):
        add_skill(self.library, "new-one", "New.")
        original = skill_index.ask_model
        self.addCleanup(setattr, skill_index, "ask_model", original)
        skill_index.ask_model = lambda prompt: self.fail("a search called the model")
        self.search("telegram")
        self.assertEqual(self.entries()[1].keywords, ())


class NestedListTest(LibraryTest):
    """docs/epics/skill-finder-nested.md: skills one folder deeper (D106)."""

    assertRebuilt = ListTest.assertRebuilt

    def add_router(self, name="router", subs=(("sub", "Sub things."),)):
        router = add_skill(self.library, name, "Routes.")
        for sub, text in subs:
            add_skill(router, sub, text)
        return router

    def test_group_without_skill_md_lists_its_sub_skills(self):
        group = self.library / "libreoffice"
        add_skill(group, "calc", "Spreadsheets.")
        add_skill(group, "base", "Databases.")
        (group / "notes").mkdir()
        (group / "notes" / "notes.md").write_text("notes\n")
        (group / "README.md").write_text("readme\n")
        self.assertEqual(self.lines()[1:], [
            "alpha: Alpha things. ()", "beta: Beta things. ()",
            "libreoffice/base: Databases. ()", "libreoffice/calc: Spreadsheets. ()",
        ])
        self.assertEqual([entry.name for entry in self.entries()],
                         ["alpha", "beta", "libreoffice/base", "libreoffice/calc"])

    def test_router_is_listed_once_with_its_sub_skills_under_it(self):
        router = self.add_router(subs=(("b-sub", "Second."), ("a-sub", "First.")))
        (router / "references").mkdir()
        (router / "references" / "notes.md").write_text("notes\n")
        self.assertEqual(self.lines()[1:], [
            "alpha: Alpha things. ()", "beta: Beta things. ()",
            "router: Routes. ()", "  a-sub: First.", "  b-sub: Second.",
        ])
        entries = self.entries()  # read back from the list file
        self.assertEqual([entry.name for entry in entries], ["alpha", "beta", "router"])
        self.assertEqual(entries[2].subs, (("a-sub", "First."), ("b-sub", "Second.")))

    def test_sub_skill_lines_read_back_unchanged(self):
        self.add_router(subs=(("empty", ""), ("paren", "Sub things (all of them)")))
        self.assertIn("  empty: ", self.lines())
        self.assertIn("  paren: Sub things (all of them)", self.lines())
        router = self.entries()[2]
        self.assertEqual(router, ("router", "Routes.", (), (("empty", ""), ("paren", "Sub things (all of them)"))))

    def test_indented_first_line_is_skipped(self):
        stamp = self.lines()[0]
        self.index.write_text(stamp + "\n  stray: Stray.\nalpha: Alpha things. ()\n", encoding="utf-8")
        self.assertEqual(skill_index.read_index(self.index)[1], [("alpha", "Alpha things.", (), ())])

    def test_skill_md_two_folders_deep_is_not_read(self):
        router = self.add_router()
        deep_under_router = add_skill(router / "sub", "deeper", "Too deep.")
        deep_under_group = add_skill(self.library / "group" / "inner", "deep", "Too deep.")
        self.assertEqual(self.lines()[1:], [
            "alpha: Alpha things. ()", "beta: Beta things. ()", "router: Routes. ()", "  sub: Sub things.",
        ])
        before = self.lines()[0]
        for folder in (deep_under_router, deep_under_group):
            (folder / "SKILL.md").write_text("---\ndescription: Edited, and longer.\n---\n")
        self.assertEqual(self.lines()[0], before)

    def test_editing_a_sub_skill_rebuilds_and_the_router_keeps_its_keywords(self):
        router = self.add_router()
        self.set_keywords("router", ["r1", "r2"])
        lines = self.assertRebuilt(lambda: self.edit("router/sub", "Sub things.", "Sub things, edited."))
        self.assertEqual(lines[2:], ["router: Routes. (r1, r2)", "  sub: Sub things, edited."])
        lines = self.assertRebuilt(lambda: add_skill(router, "added", "Added."))
        self.assertEqual(lines[2:], ["router: Routes. (r1, r2)", "  added: Added.", "  sub: Sub things, edited."])
        lines = self.assertRebuilt(lambda: shutil.rmtree(router / "sub"))
        self.assertEqual(lines[2:], ["router: Routes. (r1, r2)", "  added: Added."])

    def test_editing_a_group_skill_rebuilds(self):
        add_skill(self.library / "group", "member", "A member.")
        lines = self.assertRebuilt(lambda: self.edit("group/member", "A member.", "A member, edited."))
        self.assertIn("group/member: A member, edited. ()", lines)

    def test_first_build_after_the_change_keeps_keywords_of_unchanged_skills(self):
        self.add_router()
        add_skill(self.library / "group", "member", "A member.")
        old_list = "alpha: Alpha things. (a1, a2)\nbeta: Beta, before. (b1)\nrouter: Routes. (r1, r2)\n"
        self.index.write_text(skill_index.FINGERPRINT_PREFIX + "0" * 64 + "\n" + old_list, encoding="utf-8")
        self.assertEqual(self.lines()[1:], [
            "alpha: Alpha things. (a1, a2)", "beta: Beta things. ()", "group/member: A member. ()",
            "router: Routes. (r1, r2)", "  sub: Sub things.",
        ])

    def test_library_without_nested_skills_keeps_the_fingerprint_of_before(self):
        (self.library / "alpha" / "references").mkdir()
        digest = hashlib.sha256(skill_index.LINE_FORMAT.encode("utf-8"))
        for name in ("alpha", "beta"):
            info = (self.library / name / "SKILL.md").stat()
            digest.update(f"{name}\0{info.st_size}\0{info.st_mtime_ns}\n".encode("utf-8"))
        self.assertEqual(self.lines()[0], skill_index.FINGERPRINT_PREFIX + digest.hexdigest())


class NestedKeywordsTest(LibraryTest):
    fill = KeywordsTest.fill

    def asked(self, prompt):
        return prompt.split("as `<skill name>: <description>`:\n\n")[1].splitlines()

    def test_keyword_line_of_a_group_skill_is_accepted_and_an_unknown_one_named(self):
        add_skill(self.library / "libreoffice", "calc", "Spreadsheets.")
        still_empty, prompts, printed = self.fill(["\n".join([
            answer_line("alpha", keywords("a")), answer_line("beta", keywords("b")),
            answer_line("libreoffice/calc", keywords("c")), answer_line("libreoffice/writer", keywords("w")),
        ])])
        self.assertEqual(still_empty, [])
        self.assertIn("libreoffice/calc: Spreadsheets.", self.asked(prompts[0]))
        self.assertIn(f"libreoffice/calc: Spreadsheets. ({', '.join(keywords('c'))})", self.lines())
        self.assertIn("  refused, not in the batch: libreoffice/writer", printed)

    def test_router_prompt_line_holds_only_its_own_description(self):
        router = add_skill(self.library, "router", "Routes.")
        add_skill(router, "sub", "Sub things.")
        still_empty, prompts, _ = self.fill(["\n".join(
            answer_line(name, keywords(name[0])) for name in ("alpha", "beta", "router"))])
        self.assertEqual(still_empty, [])
        self.assertEqual(self.asked(prompts[0]), ["alpha: Alpha things.", "beta: Beta things.", "router: Routes."])
        self.assertEqual(self.lines()[-2:], [f"router: Routes. ({', '.join(keywords('r'))})", "  sub: Sub things."])


class NestedSearchTest(LibraryTest):
    search = SearchTest.search
    names = SearchTest.names

    def setUp(self):
        super().setUp()
        shutil.rmtree(self.library)

    def add(self, name, text, words=keywords("k"), subs=()):
        """A skill with keywords; `name` may be `<group>/<sub>`. `subs` make it a router."""
        add_skill(self.library, name, text)
        for sub, sub_text in subs:
            add_skill(self.library / name, sub, sub_text)
        self.set_keywords(name, words)

    def test_sub_skill_folder_name_gives_the_router_2_points(self):
        self.add("aaa", "Panels.", ("glassmorphism",))
        self.add("zzz", "Panels.", ("glassmorphism",))
        self.add("mmm", "Routes.", subs=(("glassmorphism", "Panels."),))
        self.assertEqual(self.names("glassmorphism"), ["aaa", "mmm", "zzz"])

    def test_sub_skill_description_gives_the_router_1_point(self):
        self.add("aaa", "Glassmorphism panels.")
        self.add("zzz", "Glassmorphism panels.")
        self.add("mmm", "Routes.", subs=(("panels", "Glassmorphism look."),))
        self.assertEqual(self.names("glassmorphism"), ["aaa", "mmm", "zzz"])

    def test_router_keyword_and_sub_skill_folder_name_give_2_points_not_4(self):
        self.add("aaa", "Panels.", ("glassmorphism",))
        self.add("zzz", "Panels.", ("glassmorphism",))
        self.add("mmm", "Routes.", ("glassmorphism",), subs=(("glassmorphism", "Panels."),))
        self.assertEqual(self.names("glassmorphism"), ["aaa", "mmm", "zzz"])

    def test_group_skill_is_found_by_its_group_word_and_its_sub_words(self):
        self.add("aaa", "Other.", ("sendblue", "iam", "security"))
        self.add("sendblue/sendblue-api", "Texts over iMessage.")
        self.add("security/aws-iam-best-practices", "Policies.")
        self.assertEqual(self.names("sendblue"), ["sendblue/sendblue-api", "aaa"])  # 3 points beat 2
        self.assertEqual(self.names("api"), ["sendblue/sendblue-api"])
        self.assertEqual(self.names("security"), ["security/aws-iam-best-practices", "aaa"])
        self.assertEqual(self.names("iam"), ["security/aws-iam-best-practices", "aaa"])
        self.assertEqual(self.names("practices"), ["security/aws-iam-best-practices"])

    def test_router_line_names_at_most_3_matched_sub_skills_best_first(self):
        self.add("router", "Routes.", subs=(
            ("glass", "Panels."),  # 1 query word, 2 points
            ("glass-two", "Frosted panels."),  # 2 query words, 3 points
            ("frosted-x", "Glass panels."),  # 2 query words, 3 points
            ("frosted-glass", "Panels."),  # 2 query words, 4 points
            ("aaa", "Frosted glass with blur."),  # 3 query words, 3 points
            ("other", "Unrelated."),
        ))
        self.assertEqual(self.search("glass", "frosted", "blur"),
                         ["router: Routes. [sub-skills: aaa, frosted-glass, frosted-x]"])

    def test_no_sub_skill_part_when_only_the_router_matched(self):
        self.add("router", "Glass things.", subs=(("other", "Unrelated."),))
        self.assertEqual(self.search("glass"), ["router: Glass things."])

    def test_sub_skill_part_also_on_a_line_that_is_only_the_name(self):
        self.add("router", "Routes " + "x" * 300, subs=(("glass", "Panels."),))
        self.assertEqual(self.search("glass"), ["router [sub-skills: glass]"])

    def test_last_line_counts_group_skills_not_sub_skills_of_a_router(self):
        self.add("router", "Routes.", subs=(("one", "One."), ("two", "Two.")))
        add_skill(self.library / "group", "member", "A member.")
        self.assertEqual(self.search("routes")[1:], ["1 skills have no keywords yet: /find-skill --keywords"])
        self.set_keywords("router", ())
        self.assertEqual(self.search("routes")[1:], ["2 skills have no keywords yet: /find-skill --keywords"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
