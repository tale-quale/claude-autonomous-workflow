"""Second step of the loop lock hook: loop_lock.sh starts it only when a lock file is there.

Usage: loop_lock.py <project folder>, with the PreToolUse JSON on stdin.
Exit code 2 refuses the call; everything else, also any error, lets it pass.
Design: docs/epics/loop-lock.md
"""

import json
import os
import re
import sys
import time

STALE_SECONDS = 30
READING = {"status", "log", "diff", "show", "blame", "grep", "ls-files", "rev-parse"}
REFUSAL = (
    "The auto-loop runs in this project (lock touched {} s ago). Do not change files or the "
    "git repo here, and do not try another way. Tell the owner; writes work again when the "
    "loop ends."
)
BEFORE_COMMAND = re.compile(r"(?:then|do|else|!|\w+=.*)\Z", re.S)  # `do git push`, `A=1 git push`
HEREDOC = re.compile(r"(<<-?[ \t]*(['\"]?)(\w+)\2[^\n]*)\n(?:.*?\n)??[ \t]*\3[ \t]*(?=\n|\)|$)", re.S)
HERE_STRING = re.compile(r"@(['\"])[ \t]*\n.*?\n\1@", re.S)


def inside(path, folder):
    path, folder = (os.path.normcase(os.path.realpath(p)) for p in (path, folder))
    return path == folder or path.startswith(folder.rstrip(os.sep) + os.sep)


def commands(text, powershell):
    """The commands of a shell line, each as its list of words; quoted text stays in its word."""
    text = text.replace("\r\n", "\n")
    text = HERE_STRING.sub("''", text) if powershell else HEREDOC.sub(r"\1", text)
    escape = "`" if powershell else "\\"
    found, words, word, quote = [], [], None, ""
    i = 0
    while i < len(text):
        char = text[i]
        i += 1
        if char == escape and quote != "'" and i < len(text):
            if text[i] != "\n":  # an escaped line break only continues the line
                word = (word or "") + text[i]
            i += 1
        elif quote:
            if char == quote:
                quote = ""
            else:
                word += char
        elif char in "'\"":
            quote, word = char, word or ""
        elif char == "#" and word is None:
            while i < len(text) and text[i] != "\n":
                i += 1
        elif char in " \t\n&|;(){}":
            if word is not None:
                words.append(word)
                word = None
            if char not in " \t":
                found.append(words)
                words = []
        else:
            word = (word or "") + char
    if word is not None:
        words.append(word)
    return found + [words]


def changes_repo(text, powershell=False):
    for words in commands(text, powershell):
        while words and BEFORE_COMMAND.match(words[0]):
            words = words[1:]
        if not words or words[0].lower() not in ("git", "git.exe"):
            continue
        rest = iter(words[1:])
        for word in rest:
            if word in ("-C", "-c"):
                next(rest, None)
            elif not word.startswith("-"):
                if word not in READING:
                    return True
                break
    return False


def refused(call, project):
    tool, given = call["tool_name"], call["tool_input"]
    if tool in ("Bash", "PowerShell"):
        return changes_repo(given["command"], tool == "PowerShell")
    if tool in ("Edit", "Write", "NotebookEdit"):
        path = given.get("file_path") or given["notebook_path"]
        return inside(os.path.join(call.get("cwd") or project, path), project)
    return False


def main():
    project = sys.argv[1]
    lock = os.path.join(project, ".git", "auto-loop.lock")
    age = time.time() - os.path.getmtime(lock)
    if age > STALE_SECONDS:
        os.remove(lock)
        return 0
    if refused(json.loads(sys.stdin.buffer.read().decode("utf-8")), project):
        print(REFUSAL.format(max(0, int(age))), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    try:
        code = main()
    except Exception:  # a broken hook must never block all sessions
        code = 0
    sys.exit(code)
