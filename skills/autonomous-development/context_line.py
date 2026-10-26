"""A hook for /goal sessions: past a line of context, it asks for a safety stop.

Claude Code runs it after every tool call (PostToolUse) of a session that loaded
the autonomous-development skill, with the hook input as JSON on stdin. It reads
the context size from the end of the session log. At or above the line it prints
the first message once, as additionalContext; then a reminder each time the
context has grown by STEP more. A marker file per session holds the size at which
it last spoke. It stays silent for a helper's tool call, in a session whose first
prompt is not the /goal line, and on any error. It always exits 0.

    py -3 context_line.py < hook-input.json

GOAL_CONTEXT_LINE changes the line, for tests. auto_loop.py takes the line and the
marker folder from here. Design: ~/.claude/docs/epics/one-item-sessions.md.
"""

import json
import os
import sys

LINE = 100_000  # tokens of context; GOAL_CONTEXT_LINE changes it
STEP = 25_000  # a reminder each time the context has grown by this much more
TAIL = 256 * 1024  # the context size comes from at most this much of the log's end
HEAD = 1024 * 1024  # the first prompt comes from at most this much of its start
GOAL = ("/goal", "Follow the autonomous-development skill")  # the /goal line holds both
INPUTS = ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")
MARKERS = "goal-context-line"  # the marker folder, in the system temp folder

# Both messages word for word from the design. {N} is the context size, {LINE} the line.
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


def line() -> int:
    """The line in tokens: GOAL_CONTEXT_LINE when it holds a whole number above 0, else LINE."""
    value = os.environ.get("GOAL_CONTEXT_LINE", "").strip()
    return int(value) if value.isdigit() and int(value) > 0 else LINE


def marker_dir() -> str:
    """The folder of the marker files: one per session that passed the line, named by its id."""
    import tempfile  # here, not at the top: a call below the line never needs it

    return os.path.join(tempfile.gettempdir(), MARKERS)


def size_of(entry) -> int | None:
    """The context size of one log line: the sum of the three input numbers of its usage.

    None unless it is an assistant line of the main agent, not `<synthetic>`, with usage.
    """
    if not isinstance(entry, dict) or entry.get("type") != "assistant" or entry.get("isSidechain"):
        return None
    message = entry.get("message")
    if not isinstance(message, dict) or message.get("model") == "<synthetic>":
        return None
    usage = message.get("usage")
    if not isinstance(usage, dict):
        return None
    numbers = [usage.get(name) for name in INPUTS]
    numbers = [n for n in numbers if isinstance(n, int) and not isinstance(n, bool)]
    return sum(numbers) if numbers else None


def context_size(path: str) -> int | None:
    """The size of the last log line that has one, from at most the last TAIL bytes of the log."""
    with open(path, "rb") as log:
        end = log.seek(0, os.SEEK_END)
        log.seek(max(0, end - TAIL))
        lines = log.read().split(b"\n")
    for raw in reversed(lines):
        if b'"assistant"' not in raw:
            continue
        try:
            size = size_of(json.loads(raw))
        except ValueError:  # a broken line, or the end of the one the read starts in
            continue
        if size is not None:
            return size
    return None


def text_of(message) -> str:
    """The text of a log message: its content string, or the text blocks of its content list."""
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        blocks = [b for b in content if isinstance(b, dict) and b.get("type") == "text"]
        return "\n".join(b["text"] for b in blocks if isinstance(b.get("text"), str))
    return ""


def goal_session(path: str) -> bool:
    """Whether the session's first prompt holds the /goal line.

    The first prompt: the main agent's user lines with text before its first reply,
    meta lines aside. A /clear writes a line of its own before the prompt.
    """
    read = 0
    with open(path, "rb") as log:
        for raw in log:
            read += len(raw)
            if read > HEAD:
                return False
            if b'"user"' not in raw and b'"assistant"' not in raw:
                continue
            try:
                entry = json.loads(raw)
            except ValueError:  # a broken line
                continue
            if not isinstance(entry, dict) or entry.get("isSidechain"):
                continue
            if entry.get("type") == "assistant":
                return False
            if entry.get("type") == "user" and not entry.get("isMeta"):
                text = text_of(entry.get("message"))
                if all(part in text for part in GOAL):
                    return True
    return False


def check(hook) -> str | None:
    """The message for one tool call, or None. The marker holds the size before a message returns."""
    if not isinstance(hook, dict) or hook.get("agent_id"):
        return None  # a helper's tool call
    path, session = hook.get("transcript_path"), hook.get("session_id")
    if not isinstance(path, str) or not isinstance(session, str) or not session.replace("-", "").isalnum():
        return None
    size, limit = context_size(path), line()
    if size is None or size < limit:
        return None
    marker = os.path.join(marker_dir(), session)
    if not os.path.exists(marker):
        if not goal_session(path):
            return None
        os.makedirs(os.path.dirname(marker), exist_ok=True)
        with open(marker, "x", encoding="ascii") as out:  # "x": of two parallel calls, one speaks
            out.write(str(size))
        return FIRST.format(N=f"{size:,}", LINE=f"{limit:,}")
    with open(marker, encoding="ascii") as old:
        spoke = int(old.read())
    if size < spoke + STEP:
        return None
    with open(marker, "w", encoding="ascii") as out:
        out.write(str(size))
    return REMINDER.format(N=f"{size:,}")


def main() -> int:
    """Read the hook input from stdin; print the message, if any, as additionalContext."""
    try:
        message = check(json.loads(sys.stdin.buffer.read()))
        if message:
            output = {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": message}}
            sys.stdout.write(json.dumps(output))
    except Exception:  # any error: silent, so the session works as it would without the hook
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
