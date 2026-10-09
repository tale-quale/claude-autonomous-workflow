"""Cut closed decisions in docs/epics/decision-log.md down to their short form.

A decision block is a heading whose text starts with an ID, D<number> or
ADR-<number>. A closed one keeps its heading, its "**Short:**" paragraph and
any "Superseded by" line. Run it from the project root:

    python cut_log.py [--dir PROJECT] [--dry-run] [--add-shorts FILE]

Exit codes: 0 cut or nothing to cut; 1 the file could not be written safely,
nothing written. Design: docs/epics/decision-log-cut.md in the workflow repo.
"""

import argparse
import contextlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

LOG = "docs/epics/decision-log.md"
SHORT = b"**Short:**"
SUPERSEDED = b"Superseded by"
EPIC = b"Epic:"
MAX_RANGE = 1000

HEADING = re.compile(rb"^(#{1,6})[ \t]+(.*)")
HEADING_ID = re.compile(rb"^(D|ADR-)(\d+)(?![A-Za-z0-9])")
TODO_ID = re.compile(
    r"(?<![A-Za-z0-9])(D|ADR-)(\d+)"
    r"(?:\s*[-–—]\s*(D|ADR-)(\d+))?(?![A-Za-z0-9])"
)


@dataclass
class Heading:
    line: int
    level: int
    id: tuple[str, int] | None  # ("D", 27) or ("ADR-", 1); None when not a decision


@dataclass
class Block:
    """One decision: its heading and every line up to the next heading of the
    same or a higher level."""

    id: tuple[str, int]
    start: int
    end: int
    parent: int | None  # line of the nearest heading of a higher level


