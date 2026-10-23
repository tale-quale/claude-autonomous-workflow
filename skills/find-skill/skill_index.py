"""Searches the skill library by keywords. No model reads the list.

    python skill_index.py search <word>...
    python skill_index.py keywords

`search` prints at most 8 skills, best first, or `none`. `keywords` asks Sonnet for
20 or more keywords for every skill that has none; it is the only command that calls
a model. It reads every answer of a call, also one the safety filter stopped, and
asks the skills that are still empty once more, in batches of 25. `--library <folder>`
before the command names another library than ~/.claude/skills-archive/.

A skill is a folder of the library with a SKILL.md. Its sub-folders with a SKILL.md
are its sub-skills, and the folder is a router: a sub-skill has no line and no
keywords of its own, but its folder name and description are search words of the
router. A folder without a SKILL.md is a group: each sub-folder with one is a skill
named `<group>/<sub>`. Nothing deeper is read.

The list is kept in INDEX.txt inside the library. Its first line holds a fingerprint
of every SKILL.md the list uses: its name and its size and change time. Then one line
per skill: `<name>: <description> (<keywords>)`, and under a router one line per
sub-skill: two spaces, then `<folder name>: <description>`. When the fingerprint
differs, every command rebuilds the list first; a skill whose own description is
unchanged keeps its keywords. A router's result line ends with the sub-skills that
matched. Design: docs/epics/skill-finder.md and docs/epics/skill-finder-nested.md.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections import namedtuple
from pathlib import Path

INDEX_NAME = "INDEX.txt"
FINGERPRINT_PREFIX = "# fingerprint: "
LINE_FORMAT = "name: description (keywords)"  # Part of the fingerprint: a new format rebuilds.
MAX_RESULTS = 8
MAX_SUBS = 3  # The matched sub-skills a router's result line names (D108).
MAX_DESCRIPTION = 300
SUB_INDENT = "  "
MIN_QUERY_WORD = 3
MIN_KEYWORDS = 20
BATCH_SIZE = 100
RETRY_BATCH_SIZE = 25  # The retry round, for the skills the batches left empty (D80).
WORD = re.compile(r"\w+")
KEYWORD_NUMBER = re.compile(r"^\d+[.)]?\s+")  # Numbered keywords keep the model counting to the end.

KEYWORDS_SYSTEM_PROMPT = "You write search keywords for a skill library. Answer with the requested lines only."
KEYWORDS_PROMPT = """\
For each skill below, write exactly 22 search keywords: synonyms and related terms an
agent might use for the same need. Other names of the technology, the wider field,
typical tasks, common abbreviations. Do not repeat words the skill's name or
description already has.

Rules: lowercase English; one to three words per keyword; no parentheses; no commas
inside a keyword. Answer with exactly one line per skill and nothing else, the skill
name unchanged:

<skill name>: 1 keyword, 2 keyword, 3 keyword, ... 22 keyword

Number the keywords of every line from 1 to 22, as shown.

The skills, one per line, as `<skill name>: <description>`:

"""

Entry = namedtuple("Entry", "name description keywords subs", defaults=((),))  # subs: (folder name, description)


class ModelError(Exception):
    """The model call failed, e.g. the account's session limit was reached."""


def skill_folders(folder):
    """(folder name, SKILL.md path) for each sub-folder that has a SKILL.md, sorted."""
    found = []
    for entry in os.scandir(folder):
        if entry.is_dir():
            path = Path(entry.path) / "SKILL.md"
            if path.is_file():
                found.append((entry.name, path))
    return sorted(found)


def skill_files(library):
    """(skills, subs): (name, SKILL.md path) for each skill, sorted by name, and each
    router's sub-skills as {router: [(folder name, SKILL.md path), ...]}.

    A sub-skill of a group, a folder without a SKILL.md, is a skill named `<group>/<sub>`.
    """
    skills, subs = [], {}
    for group, path in [(entry.name, Path(entry.path)) for entry in os.scandir(library) if entry.is_dir()]:
        inner = skill_folders(path)
        if (path / "SKILL.md").is_file():
            skills.append((group, path / "SKILL.md"))
            if inner:
                subs[group] = inner
        else:
            skills.extend((f"{group}/{name}", sub_path) for name, sub_path in inner)
    return sorted(skills), subs


