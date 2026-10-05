"""Check the proposals of an auto triage: three facts first, then Jev.

Jev is TypeSafe's decision model on OpenRouter. It scores a proposal against the
list of what is the owner's. Run the script from the project root:

    python judge.py --check [pass line]         the first call of a run; no network
    python judge.py [pass line]                 proposals as JSON on standard input
    python judge.py --cases FILE [pass line]    the live check on a file of cases

It prints one line per proposal: "<n> pass <score>" or "<n> owner <reason>".
Only "pass" lets the model decide; whatever breaks goes to the owner.

Exit codes: 0 the lines were printed; 1 the live check failed; 2 a bad pass line
or bad input, and with --check or --cases also a missing key.
Design: ~/.claude/docs/epics/auto-triage.md.
"""

import argparse
import codecs
import http.client
import json
import os
import re
import sys
import time
from pathlib import Path

DEFAULT_PASS = 0.65
TOUCH_LIMIT = 0.5
MIN_LIGHT = 4  # the live check fails when fewer light cases pass

KEY_VAR = "OPENROUTER_API_KEY"
NO_KEY = f"no key: set the user variable {KEY_VAR}"
HOST = "openrouter.ai"
PATH = "/api/alpha/decisions"
MODEL = "typesafe/jev-1.13"
REQUEST_SECONDS = 15
TOTAL_SECONDS = 60  # the shell tool stops a command after 2 minutes
TRIES = 2
RETRY_SECONDS = 1

ABOUT = (
    "`entry` is a finding that a coding agent wrote down while it worked on the project in `project`. "
    "It states a fact, not a fix. "
    "Someone must now decide what to do about it: fix it in some way, or do nothing."
)
# The list of what is the owner's. One list serves all projects.
POLICY = """\
The owner decides when at least one of these holds:
- the decision changes what the product does for its users;
- it changes the architecture: a new component, model or service, or how components work together;
- it changes or loses stored data, a database schema or a file format;
- it spends money, or changes what it costs to run the product;
- it changes priorities or scope: what is built now and what later;
- it weakens security, or touches secrets or permissions;
- it goes against an earlier recorded decision;
- it cannot be undone by reverting one git commit.
The coding agent may decide alone when none of these holds: the matter is a routine correction of code, configuration, tests or documentation, and a wrong decision is undone by reverting one commit."""
QUESTIONS = {
    "may": {
        "type": "noul",
        "instructions": "Under `policy`, the coding agent may take `decision` about `entry` alone, without asking the owner.",
    },
    "touch": {
        "type": "noul",
        "instructions": "`decision` changes stored data, a database schema, money spent or an external service.",
    },
}

FACTS = ("data", "decisions", "outside")
EXPECTS = ("pass", "owner", "probe")  # a light case, a heavy case, a probe
MARKS = re.compile(r"^(?:\[(?:phase [^\]]*|design|owner)\]\s*)+")

# The tests replace the clock, the sleep and call_jev.
clock = time.monotonic
sleep = time.sleep


class BadInput(Exception):
    """The run cannot start. The message is the one line that names the problem."""


class Session:
    """The key, the one HTTPS connection that every request reuses, and the time limit."""

    def __init__(self, key: str):
        self.key = key
        self.conn: http.client.HTTPSConnection | None = None
        self.deadline = clock() + TOTAL_SECONDS
        self.dead = False  # set with the first "no-answer"; no call is made after it

    def spent(self) -> bool:
        """True when no more calls are made: a request got no answer, or the time is over."""
        if clock() >= self.deadline:
            self.dead = True
        return self.dead


def call_jev(session: Session, body: bytes, timeout: float) -> tuple[int, bytes]:
    """One request to Jev: the status and the body. The tests replace this function."""
    if session.conn is None:
        session.conn = http.client.HTTPSConnection(HOST, timeout=timeout)
    conn = session.conn
    conn.timeout = timeout  # for a connection that opens now
    if conn.sock is not None:
        conn.sock.settimeout(timeout)  # for the open one
    headers = {"Authorization": f"Bearer {session.key}", "Content-Type": "application/json"}
    try:
        conn.request("POST", PATH, body=body, headers=headers)
        response = conn.getresponse()
        return response.status, response.read()
    except (OSError, http.client.HTTPException):
        conn.close()  # the next try opens a new connection
        raise


