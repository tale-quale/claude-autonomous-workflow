"""Cut done phases in PLAN.md down to their heading and their links.

A phase is a "## " heading and the lines up to the next one. It is done when
its heading ends with "· done" or "· done <date>". A phase is cut only when
the committed PLAN.md holds every line of its body, so git can give the text
back. Run it from the project root:

    python cut_plan.py [--dir PROJECT] [--dry-run]

Exit codes: 0 cut or nothing to cut; 1 the file could not be written, nothing
changed. Design: docs/epics/plan-cut.md in the workflow repo.
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cut_log import is_blank, line_ending, replace_file, split_lines  # noqa: E402

PLAN = "PLAN.md"
MAX_LINES = 150  # the rule: under this

DONE = re.compile(r"· done(?: \d{4}-\d{2}-\d{2})?\s*$".encode())
# The text may wrap over two lines. Text and target may hold one inner pair.
LINK = re.compile(
    rb"\[((?:[^\[\]]|\[[^\[\]]*\])+)\]"
    rb"\(((?:[^()\r\n]|\([^()\r\n]*\))+)\)"
)


def committed_plan(root: Path) -> bytes | None:
    """The plan in the last commit; None with no git, no repo or no tracked plan."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "show", f"HEAD:./{PLAN}"],
            capture_output=True,
            check=False,
        )
    except OSError:
        return None
    return result.stdout if result.returncode == 0 else None


def short_body(body: list[bytes], eol: bytes, last: bool) -> list[bytes] | None:
    """The links of a phase as a list, or None when it has no link."""
    links = {}
    for text, target in LINK.findall(b"".join(body)):
        links.setdefault(target, b" ".join(text.split()))
    if not links:
        return None
    rows = [b"- [" + text + b"](" + target + b")" + eol for target, text in links.items()]
    return [eol, *rows] if last else [eol, *rows, eol]


def cut(root: Path, dry_run: bool = False) -> tuple[int, str]:
    path = root / PLAN
    if not path.is_file():
        return 0, ""
    data = path.read_bytes()
    lines = split_lines(data)
    eol = line_ending(data)
    committed = {line.rstrip() for line in split_lines(committed_plan(root) or b"")}

    starts = [i for i, line in enumerate(lines) if line.startswith(b"## ")]
    ends = [*starts[1:], len(lines)]
    new_lines = lines[: starts[0]] if starts else lines
    count = 0
    for start, end in zip(starts, ends):
        body = lines[start + 1 : end]
        if DONE.search(lines[start]):
            new = short_body(body, eol, last=end == len(lines))
            in_git = all(is_blank(line) or line.rstrip() in committed for line in body)
            if new and new != body and in_git:
                body = new
                count += 1
        new_lines = [*new_lines, lines[start], *body]

    report = []
    if count:
        phases = f"{count} done phase{'' if count == 1 else 's'}"
        report.append(f"{PLAN}: cut {phases}, {len(lines)} to {len(new_lines)} lines")
        if dry_run:
            report[0] += " (dry run, nothing written)"
        else:
            try:
                replace_file(path, b"".join(new_lines))
            except OSError as error:
                return 1, f"{PLAN}: nothing written, {error}"
    if len(new_lines) >= MAX_LINES:
        report.append(f"{PLAN} has {len(new_lines)} lines; the rule says under {MAX_LINES}")
    return 0, "; ".join(report)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cut done phases in PLAN.md.")
    parser.add_argument("--dir", default=".", help="project folder (default: current)")
    parser.add_argument("--dry-run", action="store_true", help="print the counts, write nothing")
    args = parser.parse_args(argv)

    code, report = cut(Path(args.dir), args.dry_run)
    if report:
        print(report, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
