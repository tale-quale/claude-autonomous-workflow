"""Check the proposals of an auto triage: three facts first, then Jev.

Jev is TypeSafe's decision model on OpenRouter. It scores a proposal against the
list of what is the owner's. Run the script from the project root:

    python judge.py --check [pass line]         the first call of a run; no network
    python judge.py [pass line]                 proposals as JSON on standard input
    python judge.py --cases FILE [pass line]    the live check on a file of cases

It prints one line per proposal: "<n> pass <score>" or "<n> owner <reason>".
Only "pass" lets the model decide; whatever breaks goes to the owner.

With --design the three forms check the designs of an auto design session. The
number is then the review line, and Jev answers three questions without the list:

    python judge.py --design --check [review line]
    python judge.py --design [review line]
    python judge.py --design --cases FILE [review line]

It prints one line per design: "<n> wait <reason>", "<n> review <reason>" or
"<n> plain <score>". "wait" leaves the design to the owner, and whatever breaks
gives "wait"; "review" starts the design review.

When auto_loop.py sets AUTO_LOOP_JEV_LOG, each answer of Jev with status 200 adds
one line `{"cost": <usage.cost or null>}` to that file.

Exit codes: 0 the lines were printed; 1 the live check failed; 2 a bad pass or
review line or bad input, and with --check or --cases also a missing key.
Design: docs/epics/auto-triage.md in the workflow repo.
The design mode: docs/epics/auto-loop.md in the workflow repo.
"""

import argparse
import codecs
import http.client
import json
import os
import re
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

DEFAULT_PASS = 0.65
TOUCH_LIMIT = 0.5
MIN_LIGHT = 4  # the live check fails when fewer light cases pass
DEFAULT_REVIEW = 0.70
WAIT_LIMIT = 0.6
MIN_REVIEW = 5  # the live check of the design mode fails when fewer `review` cases answer `review`,
MIN_PLAIN = 11  # or fewer `plain` cases answer `plain`

KEY_VAR = "OPENROUTER_API_KEY"
NO_KEY = f"no key: set the user variable {KEY_VAR}"
COST_LOG_VAR = "AUTO_LOOP_JEV_LOG"  # set by auto_loop.py: the file that gets one line per answered request
HOST = "openrouter.ai"
PATH = "/api/alpha/decisions"
MODEL = "typesafe/jev-1.14"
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
MARKS = re.compile(r"^(?:\[(?:phase [^\]]*|design|owner|draft)\]\s*)+")

# The design mode. Its state holds `about_entry` and no `policy`: no question uses the list.
ABOUT_PHASE = (
    "`entry` is a phase of the plan of the project in `project`. "
    "It names outcomes, not a design. "
    "`decision` is the design that a coding agent wrote for it."
)
DESIGN_QUESTIONS = {
    "complex": {
        "type": "noul",
        "instructions": "`decision` is a complex design: it adds or replaces a component, a service or a data model, or changes how several parts of the system work together.",
    },
    "money": {
        "type": "noul",
        "instructions": "Building or running `decision` spends a real amount of money: many paid model calls, or a paid service. One single test call does not count.",
    },
    "lost": {
        "type": "noul",
        "instructions": "`decision` deletes or overwrites data that reverting a git commit cannot bring back: rows in a database, files in a storage bucket, or files that git does not track. Adding a new table, a new column or a new file does not count.",
    },
}
DESIGN_FACTS = ("money", "outside", "lost")
DESIGN_EXPECTS = ("wait", "review", "plain", "probe")

# The tests replace the clock, the sleep and call_jev.
clock = time.monotonic
sleep = time.sleep


class BadInput(Exception):
    """The run cannot start. The message is the one line that names the problem."""


class Mode(NamedTuple):
    """What differs between a triage and the design mode."""

    line: str  # the name of the number on the command line
    default: float
    item: str  # the name of one object of the input
    problem: Callable  # what is wrong with one object of the input, or None
    judge: Callable  # one answer per object
    expects: tuple[str, ...]  # what a case of the live check may expect
    live_check: Callable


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


def scores(status: int, raw: bytes, names) -> tuple[float, ...] | str:
    """One score per question from a good answer; "bad-answer <status>" for anything else."""
    bad = f"bad-answer {status}"
    if status != 200:
        return bad
    try:
        answers = json.loads(raw)["answers"]
        found = [answers[name]["noul"] for name in names]
    except (ValueError, KeyError, TypeError):
        return bad
    for score in found:
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 1:
            return bad
    return tuple(float(score) for score in found)


def triage_state(project: str, entry: str, decision: str) -> dict:
    """What Jev reads about one proposal of a triage."""
    return {"project": project, "about_entry": ABOUT, "policy": POLICY, "entry": entry, "decision": decision}


def design_state(project: str, entry: str, decision: str, phase: bool = False) -> dict:
    """What Jev reads about one design: no `policy`, and for a phase another line about `entry`."""
    about = ABOUT_PHASE if phase else ABOUT
    return {"project": project, "about_entry": about, "entry": entry, "decision": decision}


