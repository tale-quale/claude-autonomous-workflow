"""Do the new tests of past commits fail on the code from before their commit?

    python red-first-measure.py <project folder> unittest|pytest

Design: agent-skills-ideas.md, Part 3. The project is only read (git log, archive, show);
everything runs in temp folders. Progress goes to stderr, the result to stdout.
"""

import ast
import io
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from pathlib import Path, PurePosixPath

COMMITS = 30
SECONDS = 120
LISTED = 40
RESULTS = ("passed", "failed", "error", "did not load", "skipped")
ENV = {k: v for k, v in os.environ.items() if k != "PYTHONPATH"}
ENV |= {"COLUMNS": "2000", "PYTHONIOENCODING": "utf-8"}  # wide: pytest cuts its reasons


def git(project, *args):
    done = subprocess.run(["git", "-C", str(project), *args], capture_output=True, check=True)
    return done.stdout


def is_test_file(path):
    p = PurePosixPath(path)
    return p.suffix == ".py" and (p.name.startswith("test_") or "tests" in p.parts[:-1])


def test_functions(source):
    """{"Class.test_x" or "test_x": dump of its body} of one file."""
    found = {}

    def walk(body, prefix):
        for node in body:
            if isinstance(node, ast.ClassDef):
                walk(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if node.name.startswith("test"):
                    found[prefix + node.name] = ast.dump(ast.Module(node.body, []))

    walk(ast.parse(source).body, "")
    return found


def changed_files(project, commit):
    raw = git(project, "diff-tree", "-r", "--root", "--no-commit-id", "--name-status",
              "--no-renames", "-z", commit).decode()
    parts = raw.split("\0")[:-1]
    return [(status, path) for status, path in zip(parts[::2], parts[1::2])
            if path.endswith(".py")]


def new_tests(project, commit, files):
    """(new test functions as (path, name), the renamed ones among them)."""
    new, gone = {}, set()
    for status, path in files:
        if not is_test_file(path):
            continue
        after = {} if status == "D" else test_functions(git(project, "show", f"{commit}:{path}"))
        before = {} if status == "A" else test_functions(git(project, "show", f"{commit}~1:{path}"))
        new |= {(path, name): body for name, body in after.items() if name not in before}
        gone |= {body for name, body in before.items() if name not in after}
    return list(new), {test for test, body in new.items() if body in gone}


def pick_commits(project):
    picked = []
    log = git(project, "log", "--no-merges", "--format=%h%x09%p%x09%s", "--", "*.py").decode()
    for line in log.splitlines():
        commit, parent, subject = line.split("\t", 2)
        files = changed_files(project, commit)
        if not parent or not any(not is_test_file(path) for _, path in files):
            continue
        new, renamed = new_tests(project, commit, files)
        if new:
            picked.append((commit, subject, files, new, renamed))
        if len(picked) == COMMITS:
            break
    return picked


def run(command, folder, seconds):
    """(output, whether the time limit cut it). Output goes to a file, so that a
    grandchild that lives on cannot hold a pipe open."""
    with tempfile.TemporaryFile() as out:
        child = subprocess.Popen(command, cwd=folder, env=ENV, stdin=subprocess.DEVNULL,
                                 stdout=out, stderr=subprocess.STDOUT)
        try:
            child.wait(max(seconds, 1))
            cut = False
        except subprocess.TimeoutExpired:
            cut = True
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)],
                               capture_output=True)
            else:
                child.kill()
            child.wait()
        out.seek(0)
        return out.read().decode("utf-8", "replace").replace("\r\n", "\n"), cut


def loads_from(python, module, folder, temp):
    """None when `module` loads from the temp folder, else the reason."""
    code = f"import importlib; print('FILE', importlib.import_module({module!r}).__file__)"
    if not folder.is_dir():
        return "its folder is not in the old code"
    out, _ = run([python, "-c", code], folder, 60)
    found = re.findall(r"^FILE (.+)$", out, re.M)
    if not found:
        return f"{module} does not import: {(out.strip().splitlines() or ['no output'])[-1]}"
    if not Path(found[-1]).resolve().is_relative_to(temp.resolve()):
        return f"{module} loads from {found[-1]}"
    return None


def run_unittest(python, temp, path, names, seconds):
    file = temp / path
    ids = {f"{file.stem}.{name}": name for name in names}
    out, cut = run([python, "-m", "unittest", "-v", *ids], file.parent, seconds)
    if "unittest.loader._FailedTest" in out:
        return dict.fromkeys(names, "did not load")
    results = {}

    def mark(where, result):
        for test_id, name in ids.items():
            if test_id == where or test_id.startswith(where + "."):
                results[name] = result

    # The live lines: "test_x (module.Class.test_x) ... ok", a docstring may stand between.
    where = None
    for line in out.split("\n======")[0].splitlines():
        head = re.match(r"\w+ \(([\w.]+)\)", line)
        where = head.group(1) if head else where
        if where and re.search(r"(^|\.\.\. )ok$", line):
            mark(where, "passed")
        elif where and "... skipped" in line:
            mark(where, "skipped")
    for kind, where in re.findall(r"^(FAIL|ERROR): \w+ \(([\w.]+)\)", out, re.M):
        if results.get(ids.get(where)) != "error":
            mark(where, "failed" if kind == "FAIL" else "error")
    if cut:
        print(f"  time limit: {path}", file=sys.stderr)
    return {name: results.get(name, "error") for name in names}


