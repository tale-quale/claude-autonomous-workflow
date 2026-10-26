"""Move closed items from TODO.md to TODO_DONE.md, word for word.

A closed item is a top-level item whose first line starts with "- [x]" or
"- [X]". After a move it removes the HANDOVER.md section of each closed item
of ## Now, and deletes that file when no section is left. Then it runs
cut_log.py on the decision log and prints its line. Run it from the project
root:

    python move_done.py [--dir PROJECT] [--dry-run]

Exit codes: 0 moved or nothing to move; 1 safety check failed, nothing written,
or a HANDOVER.md section names two items, or the cut failed; 2 no TODO.md.
Design: ~/.claude/docs/epics/todo-done-split.md; HANDOVER.md:
~/.claude/docs/epics/one-item-sessions.md.
"""

import argparse
import contextlib
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cut_log  # noqa: E402

HEADER = """\
# TODO_DONE

Closed items, moved here from TODO.md word for word, newest last. Headings name
the TODO.md section an item came from. This is history, not the current truth:
when it disagrees with the code, docs/epics/ or the decision log, those win.
Search it by keyword and read only the matching item. Never read it whole.

"""
KEPT_SECTIONS = (b"## Now", b"## Discovered")
HANDOVER = "HANDOVER.md"


@dataclass
class Section:
    heading: bytes | None  # the "## " line; None for the text above the first one
    start: int
    end: int
    items: list[range] = field(default_factory=list)


@dataclass
class Chunk:
    """Lines that move together: one ticked item, or a whole section they empty."""

    heading: bytes | None
    lines: range
    items: list[int]  # first line of each moved item
    whole_section: bool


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


def heading_key(line: bytes | None) -> bytes | None:
    return None if line is None else line.rstrip()


def is_ticked(line: bytes) -> bool:
    return line.startswith((b"- [x]", b"- [X]"))


def parse(lines: list[bytes]) -> list[Section]:
    """An item is a column-0 "- " line plus every indented or blank line after it."""
    sections = [Section(None, 0, len(lines))]
    item_start = None
    for i, line in enumerate(lines):
        if item_start is not None:
            if not line.strip() or line.startswith((b" ", b"\t")):
                continue
            sections[-1].items.append(range(item_start, i))
            item_start = None
        if line.startswith(b"## "):
            sections[-1].end = i
            sections.append(Section(line, i, len(lines)))
        elif line.startswith(b"- "):
            item_start = i
    if item_start is not None:
        sections[-1].items.append(range(item_start, len(lines)))
    return sections


def item_texts(lines: list[bytes]) -> list[bytes]:
    return [
        b"".join(lines[item.start : item.stop])
        for section in parse(lines)
        for item in section.items
    ]


def plan(lines: list[bytes]) -> list[Chunk]:
    """Every ticked item, in file order. A section they leave without items
    moves whole, unless it is ## Now or ## Discovered."""
    chunks = []
    for section in parse(lines):
        ticked = [item for item in section.items if is_ticked(lines[item.start])]
        if not ticked:
            continue
        starts = [item.start for item in ticked]
        emptied = len(ticked) == len(section.items)
        if emptied and heading_key(section.heading) not in (None, *KEPT_SECTIONS):
            span = range(section.start, section.end)
            chunks.append(Chunk(section.heading, span, starts, True))
        else:
            chunks += [Chunk(section.heading, item, [item.start], False) for item in ticked]
    return chunks


def header(eol: bytes) -> bytes:
    return HEADER.encode("utf-8").replace(b"\n", eol)


def last_heading(data: bytes) -> bytes | None:
    headings = [line for line in split_lines(data) if line.startswith(b"## ")]
    return heading_key(headings[-1]) if headings else None