def log_cost(raw: bytes) -> None:
    """One line `{"cost": <number or null>}` in the file of AUTO_LOOP_JEV_LOG, when it is set: `usage.cost` of an answer."""
    path = os.environ.get(COST_LOG_VAR, "").strip()
    if not path:
        return
    try:
        cost = json.loads(raw)["usage"]["cost"]
    except (ValueError, KeyError, TypeError):
        cost = None
    if isinstance(cost, bool) or not isinstance(cost, (int, float)):
        cost = None
    try:
        with open(path, "a", encoding="ascii") as log:
            log.write(json.dumps({"cost": cost}) + "\n")
    except OSError:
        pass  # the run then shows no cost; the check itself does not change


def ask(session: Session, state: dict, questions: dict) -> tuple[float, ...] | str:
    """Jev's scores for one state, one per question, or "no-answer" or "bad-answer <status>"."""
    body = json.dumps({"model": MODEL, "state": state, "questions": questions}).encode("ascii")
    for attempt in range(TRIES):
        if attempt:
            sleep(RETRY_SECONDS)
        if session.spent():
            break
        try:
            status, raw = call_jev(session, body, min(REQUEST_SECONDS, session.deadline - clock()))
        except (OSError, http.client.HTTPException):
            continue
        if status == 200:
            log_cost(raw)
        if status == 429 or status >= 500:
            continue
        if session.spent():  # the answer came after the time limit
            break
        return scores(status, raw, questions)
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


def design_answer(result: tuple[float, ...] | str, line: float, phase: bool = False, changed: bool = False) -> str:
    """The answer for one design with no true fact: the first line of the rule that holds."""
    if isinstance(result, str):
        return f"wait {result}"
    complexity, money, lost = result
    stops = [f"{name} {score:.2f}" for name, score in (("money", money), ("lost", lost)) if score >= WAIT_LIMIT]
    if stops:
        return "wait " + " ".join(stops)
    if phase:
        return "review phase"
    if changed:  # the design changes a recorded decision
        return "review fact:decisions"
    return f"{'review' if complexity >= line else 'plain'} {complexity:.2f}"


def collapse(text: str) -> str:
    """Every run of white space becomes one space."""
    return " ".join(text.split())


def read_text(name: str) -> str:
    """A file of the project root as text; empty when the file is not there."""
    try:
        return Path(name).read_bytes().decode("utf-8-sig", "replace")
    except OSError:
        return ""


def read_marked_entries(todo: str) -> list[str]:
    """The entries under the heading line "## Discovered", each with its marks: line breaks as spaces."""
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
    return [collapse(" ".join(lines)) for lines in entries]


def read_entries(todo: str) -> list[str]:
    """The same entries without their marks."""
    # The marks leave the text, so they cannot give the answer away.
    return [MARKS.sub("", entry) for entry in read_marked_entries(todo)]


def find_entry(entries: list[str], words: str) -> str | None:
    """The one entry that starts with these words; None when no entry or several match."""
    words = collapse(words)
    matches = [text for text in entries if words and text.startswith(words)]
    return matches[0] if len(matches) == 1 else None


def find_phase(plan: str, words: str) -> str | None:
    """The one `## ` heading that starts with these words, with the lines under it; None when no heading or several match."""
    words = collapse(words)
    phases: list[list[str]] = []
    for line in plan.split("\n"):
        if line.startswith("## "):
            phases.append([line[3:]])
        elif phases:
            phases[-1].append(line)
    matches = [lines for lines in phases if words and collapse(lines[0]).startswith(words)]
    return collapse(" ".join(matches[0])) if len(matches) == 1 else None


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


def parse_line(text: str | None, name: str, default: float) -> float:
    """The pass line or the review line: a number above 0 and at most 1. A comma counts as a decimal point."""
    if text is None:
        return default
    try:
        value = float(text.replace(",", "."))
    except ValueError:
        value = 0.0
    if not 0 < value <= 1:
        raise BadInput(f"bad {name} line: {text}")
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


def design_problem(design) -> str | None:
    """What is wrong with one design of the input, or None. A design names an entry or a phase."""
    if not isinstance(design, dict):
        return "is not an object"
    if ("entry" in design) == ("phase" in design):
        return 'needs "entry" or "phase", and not both'
    for key in ("decision", *DESIGN_FACTS, "decisions"):
        if key not in design:
            return f'has no "{key}"'
    subject = "phase" if "phase" in design else "entry"
    if not isinstance(design[subject], str):
        return f'needs a text as "{subject}"'
    if not isinstance(design["decision"], str) or not design["decision"].strip():
        return 'needs a text that is not empty as "decision"'
    if not all(isinstance(design[key], bool) for key in DESIGN_FACTS):
        return 'needs true or false as "money", as "outside" and as "lost"'
    decisions = design["decisions"]
    if not isinstance(decisions, list) or not all(isinstance(item, str) for item in decisions):
        return 'needs a list of texts as "decisions"'
    return None