def run_pytest(python, temp, path, names, seconds):
    ids = {f"{path}::{name.replace('.', '::')}": name for name in names}
    out, cut = run([python, "-m", "pytest", "-q", "-rA", "--tb=no", "-p", "no:cacheprovider",
                    *ids], temp, seconds)
    if cut:
        print(f"  time limit: {path}", file=sys.stderr)
        return dict.fromkeys(names, "error")
    if re.search(rf"^ERROR {re.escape(path)}( - |$)", out, re.M) or "ERROR: not found" in out:
        return dict.fromkeys(names, "did not load")
    seen = {name: set() for name in names}
    for kind, rest in re.findall(r"^(PASSED|FAILED|ERROR) (.+)$", out, re.M):
        for test_id, name in ids.items():
            if re.match(re.escape(test_id) + r"(\[| |$)", rest):
                asserted = re.search(r" - (AssertionError|assert |Failed: )", rest)
                seen[name].add("passed" if kind == "PASSED" else
                               "failed" if kind == "FAILED" and asserted else "error")
    if not re.search(r"\b(passed|failed|skipped|deselected|errors?)\b.* in [\d.]+s", out):
        print(f"  no summary: {path}: {out[-300:]}", file=sys.stderr)
        return dict.fromkeys(names, "error")
    # A test with parameters takes its reddest result. No line at all: skipped or deselected.
    return {name: next((r for r in ("error", "failed", "passed") if r in kinds), "skipped")
            for name, kinds in seen.items()}


def measure(project, kind, commit, files, tests):
    """({(path, name): result}, None) or (None, the reason)."""
    with tempfile.TemporaryDirectory(prefix="red-first-", ignore_cleanup_errors=True) as folder:
        temp = Path(folder).resolve()
        with tarfile.open(fileobj=io.BytesIO(git(project, "archive", f"{commit}~1"))) as tar:
            tar.extractall(temp, filter="data")
        for status, path in files:
            if is_test_file(path) and status != "D":
                (temp / path).parent.mkdir(parents=True, exist_ok=True)
                (temp / path).write_bytes(git(project, "show", f"{commit}:{path}"))
        if kind == "unittest":
            python, runner = sys.executable, run_unittest
            code = next(path for _, path in files if not is_test_file(path))
            module, where = PurePosixPath(code).stem, (temp / code).parent
        else:
            python, runner = str(project / ".venv/Scripts/python.exe"), run_pytest
            module, where = "checkup", temp
        reason = loads_from(python, module, where, temp)
        if reason:
            return None, reason
        end = time.monotonic() + SECONDS
        results = {}
        for path in dict.fromkeys(path for path, _ in tests):
            names = [name for p, name in tests if p == path]
            done = runner(python, temp, path, names, end - time.monotonic())
            results |= {(path, name): result for name, result in done.items()}
        return results, None


def main():
    project, kind = Path(sys.argv[1]).resolve(), sys.argv[2]
    if kind not in ("unittest", "pytest"):
        sys.exit(__doc__)
    counts, passed, unmeasured, measured, total, renames = Counter(), [], [], 0, 0, 0
    picked = pick_commits(project)
    for number, (commit, subject, files, new, renamed) in enumerate(picked, 1):
        results, reason = measure(project, kind, commit, files,
                                  [test for test in new if test not in renamed])
        if reason:
            unmeasured.append(f"{commit} {subject} ({len(new)} new tests) — {reason}")
        else:
            measured += 1
            total += len(new)
            renames += len(renamed)
            counts.update(results.values())
            passed += [f"{commit} {subject} — {path}::{name}"
                       for (path, name), result in results.items() if result == "passed"]
        print(f"{number}/{len(picked)} {commit} {reason or dict(Counter(results.values()))}",
              file=sys.stderr, flush=True)
        if number == 3 and not measured:
            sys.exit("Project not measured: the first 3 commits failed.\n" + "\n".join(unmeasured))
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"Commits measured: {measured}, not measured: {len(unmeasured)}")
    print(f"New test functions: {total}, renamed: {renames}, "
          + ", ".join(f"{name}: {counts[name]}" for name in RESULTS))
    assert total == renames + sum(counts.values()), "the counts do not add up"
    print("\nNot measured:", *unmeasured, sep="\n- ")
    print("\nPassed on the old code:", *passed[:LISTED], sep="\n- ")
    print(f"And {max(len(passed) - LISTED, 0)} more.")


if __name__ == "__main__":
    main()
