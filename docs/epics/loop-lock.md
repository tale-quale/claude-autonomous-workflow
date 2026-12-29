# The loop lock

Phase 15. Decisions: D209 to D213 in `decision-log.md`.

While `auto_loop.py` runs in a project, a manual Claude session cannot change that
project. A hook does the check, so no model reads or watches anything.

## Why

A manual session beside a running loop can edit a file the worker edits, or commit in
the middle of the worker's commit. The owner wants manual sessions held off until the
loop is over, by any way it ends.

## Token cost (D209)

- No loop runs: 0 tokens. The hook is a script; the model never sees it.
- A loop runs: about 50 tokens per refused call, the refusal sentence (estimate).
- No text is added to `CLAUDE.md`, to a skill or to the start-up text.

Rejected: a rule "check the lock before you write". It costs about 60 tokens in every
session of every project and one call per check, and a model can forget it.

## Time cost

Measured 2026-12-29 on the owner's machine: `python` through the pyenv shim starts in
about 1.0 s; a shell check in about 0.07 s; the real `python.exe` in 0.1 s. So the
hook's first step is shell only (D212). A manual session pays about 0.1 s per write or
shell call, and about 1 s per such call while a lock file is there.

## The lock file (D211)

- The project folder is the first folder, from the loop's working folder upwards, that
  holds a **folder** `.git`. The hook finds it the same way.
- Path: `<project>/.git/auto-loop.lock`. Git never lists a file inside `.git`.
- The file is empty. Only its change time counts.
- `auto_loop.py` creates it before the first session, and a daemon thread touches it
  every 10 seconds (`LOCK_SECONDS = 10`) until the run ends. A touch creates the file
  when it is missing. An `OSError` of a touch is caught, and the next touch comes 10
  seconds later; the thread never dies of it.
- The thread also runs while the loop waits for a plan limit: the loop is alive and
  will go on. To write by hand then, the owner stops the loop.
- A normal end, and an end by Ctrl+C that the loop catches, delete the file.
- A killed loop leaves the file. It is stale after 30 seconds (`STALE_SECONDS = 30`)
  and then means nothing; the hook's Python step deletes it.
- No folder `.git` on the way up, or `.git` is a file (a worktree, a submodule): the
  loop makes no lock and says so in one report sentence.

## The loop's own sessions

Every `claude` process that `auto_loop.py` starts gets `AUTO_LOOP_WORKER=1` in its
environment. Hooks inherit it, and the hook passes at once when it is set. The refusal
sentence does not name the variable.

## The hook (D210, D212)

One `PreToolUse` entry in `~/.claude/settings.json`, matcher
`Edit|Write|NotebookEdit|Bash|PowerShell`. It starts
`skills/brainstorming/loop_lock.sh`.

Step 1, `loop_lock.sh`. It uses only shell built-ins and `[ -d ]`, `[ -f ]`, no `stat`
and no `date`, so it is the same on Windows, macOS and Linux:

1. `AUTO_LOOP_WORKER` is set: exit 0.
2. From `$CLAUDE_PROJECT_DIR`, walk up to the first folder that holds a folder `.git`.
   None, or a file `.git` comes first: exit 0.
3. No file `.git/auto-loop.lock`: exit 0.
4. Else start `loop_lock.py` with the project folder as its argument, stdin passed on,
   and end with its exit code. It tries `python`, then `python3`.
5. No Python found, or an exit code that is neither 0 nor 2: exit 0. A broken hook must
   never block all sessions.

Step 2, `loop_lock.py`, standard library only:

- The lock is older than 30 seconds: delete it and pass. So a killed loop costs the
  slow step once.
- `Edit`, `Write`, `NotebookEdit`: refuse when the target path lies inside the project
  folder. A path outside, such as a memory file, passes.