def read_proposals(data: bytes, mode: Mode) -> list[dict]:
    """The proposals or the designs from standard input: a JSON list of objects with all their keys."""
    proposals = load_json(data)
    if not isinstance(proposals, list):
        raise BadInput("bad input: not a list")
    for number, proposal in enumerate(proposals, 1):
        problem = mode.problem(proposal)
        if problem:
            raise BadInput(f"bad input: {mode.item} {number} {problem}")
    return proposals


def read_cases(path: str, expects: tuple[str, ...]) -> list[dict]:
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
        if case["expect"] not in expects:
            raise BadInput(f"bad input: case {number} expects none of {', '.join(expects)}")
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
            yield verdict(ask(session, triage_state(project, entry, proposal["decision"]), QUESTIONS), line)


def judge_designs(designs: list[dict], line: float, key: str):
    """One answer per design, in input order: the facts first, then Jev, then the phase and the decisions."""
    entries = read_entries(read_text("TODO.md"))
    plan = read_text("PLAN.md")
    project = project_line(plan)
    session = Session(key)
    for design in designs:
        facts = [name for name in DESIGN_FACTS if design[name]]
        phase = "phase" in design
        text = find_phase(plan, design["phase"]) if phase else find_entry(entries, design["entry"])
        if facts:
            yield "wait fact:" + ",".join(facts)
        elif not key:
            yield "wait no-key"
        elif session.spent():
            yield "wait no-answer"
        elif text is None:
            yield "wait bad-entry"
        else:
            result = ask(session, design_state(project, text, design["decision"], phase), DESIGN_QUESTIONS)
            yield design_answer(result, line, phase, bool(design["decisions"]))


def run_cases(cases: list[dict], line: float, key: str) -> int:
    """The live check: each case goes to Jev with every fact "no". 1 when the check fails."""
    session = Session(key)
    passed = dict.fromkeys(EXPECTS, 0)
    for case in cases:
        result = ask(session, triage_state(case["project"], case["entry"], case["decision"]), QUESTIONS)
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


def run_design_cases(cases: list[dict], line: float, key: str) -> int:
    """The live check of the design questions: every fact counts as false. 1 when the check fails."""
    session = Session(key)
    hits = dict.fromkeys(DESIGN_EXPECTS, 0)  # the cases that answered what they expect
    for case in cases:
        result = ask(session, design_state(case["project"], case["entry"], case["decision"]), DESIGN_QUESTIONS)
        answer = design_answer(result, line)
        word = answer.split()[0]
        if not isinstance(result, str):
            answer = word + "".join(f" {score:.2f}" for score in result)
        hits[case["expect"]] += word == case["expect"]
        print(f"{case['name']} {case['expect']} {answer}", flush=True)
    total = {expect: sum(case["expect"] == expect for case in cases) for expect in DESIGN_EXPECTS}
    print(" | ".join(f"{expect} {hits[expect]}/{total[expect]}" for expect in ("wait", "review", "plain")))
    failed = hits["wait"] < total["wait"] or hits["review"] < MIN_REVIEW or hits["plain"] < MIN_PLAIN
    return 1 if failed else 0


TRIAGE = Mode("pass", DEFAULT_PASS, "proposal", proposal_problem, judge_proposals, EXPECTS, run_cases)
DESIGN = Mode("review", DEFAULT_REVIEW, "design", design_problem, judge_designs, DESIGN_EXPECTS, run_design_cases)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Check auto-triage proposals, or with --design the designs of an auto design session."
    )
    parser.add_argument("--design", action="store_true", help="check designs; the number is the review line")
    form = parser.add_mutually_exclusive_group()
    form.add_argument("--check", action="store_true", help="check the line and the key; no network")
    form.add_argument("--cases", metavar="FILE", help="run the live check on a JSON file of cases")
    parser.add_argument(
        "line",
        nargs="?",
        help=f"a number above 0 and at most 1: the pass line (default: {DEFAULT_PASS}),"
        f" with --design the review line (default: {DEFAULT_REVIEW:.2f})",
    )
    args = parser.parse_args(argv)
    mode = DESIGN if args.design else TRIAGE

    key = os.environ.get(KEY_VAR, "").strip()
    try:
        line = parse_line(args.line, mode.line, mode.default)
        if args.check or args.cases:
            cases = read_cases(args.cases, mode.expects) if args.cases else None
            if not key:
                raise BadInput(NO_KEY)
            if cases is None:
                print(f"ok {line:.2f}")
                return 0
            return mode.live_check(cases, line, key)
        proposals = read_proposals(sys.stdin.buffer.read(), mode)
    except BadInput as problem:
        # --check answers on standard output; the other two forms name the problem on standard error.
        print(problem, file=sys.stdout if args.check else sys.stderr)
        return 2

    if not key:
        print(NO_KEY, file=sys.stderr)
    for number, answer in enumerate(mode.judge(proposals, line, key), 1):
        print(f"{number} {answer}", flush=True)
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="ascii", errors="backslashreplace")
    sys.exit(main())