def render(lines, chunks, done, eol):
    """Return the new TODO.md, and the text to append to TODO_DONE.md as
    (kind, bytes) segments. Kind "moved" holds bytes taken from TODO.md;
    "header", "heading" and "break" are the few bytes the script adds."""
    moving = {i for chunk in chunks for i in chunk.lines}
    new_todo = b"".join(line for i, line in enumerate(lines) if i not in moving)

    segments = []
    if done is None:
        segments.append(("header", header(eol)))
        previous = None
    else:
        if done and not done.endswith(b"\n"):
            segments.append(("break", eol))
        previous = last_heading(done)
    for chunk in chunks:
        key = heading_key(chunk.heading)
        if key is not None and key != previous and not chunk.whole_section:
            segments.append(("heading", chunk.heading.rstrip(b"\r\n") + eol))
        if key is not None:
            previous = key
        text = b"".join(lines[i] for i in chunk.lines)
        segments.append(("moved", text))
        if not text.endswith(b"\n"):
            segments.append(("break", eol))
    return new_todo, segments


def safety_check(lines, chunks, new_todo, segments, done, eol) -> list[str]:
    problems = []

    # Every line of TODO.md is kept or moved, in order, byte for byte.
    moving = {i for chunk in chunks for i in chunk.lines}
    kept = split_lines(new_todo)
    moved = split_lines(b"".join(text for kind, text in segments if kind == "moved"))
    k = m = 0
    for i, line in enumerate(lines):
        if i in moving:
            ok = m < len(moved) and moved[m] == line
            m += 1
        else:
            ok = k < len(kept) and kept[k] == line
            k += 1
        if not ok:
            problems.append(f"line {i + 1} of TODO.md would be lost or changed")
            break
    else:
        if k != len(kept) or m != len(moved):
            problems.append("the output holds lines that TODO.md does not have")

    # The only added bytes: the header of a new file, copied headings, and line
    # breaks that end a moved item or the old end of TODO_DONE.md.
    headings = {heading_key(line) for line in lines if line.startswith(b"## ")}
    for n, (kind, text) in enumerate(segments):
        before = segments[n - 1] if n else None
        if kind == "moved":
            continue
        if kind == "header":
            ok = n == 0 and done is None and text == header(eol)
        elif kind == "heading":
            ok = text.endswith(eol) and text.count(b"\n") == 1 and heading_key(text) in headings
        elif kind == "break":
            ends_item = before is not None and before[0] == "moved" and not before[1].endswith(b"\n")
            ends_done = n == 0 and bool(done) and not done.endswith(b"\n")
            ok = text == eol and (ends_item or ends_done)
        else:
            ok = False
        if not ok:
            problems.append(f"unexpected {kind} for TODO_DONE.md: {text[:60]!r}")
    if done is None and (not segments or segments[0][0] != "header"):
        problems.append("a new TODO_DONE.md would have no header")

    # Parsing the new TODO.md again finds no ticked item and the same open items.
    new_items = item_texts(kept)
    if any(is_ticked(text) for text in new_items):
        problems.append("TODO.md would still hold a ticked item")
    if new_items != [text for text in item_texts(lines) if not is_ticked(text)]:
        problems.append("an open item would change, move or disappear")
    return problems


def replace_file(path: Path, data: bytes, mode_from: Path) -> None:
    """Write through a temporary file in the same folder, then os.replace."""
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        shutil.copymode(mode_from, tmp)
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def clean(text: str) -> str:
    """A HANDOVER.md heading or an item's first line, as the match compares them:
    no ** or backticks, each run of white space one space, and no dots, colons
    or spaces at the end."""
    return " ".join(text.replace("**", "").replace("`", "").split()).rstrip(". :")


def names(heading: str, head: str) -> bool:
    """Whether a HANDOVER.md heading, the text after "## ", names an item, given
    the item's first line without its box. An empty heading names nothing."""
    key = clean(heading)
    return bool(key) and clean(head).startswith(key)


def now_items(lines: list[bytes]) -> list[tuple[str, bool]]:
    """Each boxed item of ## Now: its first line without the box, and whether it is ticked."""
    return [
        (lines[item.start][5:].decode("utf-8", "replace"), is_ticked(lines[item.start]))
        for section in parse(lines)
        if heading_key(section.heading) == b"## Now"
        for item in section.items
        if lines[item.start].startswith(b"- [ ]") or is_ticked(lines[item.start])
    ]