- `Bash`, `PowerShell`: look at every `git` that stands at a command's place: at the
  start, or after `&&`, `||`, `;`, `|`, `(`, `&`, `{` or a line break, also behind `then`,
  `do`, `else`, `!` or `NAME=value`. The text of a heredoc is not looked at. Skip its options (`-C x`,
  `-c x`, and words that start with `-`) and read the subcommand. These pass: `status`,
  `log`, `diff`, `show`, `blame`, `grep`, `ls-files`, `rev-parse`, and `git` with no
  subcommand. Every other subcommand is refused. A `git` inside a quoted text or as an
  argument, as in `grep "git commit" docs/`, is not at a command's place. Everything
  that is not git passes: tests, scripts, other programs.
- Unreadable JSON, or any error of the script: pass.
- To refuse: exit code 2 and this text on stderr: `The auto-loop runs in this project
  (lock touched <N> s ago). Do not change files or the git repo here, and do not try
  another way. Tell the owner; writes work again when the loop ends.`

## Install

- The owner's `~/.claude/settings.json` gets the hook entry.
- `README.md`, "Install", shows the same lines as an optional step, with one sentence
  on what the hook does and what it costs in time.
- `docs/auto-loop-manual.md` gets a short part "Manual sessions during a run": what is
  refused, what passes, how to write anyway (stop the loop), and the limits below.

## Accepted limits (D213)

- Other shell writes pass: `echo > file`, a script that commits, a git alias, `gh`
  (D210).
- The lock is found from the session's start folder. A session started in another
  project can write into the loop's project by a full path or `git -C`. And a session
  in the locked project is refused `git -C ../other commit`. A fix would start Python
  on every call, 1 second each.
- A manual session that is in the middle of an edit when the loop starts keeps its
  half-done files in the working tree. The owner starts the loop and knows his sessions.
- File tools of an MCP server are not in the matcher.
- After a sleep of the machine the lock is stale for up to 10 seconds.
- During a loop an unusual reading command, such as `git shortlog`, is refused.
- macOS and Linux: the scripts are written for them, but tested on Windows only.

## Ruled out

- An override word. A model could use it by itself.
- A warning at session start. A session learns of the loop at its first refused call;
  it stays open and can write after the loop ends.
- Stopping a second loop in the same project. Two loops share the lock; when one ends
  and deletes it, the other creates it again within 10 seconds.
- The owner's editor and his own terminal: the hook sees Claude sessions only.

## Testing

`skills/brainstorming/test_loop_lock.py`:

1. `loop_lock.py`: an `Edit` inside the project is refused; outside it passes.
2. Git: `commit`, `add`, `push`, `am`, `branch -D x` and `shortlog` are refused, also
   after `-C x`, and as the second command of a chain; each subcommand of the pass list
   passes; `grep "git commit" docs/`, `echo "run git push later"` and `python test.py`
   pass.
3. Unreadable JSON passes.
4. A lock 60 seconds old: the call passes and the file is gone.
5. `loop_lock.sh`, run through `bash` in a temp folder: no lock passes; a fresh lock
   refuses an `Edit`; `AUTO_LOOP_WORKER=1` passes with a fresh lock; a subfolder as
   `CLAUDE_PROJECT_DIR` finds the lock; a `.git` that is a file passes.

`test_auto_loop.py`: the lock exists during a run and is gone after it; the thread
touches it, creates it again after a delete, and lives through an `OSError` (with a
short interval for the test); every worker environment holds `AUTO_LOOP_WORKER`; no
folder `.git` gives the report sentence and no lock.

## Proof

All headless runs name their hook with `claude -p --settings <temp file>`, in a temp
git repo, so the owner's settings stay as they are until the last step. Three runs in
all.

1. First, before anything else is built: one run whose hook is a `.sh` file that only
   exits with 2, asked to write one file with the Write tool. The file is not written:
   Claude Code starts a `.sh` hook on this machine. If the file is written, the same
   run once more with the command `bash <path>`. If that fails too, the item stops and
   reports; the choice goes back to the owner.
2. Both test files pass.
3. Two runs with the real hook and a lock touched just before: without the variable
   the file is not written and the answer names the loop; with `AUTO_LOOP_WORKER=1`
   the file is written.
4. Then the entry goes into `~/.claude/settings.json`.