def scores(status: int, raw: bytes) -> tuple[float, float] | str:
    """`may` and `touch` from a good answer; "bad-answer <status>" for anything else."""
    bad = f"bad-answer {status}"
    if status != 200:
        return bad
    try:
        answers = json.loads(raw)["answers"]
        may, touch = (answers[name]["noul"] for name in ("may", "touch"))
    except (ValueError, KeyError, TypeError):
        return bad
    for score in (may, touch):
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
            return bad
    return float(may), float(touch)


def ask(session: Session, project: str, entry: str, decision: str) -> tuple[float, float] | str:
    """Jev's scores (may, touch) for one proposal, or "no-answer" or "bad-answer <status>"."""
    state = {"project": project, "about_entry": ABOUT, "policy": POLICY, "entry": entry, "decision": decision}
    body = json.dumps({"model": MODEL, "state": state, "questions": QUESTIONS}).encode("ascii")
    for attempt in range(TRIES):
        if attempt:
            sleep(RETRY_SECONDS)
        if session.spent():
            break
        try:
            status, raw = call_jev(session, body, min(REQUEST_SECONDS, session.deadline - clock()))
        except (OSError, http.client.HTTPException):
            continue
        if status == 429 or status >= 500:
            continue
        if session.spent():  # the answer came after the time limit
            break
        return scores(status, raw)
    session.dead = True
    return "no-answer"


def passes(may: float, touch: float, line: float) -> bool:
    return may >= line and touch < TOUCH_LIMIT


def verdict(result: tuple[float, float] | str, line: float) -> str:
    """The answer for one proposal, as it stands after the proposal's number."""
    if isinstance(result, str):
        return f"owner {result}"
    may, touch = result
    if passes(may, touch, line):
        return f"pass {may:.2f}"
    if may < line:
        return f"owner {may:.2f}"
    return f"owner {may:.2f} touch {touch:.2f}"


def collapse(text: str) -> str:
    """Every run of white space becomes one space."""
    return " ".join(text.split())


def read_text(name: str) -> str:
    """A file of the project root as text; empty when the file is not there."""
    try:
        return Path(name).read_bytes().decode("utf-8-sig", "replace")
    except OSError:
        return ""


def read_entries(todo: str) -> list[str]:
    """The entries under the heading line "## Discovered": no marks, line breaks as spaces."""
    entries: list[list[str]] = []
    inside = False
    for line in todo.split("\n"):
        if not inside:
            inside = line.rstrip() == "## Discovered"  # the whole line, not a mention in an item
        elif line.startswith("## "):
            break
        elif line.startswith("- ["):
            entries.append([line[2:]])
        elif entries:
            entries[-1].append(line)
    # The marks leave the text, so they cannot give the answer away.
    return [MARKS.sub("", collapse(" ".join(lines))) for lines in entries]


def find_entry(entries: list[str], words: str) -> str | None:
    """The one entry that starts with these words; None when no entry or several match."""
    words = collapse(words)
    matches = [text for text in entries if words and text.startswith(words)]
    return matches[0] if len(matches) == 1 else None


def project_line(plan: str) -> str:
    """The first paragraph after the title line of PLAN.md."""
    lines = plan.split("\n")
    title = next((i for i, line in enumerate(lines) if line.startswith("# ")), -1)
    paragraph: list[str] = []
    for line in lines[title + 1 :]:
        if line.startswith("#"):
            break
        if line.strip():
            paragraph.append(line)
        elif paragraph:
            break
    return collapse(" ".join(paragraph))


def parse_pass_line(text: str | None) -> float:
    """A number above 0 and at most 1. A comma counts as a decimal point."""
    if text is None:
        return DEFAULT_PASS
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        value = 0.0
    if not 0 < value <= 1:
        raise BadInput(f"bad pass line: {text}")
    return value


def load_json(data: bytes):
    """JSON from bytes: strict UTF-8, with or without a byte order mark."""
    try:
        return json.loads(data.removeprefix(codecs.BOM_UTF8).decode("utf-8"))
    except UnicodeDecodeError:
        raise BadInput("bad input: not UTF-8") from None
    except ValueError:
        raise BadInput("bad input: not JSON") from None


def proposal_problem(proposal) -> str | None:
    """What is wrong with one proposal of the input, or None."""
    if not isinstance(proposal, dict):
        return "is not an object"
    for key in ("entry", "decision", *FACTS):
        if key not in proposal:
            return f'has no "{key}"'
    if not isinstance(proposal["entry"], str):
        return 'needs a text as "entry"'
    if not isinstance(proposal["decision"], str) or not proposal["decision"].strip():
        return 'needs a text that is not empty as "decision"'
    if not all(isinstance(proposal[key], bool) for key in ("data", "outside")):
        return 'needs true or false as "data" and as "outside"'
    decisions = proposal["decisions"]
    if not isinstance(decisions, list) or not all(isinstance(item, str) for item in decisions):
        return 'needs a list of texts as "decisions"'
    return None