def fingerprint(skills, subs):
    """Every SKILL.md the list uses, a router's sub-skill named `<router>/<sub>`."""
    digest = hashlib.sha256(LINE_FORMAT.encode("utf-8"))
    files = skills + [(f"{router}/{name}", path) for router, inner in subs.items() for name, path in inner]
    for name, path in sorted(files):
        info = path.stat()
        digest.update(f"{name}\0{info.st_size}\0{info.st_mtime_ns}\n".encode("utf-8"))
    return digest.hexdigest()


def frontmatter(text):
    """The lines between the opening and the closing `---`, or none."""
    lines = text.lstrip("﻿").splitlines()
    if not lines or lines[0].strip() != "---":
        return []
    for end in range(1, len(lines)):
        if lines[end].strip() == "---":
            return lines[1:end]
    return []


def unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    if len(value) >= 2 and value[0] == value[-1] == '"':
        inner = value[1:-1]
        for escaped, plain in (('\\"', '"'), ("\\n", " "), ("\\t", " "), ("\\\\", "\\")):
            inner = inner.replace(escaped, plain)
        return inner
    return value


def description(text):
    """The `description:` value joined to one line, or an empty string."""
    lines = frontmatter(text)
    for i, line in enumerate(lines):
        if not line.startswith("description:"):
            continue
        parts = [line[len("description:"):].strip()]
        for more in lines[i + 1:]:
            if more.strip() and not more[0].isspace():
                break
            parts.append(more.strip())
        if re.fullmatch(r"[|>][-+0-9]*", parts[0]):
            parts = parts[1:]  # A block scalar: the text starts on the next line.
        return " ".join(unquote(" ".join(parts).strip()).split())  # Unquoted first (D110).
    return ""


def format_lines(entry):
    """The skill's line, then one indented line per sub-skill, without a keyword group."""
    return [f"{entry.name}: {entry.description} ({', '.join(entry.keywords)})"] + [
        f"{SUB_INDENT}{name}: {text}" for name, text in entry.subs]


def parse_line(line):
    """The keyword group is the last parenthesis pair; keywords never contain one."""
    name, _, rest = line.partition(": ")
    start = rest.rfind("(")
    if not rest.endswith(")") or start < 0:
        return Entry(name, rest.strip(), ())  # A line of the first build, without keywords.
    keywords = tuple(word for word in rest[start + 1:-1].split(", ") if word)
    return Entry(name, rest[:start].strip(), keywords)


def read_index(index):
    """(fingerprint, entries) of the list file; (None, []) when there is none."""
    if not index.is_file():
        return None, []
    lines = index.read_text(encoding="utf-8").splitlines()
    if not lines or not lines[0].startswith(FINGERPRINT_PREFIX):
        return None, []
    entries = []
    for line in lines[1:]:
        if line.startswith(SUB_INDENT):
            if entries:  # A sub-skill line belongs to the skill line above it.
                name, _, text = line[len(SUB_INDENT):].partition(": ")
                entries[-1] = entries[-1]._replace(subs=entries[-1].subs + ((name, text),))
        elif line:
            entries.append(parse_line(line))
    return lines[0][len(FINGERPRINT_PREFIX):], entries


def write_index(index, stamp, entries):
    text = "\n".join([FINGERPRINT_PREFIX + stamp] + [line for entry in entries for line in format_lines(entry)]) + "\n"
    temp = index.with_name(INDEX_NAME + ".tmp")
    temp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temp, index)


def load(library):
    """(fingerprint, entries) of the library. Rebuilds the list first when the library changed."""
    library = Path(library)
    if not library.is_dir():
        raise FileNotFoundError(f"The skill library {library} does not exist.")
    skills, subs = skill_files(library)
    stamp = fingerprint(skills, subs)
    index = library / INDEX_NAME
    old_stamp, old_entries = read_index(index)
    if old_stamp == stamp:
        return stamp, old_entries
    known = {entry.name: entry for entry in old_entries}
    entries = []
    for name, path in skills:
        text = read_description(path)
        old = known.get(name)
        kept = old.keywords if old and old.description == text else ()  # Sub-skills never drop them.
        inner = tuple((sub, read_description(sub_path)) for sub, sub_path in subs.get(name, ()))
        entries.append(Entry(name, text, kept, inner))
    write_index(index, stamp, entries)
    return stamp, entries


