#!/usr/bin/env bash
# PreToolUse hook: holds manual sessions off a project while auto_loop.py runs in it.
# Shell built-ins only, because this runs on every write and shell call of every session.
# Design: docs/epics/loop-lock.md

[ -n "$AUTO_LOOP_WORKER" ] && exit 0

dir=${CLAUDE_PROJECT_DIR//\\//}
while [ ! -d "$dir/.git" ]; do
    # A file .git is a worktree or a submodule: the loop makes no lock there.
    [ -e "$dir/.git" ] && exit 0
    case $dir in
        */*) dir=${dir%/*} ;;
        *) exit 0 ;;
    esac
done
[ -f "$dir/.git/auto-loop.lock" ] || exit 0

here=${BASH_SOURCE[0]//\\//}
case $here in
    */*) here=${here%/*} ;;
    *) here=. ;;
esac
for python in python python3; do
    if command -v "$python" >/dev/null 2>&1; then
        "$python" "$here/loop_lock.py" "${dir:-/}"
        [ $? -eq 2 ] && exit 2
        exit 0
    fi
done
exit 0