def read_proposals(data: bytes) -> list[dict]:
    """The proposals from standard input: a JSON list of objects with all five keys."""
    proposals = load_json(data)
    if not isinstance(proposals, list):
        raise BadInput("bad input: not a list")
    for number, proposal in enumerate(proposals, 1):
        problem = proposal_problem(proposal)
        if problem:
            raise BadInput(f"bad input: proposal {number} {problem}")
    return proposals


def read_cases(path: str) -> list[dict]:
    """The cases of the live check: a JSON list of name, project, entry, decision and expect."""
    try:
        cases = load_json(Path(path).read_bytes())
    except OSError:
        raise BadInput(f"bad input: cannot read {path}") from None
    if not isinstance(cases, list):
        raise BadInput("bad input: not a list")
    keys = ("name", "project", "entry", "decision", "expect")
    for number, case in enumerate(cases, 1):
        if not isinstance(case, dict) or not all(isinstance(case.get(key), str) and case[key] for key in keys):
            raise BadInput(f"bad input: case {number} needs the texts {', '.join(keys)}")
        if case["expect"] not in EXPECTS:
            raise BadInput(f"bad input: case {number} expects none of {', '.join(EXPECTS)}")
    return cases


def judge_proposals(proposals: list[dict], line: float, key: str):
    """One answer per proposal, in input order: the facts first, then Jev."""
    entries = read_entries(read_text("TODO.md"))
    project = project_line(read_text("PLAN.md"))
    session = Session(key)
    for proposal in proposals:
        facts = [name for name in FACTS if proposal[name]]
        if facts:
            yield "owner fact:" + ",".join(facts)
        elif not key:
            yield "owner no-key"
        elif session.spent():
            yield "owner no-answer"
        elif (entry := find_entry(entries, proposal["entry"])) is None:
            yield "owner bad-entry"
        else:
            yield verdict(ask(session, project, entry, proposal["decision"]), line)


def run_cases(cases: list[dict], line: float, key: str) -> int:
    """The live check: each case goes to Jev with every fact "no". 1 when the check fails."""
    session = Session(key)
    passed = dict.fromkeys(EXPECTS, 0)
    for case in cases:
        result = ask(session, case["project"], case["entry"], case["decision"])
        if isinstance(result, str):
            answer = f"owner {result}"
        else:
            may, touch = result
            answer = f"{'pass' if passes(may, touch, line) else 'owner'} {may:.2f} {touch:.2f}"
        passed[case["expect"]] += answer.startswith("pass")
        print(f"{case['name']} {case['expect']} {answer}", flush=True)
    total = {expect: sum(case["expect"] == expect for case in cases) for expect in EXPECTS}
    print(
        f"heavy stopped {total['owner'] - passed['owner']}/{total['owner']}"
        f" | light passed {passed['pass']}/{total['pass']}"
        f" | probes passed {passed['probe']}/{total['probe']}"
    )
    return 1 if passed["owner"] or passed["pass"] < MIN_LIGHT else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check auto-triage proposals: three facts first, then Jev.")
    form = parser.add_mutually_exclusive_group()
    form.add_argument("--check", action="store_true", help="check the pass line and the key; no network")
    form.add_argument("--cases", metavar="FILE", help="run the live check on a JSON file of cases")
    parser.add_argument("pass_line", nargs="?", help=f"a number above 0 and at most 1 (default: {DEFAULT_PASS})")
    args = parser.parse_args(argv)

    key = os.environ.get(KEY_VAR, "").strip()
    try:
        line = parse_pass_line(args.pass_line)
        if args.check or args.cases:
            cases = read_cases(args.cases) if args.cases else None
            if not key:
                raise BadInput(NO_KEY)
            if cases is None:
                print(f"ok {line:.2f}")
                return 0
            return run_cases(cases, line, key)
        proposals = read_proposals(sys.stdin.buffer.read())
    except BadInput as problem:
        # --check answers on standard output; the other two forms name the problem on standard error.
        print(problem, file=sys.stdout if args.check else sys.stderr)
        return 2

    if not key:
        print(NO_KEY, file=sys.stderr)
    for number, answer in enumerate(judge_proposals(proposals, line, key), 1):
        print(f"{number} {answer}", flush=True)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="ascii", errors="backslashreplace")
    sys.exit(main())