def read_description(path):
    return description(path.read_text(encoding="utf-8", errors="replace"))


def words(text):
    return set(WORD.findall(text.lower()))


def query_words(query):
    return {word for text in query for word in words(text) if len(word) >= MIN_QUERY_WORD}


def rank(places, wanted):
    """(query words matched, score). A query word matches a place when a word of it
    starts with the query word; each place gives its points once per query word."""
    matched = score = 0
    for query_word in wanted:
        points = sum(value for value, found in places if any(word.startswith(query_word) for word in found))
        matched += points > 0
        score += points
    return matched, score


def search(entries, query):
    """At most 8 entries, best first.

    A query word matches when a word of the name, the keywords or the description
    starts with it. More different query words matched comes first. Then the score:
    3 points for the name, 2 for the keywords, 1 for the description, added up per
    query word. Then the name. A router's keywords also hold its sub-skills' folder
    names, and its description their descriptions.
    """
    wanted = query_words(query)
    ranked = []
    for entry in entries:
        sub_names = [name for name, _ in entry.subs]
        sub_texts = [text for _, text in entry.subs]
        places = ((3, words(entry.name)), (2, words(" ".join([*entry.keywords, *sub_names]))),
                  (1, words(" ".join([entry.description, *sub_texts]))))
        matched, score = rank(places, wanted)
        if matched:
            ranked.append((-matched, -score, entry.name))
    by_name = {entry.name: entry for entry in entries}
    return [by_name[name] for _, _, name in sorted(ranked)[:MAX_RESULTS]]


def matched_subs(entry, wanted):
    """The folder names of at most 3 sub-skills a query word matches, best first (D108).

    More different query words matched comes first; then the score, 2 points for the
    folder name and 1 for the description; then the folder name.
    """
    ranked = []
    for name, text in entry.subs:
        matched, score = rank(((2, words(name)), (1, words(text))), wanted)
        if matched:
            ranked.append((-matched, -score, name))
    return [name for _, _, name in sorted(ranked)[:MAX_SUBS]]


def result_line(entry, subs=()):
    if not entry.description or len(entry.description) > MAX_DESCRIPTION:
        line = entry.name
    else:
        line = f"{entry.name}: {entry.description}"
    return f"{line} [sub-skills: {', '.join(subs)}]" if subs else line


def search_output(entries, query):
    wanted = query_words(query)
    lines = [result_line(entry, matched_subs(entry, wanted)) for entry in search(entries, query)] or ["none"]
    waiting = sum(1 for entry in entries if not entry.keywords)
    if waiting:
        lines.append(f"{waiting} skills have no keywords yet: /find-skill --keywords")
    return lines