def handover_sections(lines: list[bytes]) -> list[range]:
    """Each section of HANDOVER.md: its "## " line and every line up to the next one."""
    starts = [i for i, line in enumerate(lines) if line.startswith(b"## ")]
    return [range(start, end) for start, end in zip(starts, starts[1:] + [len(lines)])]


def update_handover(root: Path, lines: list[bytes]) -> int:
    """Remove the HANDOVER.md section of each closed item of ## Now, given the
    lines of TODO.md before the move, and delete the file when no section is
    left. Every other byte stays. Return 1 when a section names two items of
    ## Now, closed or open: it stays, as the match cannot tell which is its own."""
    path = root / HANDOVER
    if not path.is_file():
        return 0
    items = now_items(lines)
    old = split_lines(path.read_bytes())
    sections = handover_sections(old)
    gone, changes, warnings, errors = [], [], [], []
    for section in sections:
        heading = old[section.start][3:].decode("utf-8", "replace").strip()
        named = [ticked for head, ticked in items if names(heading, head)]
        if len(named) > 1:
            errors.append(f"error: the HANDOVER.md section {heading} names {len(named)} items of ## Now, so it stays")
        elif named == [True]:
            gone.append(section)
            changes.append(f"HANDOVER.md: removed the section {heading}")
        elif not named:
            warnings.append(f"warning: HANDOVER.md holds a section for no open item: {heading}")
    if gone and len(gone) == len(sections):
        path.unlink()
        changes.append("HANDOVER.md: deleted, no section is left")
    elif gone:
        removed = {i for section in gone for i in section}
        replace_file(path, b"".join(line for i, line in enumerate(old) if i not in removed), path)
    for line in changes:
        print(line)
    for line in warnings + errors:
        print(line, file=sys.stderr)
    return 1 if errors else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Move ticked items from TODO.md to TODO_DONE.md.")
    parser.add_argument("--dir", default=".", help="project folder with TODO.md (default: current)")
    parser.add_argument("--dry-run", action="store_true", help="print what would move, write nothing")
    args = parser.parse_args(argv)

    root = Path(args.dir)
    todo_path, done_path = root / "TODO.md", root / "TODO_DONE.md"
    if not todo_path.is_file():
        print(f"no TODO.md in {root.resolve()}", file=sys.stderr)
        return 2
    data = todo_path.read_bytes()
    lines = split_lines(data)
    chunks = plan(lines)
    if not chunks:
        print("nothing to move")
        return 0

    done = done_path.read_bytes() if done_path.exists() else None
    eol = line_ending(data)
    new_todo, segments = render(lines, chunks, done, eol)
    problems = safety_check(lines, chunks, new_todo, segments, done, eol)
    if problems:
        print("safety check failed, nothing written:", file=sys.stderr)
        for problem in problems:
            print(f"  {problem}", file=sys.stderr)
        return 1

    report = [
        lines[i].rstrip(b"\r\n").decode("utf-8", "replace")[:80]
        for chunk in chunks
        for i in chunk.items
    ]
    count = len(report)
    items = f"{count} item{'' if count == 1 else 's'}, {len(data) - len(new_todo):,} bytes"
    if args.dry_run:
        report.append(f"dry run, nothing written: {items} would move; TODO.md would be {len(new_todo):,} bytes")
    else:
        appended = b"".join(text for _, text in segments)
        replace_file(done_path, (done or b"") + appended, done_path if done is not None else todo_path)
        replace_file(todo_path, new_todo, todo_path)
        report.append(f"moved {items}; TODO.md is now {len(new_todo):,} bytes")
    print("\n".join(report))
    if args.dry_run:
        return 0
    code = update_handover(root, lines)
    if not (root / cut_log.LOG).is_file():
        return code
    # The moved items no longer name their decisions, so those can be cut now.
    cut_code, line = cut_log.cut(root)
    print(line, file=sys.stderr if cut_code else sys.stdout)
    return cut_code or code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