def split_lines(data: bytes) -> list[bytes]:
    """Split on LF. Every line keeps its own ending, CRLF or LF."""
    parts = data.split(b"\n")
    lines = [part + b"\n" for part in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def line_ending(data: bytes) -> bytes:
    end = data.find(b"\n")
    return b"\r\n" if end > 0 and data[end - 1 : end] == b"\r" else b"\n"


def bare(line: bytes) -> bytes:
    return line.rstrip(b"\r\n")


def is_blank(line: bytes) -> bool:
    return not line.strip()


def id_text(key: tuple[str, int]) -> str:
    return f"{key[0]}{key[1]}"


def headings(lines: list[bytes]) -> list[Heading]:
    """Every heading outside a code fence."""
    found = []
    fence = None
    for i, line in enumerate(lines):
        mark = line.lstrip()[:3]
        if mark in (b"```", b"~~~"):
            if fence is None:
                fence = mark
            elif fence == mark:
                fence = None
            continue
        match = None if fence else HEADING.match(line)
        if not match:
            continue
        id_match = HEADING_ID.match(match.group(2))
        key = (id_match.group(1).decode(), int(id_match.group(2))) if id_match else None
        found.append(Heading(i, len(match.group(1)), key))
    return found


def blocks(lines: list[bytes]) -> list[Block]:
    found = []
    heads = headings(lines)
    for n, head in enumerate(heads):
        if head.id is None:
            continue
        end = next((h.line for h in heads[n + 1 :] if h.level <= head.level), len(lines))
        parent = next((h.line for h in reversed(heads[:n]) if h.level < head.level), None)
        found.append(Block(head.id, head.line, end, parent))
    # A decision inside another decision's block is one of its parts, not a block.
    top = []
    for block in found:
        if not top or block.start >= top[-1].end:
            top.append(block)
    return top


def paragraph(lines: list[bytes], start: int, end: int) -> int:
    """The line after the paragraph that starts at `start`."""
    i = start
    while i < end and not is_blank(lines[i]):
        i += 1
    return i


def short_start(lines: list[bytes], block: Block) -> int | None:
    """The first line of the Short paragraph: it sits directly under the heading."""
    i = block.start + 1
    while i < block.end and is_blank(lines[i]):
        i += 1
    return i if i < block.end and lines[i].startswith(SHORT) else None


def cut_form(lines: list[bytes], block: Block, short: int, eol: bytes) -> list[bytes]:
    """The heading, the Short paragraph, any Superseded line, the blank lines
    that closed the block."""
    short_end = paragraph(lines, short, block.end)
    kept = [lines[block.start], eol, *lines[short:short_end]]
    i = short_end
    while i < block.end:
        if lines[i].startswith(SUPERSEDED):
            stop = paragraph(lines, i, block.end)
            kept += [eol, *lines[i:stop]]
            i = stop
        else:
            i += 1
    tail = block.end
    while tail > short_end and is_blank(lines[tail - 1]):
        tail -= 1
    return kept + lines[tail : block.end]


def todo_ids(text: str) -> set[tuple[str, int]]:
    """Every ID that TODO.md names. A range names all its numbers."""
    named = set()
    for first, low, last, high in TODO_ID.findall(text):
        low_number = int(low)
        named.add((first, low_number))
        if not last:
            continue
        high_number = int(high)
        named.add((last, high_number))
        if first == last and 0 < high_number - low_number <= MAX_RANGE:
            named.update((first, n) for n in range(low_number, high_number + 1))
    return named


def committed_log(root: Path) -> bytes | None:
    """The log in the last commit; None with no git, no repo or no tracked log."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "show", f"HEAD:./{LOG}"],
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    return result.stdout if result.returncode == 0 else None


def searchable(lines: list[bytes]) -> bytes:
    return b"\n" + b"\n".join(bare(line) for line in lines) + b"\n"


def is_committed(part: list[bytes], head: bytes) -> bool:
    """True when the lines stand in the last commit, word for word. Line
    endings and the blank lines after the text don't count."""
    while part and is_blank(part[-1]):
        part = part[:-1]
    return searchable(part) in head


def replace_file(path: Path, data: bytes) -> None:
    """Write through a temporary file in the same folder, then os.replace."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        shutil.copymode(path, tmp)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def text_lines(lines: list[bytes]) -> list[bytes]:
    return [line for line in lines if not is_blank(line)]


def lost_decisions(old: list[bytes], new: list[bytes]) -> bool:
    """True when a decision, or a Short paragraph, would disappear."""
    def state(lines):
        return [(b.id, short_start(lines, b) is not None) for b in blocks(lines)]

    before, after = state(old), state(new)
    return len(before) != len(after) or any(
        was[0] != now[0] or (was[1] and not now[1]) for was, now in zip(before, after)
    )


def write_log(path: Path, old: list[bytes], new: list[bytes], added: list[bytes]) -> str | None:
    """Check the new text and write it. Returns the problem, or None."""
    if lost_decisions(old, new):
        return "a decision or its Short paragraph would be lost"
    # Apart from blank lines and the added paragraphs, every new line is an old
    # line, in the old order.
    rest = iter(text_lines(old))
    extra = set(added)
    for line in text_lines(new):
        if line not in extra and not any(line == old_line for old_line in rest):
            return "the new text holds a line that the log does not have"
    try:
        replace_file(path, b"".join(new))
    except OSError as error:
        return str(error)
    return None


def session_text(lines, all_blocks, done, head, eol) -> dict[int, tuple[int, list[bytes]]]:
    """The text between a parent heading and its first decision, for every
    parent whose decisions are all in short form. Maps the first line of that
    text to its end and to what stays: the Epic line."""
    found = {}
    for n, block in enumerate(all_blocks):
        parent = block.parent
        if parent is None or (n > 0 and all_blocks[n - 1].start > parent):
            continue  # no parent, or not the first decision after it
        if HEADING.match(lines[parent]).group(1) == b"#":
            continue  # under the title of the file stands its intro, not a session
        children = [b for b in all_blocks if b.parent == parent]
        if any(b.start not in done for b in children):
            continue
        zone = lines[parent + 1 : block.start]
        kept = [line for line in zone if line.startswith(EPIC)]
        new_zone = [eol, *kept, eol] if kept else [eol]
        if [bare(line) for line in new_zone] == [bare(line) for line in zone]:
            continue
        if not text_lines(zone) or not is_committed([lines[parent], *zone], head):
            continue
        found[parent + 1] = (block.start, new_zone)
    return found


def cut(root: Path, dry_run: bool = False) -> tuple[int, str]:
    path = root / LOG
    if not path.is_file():
        return 0, f"decision log: no {LOG}, nothing to cut"
    committed = committed_log(root)
    if committed is None:
        return 0, "decision log: not in a git commit, nothing to cut"

    data = path.read_bytes()
    lines = split_lines(data)
    eol = line_ending(data)
    head = searchable(split_lines(committed))
    todo_path = root / "TODO.md"
    named = todo_ids(todo_path.read_text("utf-8", "replace")) if todo_path.is_file() else set()

    all_blocks = blocks(lines)
    replaced = {}  # first line of a cut block -> (end, the lines that stay)
    done = set()  # blocks in short form after this run
    kept = {"named in TODO.md": 0, "not committed": 0, "without Short": 0}
    for block in all_blocks:
        short = short_start(lines, block)
        if short is None:
            kept["without Short"] += 1
            continue
        old = lines[block.start : block.end]
        new = cut_form(lines, block, short, eol)
        if len(b"".join(new)) >= len(b"".join(old)):
            # Already short. While TODO.md names it, its session text stays.
            if block.id not in named:
                done.add(block.start)
        elif block.id in named:
            kept["named in TODO.md"] += 1
        elif not is_committed(old, head):
            kept["not committed"] += 1
        else:
            replaced[block.start] = (block.end, new)
            done.add(block.start)

    count = len(replaced)
    sessions = session_text(lines, all_blocks, done, head, eol)
    replaced.update(sessions)
    new_lines = []
    i = 0
    while i < len(lines):
        if i in replaced:
            i, part = replaced[i]
            new_lines += part
        else:
            new_lines.append(lines[i])
            i += 1

    reasons = ", ".join(f"{n} {reason}" for reason, n in kept.items() if n)
    report = f"decision log: cut {count}"
    if sessions:
        report += f", {len(sessions)} session text"
    if reasons:
        report += f"; kept {reasons}"
    if dry_run:
        return 0, report + " (dry run, nothing written)"
    if replaced:
        problem = write_log(path, lines, new_lines, [])
        if problem:
            return 1, f"decision log: nothing written, {problem}"
    return 0, report


def add_shorts(root: Path, shorts_file: Path, dry_run: bool = False) -> tuple[int, str]:
    path = root / LOG
    refused = "decision log: nothing written, "
    if not path.is_file():
        return 1, refused + f"no {LOG}"
    try:
        rows = shorts_file.read_text("utf-8-sig").splitlines()
    except (OSError, UnicodeDecodeError) as error:
        return 1, refused + str(error)

    data = path.read_bytes()
    lines = split_lines(data)
    eol = line_ending(data)
    by_id = {}
    for block in blocks(lines):
        by_id.setdefault(block.id, []).append(block)

    texts = {}
    for n, row in enumerate(rows, 1):
        if not row.strip():
            continue
        name, tab, text = row.partition("\t")
        name, text = name.strip(), text.strip()
        if not tab or not text:
            return 1, refused + f"line {n} has no tab or no text"
        match = HEADING_ID.match(name.encode())
        key = (match.group(1).decode(), int(match.group(2))) if match and match.end() == len(name.encode()) else None
        if key not in by_id:
            return 1, refused + f"line {n}: unknown ID {name}"
        if key in texts:
            return 1, refused + f"line {n}: {name} comes twice"
        if any(short_start(lines, block) is not None for block in by_id[key]):
            return 1, refused + f"line {n}: {name} already has a Short paragraph"
        texts[key] = SHORT + b" " + text.encode("utf-8") + eol

    inserts = {}  # heading line -> (first line of the old text under it, new lines)
    for key, text in texts.items():
        for block in by_id[key]:
            body = block.start + 1
            while body < block.end and is_blank(lines[body]):
                body += 1
            inserts[block.start] = (body, [eol, text, eol])
    new_lines = []
    i = 0
    while i < len(lines):
        new_lines.append(lines[i])
        if i in inserts:
            i, part = inserts[i]
            new_lines += part
        else:
            i += 1

    missing = [
        id_text(key)
        for key, found in by_id.items()
        if key not in texts and any(short_start(lines, block) is None for block in found)
    ]
    count = len(texts)
    report = f"decision log: added {count} Short paragraph{'' if count == 1 else 's'}"
    if missing:
        report += "; no line for " + ", ".join(missing)
    if dry_run:
        return 0, report + " (dry run, nothing written)"
    if inserts:
        problem = write_log(path, lines, new_lines, list(texts.values()))
        if problem:
            return 1, refused + problem
    return 0, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cut closed decisions in the decision log.")
    parser.add_argument("--dir", default=".", help="project folder (default: current)")
    parser.add_argument("--dry-run", action="store_true", help="print the counts, write nothing")
    parser.add_argument("--add-shorts", metavar="FILE", help="put Short paragraphs in; one <ID><tab><text> per line")
    args = parser.parse_args(argv)

    root = Path(args.dir)
    if args.add_shorts:
        code, report = add_shorts(root, Path(args.add_shorts), args.dry_run)
    else:
        code, report = cut(root, args.dry_run)
    print(report, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