def read_stream(output, failure="the call gave no result line"):
    """(answer, tokens, cost in USD, stops) from the streamed output of one call.

    The answer is the text of every `assistant` line, in order. Every text but the
    last non-empty one loses its last line: the safety filter may have cut it.
    """
    texts, result = [], None
    for line in output.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        if event.get("type") == "assistant":
            content = (event.get("message") or {}).get("content") or []
            texts.append("".join(
                part.get("text") or "" for part in content if isinstance(part, dict) and part.get("type") == "text"))
        elif event.get("type") == "result":
            result = event
    if result is None:
        raise ModelError(failure)
    if result.get("is_error"):
        raise ModelError(str(result.get("result") or result.get("subtype"))[:300])
    texts = [text.strip() for text in texts if text.strip()]
    whole = ["\n".join(text.splitlines()[:-1]) for text in texts[:-1]] + texts[-1:]
    usage = result.get("usage") or {}
    tokens = sum(usage.get(key, 0) for key in (
        "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    return "\n".join(whole), tokens, result.get("total_cost_usd", 0.0), result.get("safety_stops") or 0


def ask_model(prompt):
    """One headless Sonnet call without tools. Returns (answer, tokens, cost in USD, stops)."""
    command = [
        shutil.which("claude") or "claude", "-p", "--model", "sonnet", "--output-format", "stream-json",
        "--verbose", "--system-prompt", KEYWORDS_SYSTEM_PROMPT, "--tools", "", "--strict-mcp-config",
        "--disable-slash-commands",
    ]
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input=prompt, capture_output=True, encoding="utf-8", cwd=empty)
    failure = (done.stderr or done.stdout or "").strip()[:300] or f"claude exited with {done.returncode}"
    return read_stream(done.stdout or "", failure)


def parse_answer(answer, batch):
    """({name: keywords} for the accepted lines, the unknown names in the answer)."""
    names = {entry.name for entry in batch}
    accepted, unknown = {}, []
    for line in answer.splitlines():
        name, colon, rest = line.strip().strip("`").partition(":")
        name = name.strip()
        if not colon or not name:
            continue
        if name not in names:
            if re.fullmatch(r"[\w./-]+", name):  # `/` for a `<group>/<sub>` name.
                unknown.append(name)
            continue
        keywords = []
        for keyword in rest.split(","):
            keyword = KEYWORD_NUMBER.sub("", keyword.strip()).replace("(", " ").replace(")", " ")
            keyword = " ".join(keyword.lower().split())
            if keyword and keyword not in keywords:
                keywords.append(keyword)
        if len(keywords) >= MIN_KEYWORDS:
            accepted[name] = tuple(keywords)
    return accepted, unknown


def fill_keywords(library, ask=None, out=print):
    """Fills every skill that has no keywords, in batches. Returns the names still empty.

    The skills that are empty after the batches are asked once more, in smaller ones.
    """
    ask = ask or ask_model
    stamp, entries = load(library)
    index = Path(library) / INDEX_NAME
    empty = [entry for entry in entries if not entry.keywords]
    total_tokens, total_cost = 0, 0.0
    failed = False
    for label, size in (("batch", BATCH_SIZE), ("retry", RETRY_BATCH_SIZE)):
        waiting = [entry for entry in entries if not entry.keywords]
        batches = [waiting[i:i + size] for i in range(0, len(waiting), size)]
        for number, batch in enumerate(batches, 1):
            prompt = KEYWORDS_PROMPT + "\n".join(f"{entry.name}: {entry.description}" for entry in batch) + "\n"
            try:
                answer, tokens, cost, stops = ask(prompt)
            except ModelError as error:
                out(f"{label} {number}/{len(batches)}: stopped, the model call failed: {error}")
                failed = True
                break
            accepted, unknown = parse_answer(answer, batch)
            entries = [entry._replace(keywords=accepted.get(entry.name, entry.keywords)) for entry in entries]
            write_index(index, stamp, entries)
            total_tokens += tokens
            total_cost += cost
            out(f"{label} {number}/{len(batches)}: {len(accepted)} of {len(batch)} skills filled, "
                f"{tokens:,} tokens, ${cost:.2f}")
            if stops:
                out(f"  the safety filter stopped this answer {stops} {'time' if stops == 1 else 'times'}")
            if unknown:
                out(f"  refused, not in the batch: {', '.join(unknown)}")
        if failed:
            break
    still_empty = [entry.name for entry in entries if not entry.keywords]
    out(f"{len(empty) - len(still_empty)} skills filled, {total_tokens:,} tokens, ${total_cost:.2f}")
    if still_empty:
        out(f"{len(still_empty)} skills still have no keywords: {', '.join(still_empty)}")
    return still_empty


def main(argv):
    parser = argparse.ArgumentParser(description="Search the skill library by keywords.")
    parser.add_argument("--library", default=Path.home() / ".claude" / "skills-archive")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("search").add_argument("words", nargs="+")
    commands.add_parser("keywords")
    args = parser.parse_args(argv[1:])
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if args.command == "keywords":
            fill_keywords(args.library, out=lambda line: print(line, flush=True))
        else:
            print("\n".join(search_output(load(args.library)[1], args.words)))
    except FileNotFoundError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
