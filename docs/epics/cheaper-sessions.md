# Cheaper sessions

Design for Phase 2. Decisions D38–D42 in [decision-log.md](decision-log.md).
Five parts: a smaller start-up text, a triage for the queue, fewer calls, clearer
stops, no dead text.

Reviewed 2026-10-03 on the owner's request: one Skeptic helper, 13 objections, 12
accepted in whole or in part. The record sits in the decision log as committed with
D38–D42.

## Why

Measured 2026-10-03 from the transcripts on disk: 47 sessions since 2026-09-29 in
MeshBowl and this repo (17 `/goal`, 22 brainstorming, 6 mixed, 2 other), all on Opus.

Cost unit: one fresh input token is 1. A cached token read again is 0.1, a token
written to the cache is 2, an output token is 5. These are price weights; they stand
in for what the account limit counts.

Where the cost goes:

- Sending the context again on every call is the largest part: 58% of a `/goal`
  session, 43% of a brainstorming session. New text entering the context is 24% and
  34%. Output is 19% and 24%.
- A session starts with about 46,000 tokens before any work: 46,000–46,700 for
  `/goal`, 48,700–50,400 for brainstorming, which adds its skill text. 31,400 of them
  are the system prompt and the tool definitions. About 14,600 are written anew at
  every start: `CLAUDE.md`, the skill list, tool names, connector instructions.
- A brainstorming session on one queue entry (14 sessions, 3–4 Oct UTC): median
  243,000 units, 14 calls, 4 owner turns. The first turn, up to the first question,
  takes a median of 5 calls and 39% of all brainstorming cost. The turn that writes
  the files takes 23%.
- A `/goal` session (12 sessions, same days): median 279,000 units, 15 calls.
- The workflow files are no longer a main cost. The global `CLAUDE.md` is about
  1,400 tokens; cutting it saves under 1%.

What the transcripts show about accuracy and speed:

- `/goal` lists the whole queue at every stop. In one session it listed about 8 old
  entries six times, each time between its question and the `AWAITING USER DECISION`
  line.
- In 14 brainstorming sessions the owner asked four follow-up questions: twice what a
  term in an option meant ("entity"; "label" and "justification"), once whether the
  session was committed, once whether the item was ready for `/goal`.
- "Re-read `PLAN.md` before the next unit" (step 9): in 14 `/goal` runs no agent read
  `PLAN.md` more than once.
- `verification.md` was read 6 times and `recovery.md` once in 28 `/goal` runs. Both
  repeat the skill and the global `CLAUDE.md`. "Project procedures: `verification.md`"
  points at a file that holds no project procedures.
- `move_done.py` ran 24 times; 18 times the commit was a separate call.
- No wrong implementation showed up. One design (D28–D31) missed two real cases,
  found after it was closed: the `Design:` lines and the heading `D24b`.

## Part 1 — A smaller start-up text (D38)

Five features leave the start-up text of every session, in every project. The owner
chose all five, on this data: transcripts of 86 real sessions (3 Sep – 3 Oct) and
the typed-command history since February.

| Feature | Used | Tokens (estimate) |
|---|---|---|
| Artifact tool | 0 calls | 8,000 |
| claude.ai connectors (Claude Docs, Gmail, Calendar, Drive) | 0 calls | 1,200 |
| 9 office skills synced from claude.ai | 0 starts, never typed | 1,500 |
| 17 built-in skills | 0 starts; `/init` typed 5 times | 2,200 |
| Godot tools outside Godot projects | 1 call, in craftland | 1,200 |

Agents started only `brainstorming`, `autonomous-development` and `find-skill`.

### The settings

In `~/.claude/settings.json` (user settings, so every project gets them). The keys
exist in the installed Claude Code; its own text describes them:

- `"enableArtifact": false` — "Turn the Artifact tool on or off. Off in … user
  settings wins."
- `"disableClaudeAiConnectors": true` — claude.ai connectors are not loaded.
- `"skillOverrides": { "<name>": "user-invocable-only", … }` — "hides it from the
  model but keeps /name".

Skills that become slash-only, 27 names:

- office, 9: `docs`, `docx`, `google-workspace`, `import-memory`, `morning`, `pdf`,
  `pptx`, `skill-creator`, `xlsx`. The session lists them as `anthropic-skills:<name>`.
- built-in, 17: `dataviz`, `artifact-design`, `artifact-diagramming`,
  `artifact-capabilities`, `update-config`, `keybindings-help`, `code-review`,
  `simplify`, `fewer-permission-prompts`, `loop`, `schedule`, `claude-api`,
  `claude-in-chrome`, `run`, `plugin-authoring`, `init`, `security-review`.
- the owner's own, 1: `clean-code`. No agent started it; the owner typed it once.
- added 2026-12-22 (D164), 9 more: `anthropic-skills:android-widget-builder`,
  `anthropic-skills:built-in-browser`, `anthropic-skills:chrome-browser`,
  `anthropic-skills:computer-use`, `anthropic-skills:deep-research`,
  `anthropic-skills:iphone-widget-builder`, `ship-local`, `steward`, `eval-builder`.
  These are the exact keys.

Write each key the way the session's skill list prints the name: the nine office
skills with `anthropic-skills:` in front, the other 18 bare. Never write an office
skill's bare name: the library holds skills called `docs`, `docx`, `pdf`, `pptx`,
`skill-creator` and `xlsx`, and a bare key would also hide a project's own copy. If
the check below still lists a skill, leave it listed and say so. No second try.

`disableBundledSkills` is not used: it would also take `/init` from the owner.

### The shared cache

The 31,400 fixed tokens are read from a cache that other people's sessions keep
warm. After idle gaps of 3 hours to 4.5 days, 5 of 7 session starts still read
28,000–37,600 tokens from it.

A changed tool list loses that cache. Test 2026-10-03, three headless calls in an
empty folder:

| Call | Read from the cache | Written |
|---|---|---|
| standard tool list | 13,813 | 15,561 |
| one tool removed (`--disallowedTools Glob`), first call | 0 | 29,097 |
| the same, second call | 29,097 | 0 |

After such a change only the owner's own cache holds the start-up text, for one hour
after his last call.

Only `enableArtifact` changes the tool list. Skills, the Godot tool names and the
connectors sit in the 14,600 tokens that are written anew at every start anyway.

So the Artifact switch saves about 800 units on every call (8,000 × 0.1), and costs
about 44,000 units at each start after an idle hour: 23,400 tokens written at 2, in
place of 31,400 read at 0.1. Last month 7 of 79 starts came after an idle hour, and
a session has about 40 calls. Owner, 2026-10-03: the switch goes in. It comes out
again if the real saving is under 2,000 tokens.

The same holds for every later change of the tool list, such as a deny rule for a
tool: count this cost first.

### The Godot server

It sits in the user scope of `~/.claude.json`, so every project loads its 149 tool
names. It moves to the three folders that hold a `project.godot`.

1. Before the move, in craftland: `claude mcp get godot`. Note whether it connects.
2. Save the script below to the scratch folder and run it. It reads the definition
   from `~/.claude.json`, adds it in each folder with `claude mcp add-json -s local`,
   compares each copy with the original, and only then removes the user-scope entry.
   `--dry-run` prints what it would do; it was run 2026-10-03 and named all three
   folders.
3. After the move: `claude mcp get godot` in each of the three folders gives the same
   connection result as in step 1, and in this repo's folder it finds no server.

The script changes `~/.claude.json` only through the `claude mcp` commands: running
sessions rewrite that file. The definition holds no secret.

```python
"""Move the Godot MCP server from the user scope to the Godot project folders."""
import json, shutil, subprocess, sys
from pathlib import Path

FOLDERS = [r"C:\Users\taleq\Documents\craftland",
           r"C:\Users\taleq\Develop\Godot\hyper-casual-game",
           r"C:\Users\taleq\Documents\test"]
CONFIG = Path.home() / ".claude.json"
KEYS = ("command", "args", "env")
DRY = "--dry-run" in sys.argv


def norm(path):
    return str(path).replace("\\", "/").rstrip("/").lower()


def copy_in(folder):
    projects = json.loads(CONFIG.read_text(encoding="utf-8")).get("projects") or {}
    for key, value in projects.items():
        if norm(key) == norm(folder):
            return (value.get("mcpServers") or {}).get("godot")
    return None


def same(copy, definition):
    return bool(copy) and all(copy.get(k) == definition.get(k) for k in KEYS)


definition = (json.loads(CONFIG.read_text(encoding="utf-8")).get("mcpServers") or {}).get("godot")
if not definition:
    sys.exit("no godot server in the user scope; nothing to move")
print("definition:", json.dumps(definition))
claude = shutil.which("claude")
for folder in FOLDERS:
    if not (Path(folder) / "project.godot").exists():
        sys.exit(f"no project.godot in {folder}; nothing was removed")
    if same(copy_in(folder), definition):
        print("already there:", folder)
    elif DRY:
        print("would add to:", folder)
    else:
        subprocess.run([claude, "mcp", "add-json", "-s", "local", "godot", json.dumps(definition)],
                       cwd=folder, check=True)
if DRY:
    sys.exit(0)
for folder in FOLDERS:
    if not same(copy_in(folder), definition):
        sys.exit(f"the copy in {folder} differs from the original; the user scope is untouched")
subprocess.run([claude, "mcp", "remove", "godot", "-s", "user"], check=True)
print("moved to", len(FOLDERS), "folders; removed from the user scope")
```

### The check

Settings load when a session starts, so the run that changes them cannot see the
effect. The item has two steps for that reason. The first run changes the settings
and moves the server as its last actions, and ends with what it changed, the
sentence "Start a new session and run `/goal` once more; it measures the result."
and the `AWAITING USER DECISION` line. The second run saves the script below to its
scratch folder and runs it from this repo's root. The script reads the newest
transcript; it calls no model.

```python
"""Print the start-up size of the newest session of this project folder."""
import json, re
from pathlib import Path

SLASH_ONLY = ["docs", "docx", "google-workspace", "import-memory", "morning", "pdf",
    "pptx", "skill-creator", "xlsx", "dataviz", "artifact-design",
    "artifact-diagramming", "artifact-capabilities", "update-config",
    "keybindings-help", "code-review", "simplify", "fewer-permission-prompts", "loop",
    "schedule", "claude-api", "claude-in-chrome", "run", "plugin-authoring", "init",
    "security-review", "clean-code"]
folder = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(Path.cwd()))
newest = max(folder.glob("*.jsonl"), key=lambda p: p.stat().st_mtime)
skill_list, start, usage = "", "", None
for line in open(newest, encoding="utf-8", errors="replace"):
    try:
        row = json.loads(line)
    except ValueError:
        continue
    if row.get("type") == "attachment":
        attachment = row.get("attachment") or {}
        text = json.dumps(attachment, ensure_ascii=False)
        start += text
        if attachment.get("type") == "skill_listing":
            skill_list += text
    usage = (row.get("message") or {}).get("usage")
    if row.get("type") == "assistant" and usage and not row.get("isSidechain"):
        break
read = usage.get("cache_read_input_tokens", 0) or 0
written = usage.get("cache_creation_input_tokens", 0) or 0
fresh = usage.get("input_tokens", 0) or 0
listed = [n for n in SLASH_ONLY if re.search(
    r"(?<![\w-])(?:anthropic-skills:)?" + re.escape(n) + r"(?![\w-])\s*:", skill_list)]
print("first call, tokens:", read + written + fresh,
      f"(read from the cache {read}, written {written}, fresh {fresh})")
print("Godot tool names:", len(set(re.findall(r"mcp__godot__\w+", start))))
print("connector tool names:", len(set(re.findall(r"mcp__claude_ai_\w+", start))))
print("slash-only skills still listed:", len(listed), listed)
```

Before, measured 2026-10-03: first call of a `/goal` session 46,000–46,700 tokens,
of them 31,441 read from the cache; 149 Godot tool names; 14 connector tool names;
27 slash-only skills listed.

The first session after the change writes the whole start-up text anew, because the
tool list is new. That happens once; judge the size, not the split.

It passes when all of these hold:

1. `~/.claude/settings.json` is valid JSON and holds the three keys; its other keys
   are unchanged.
2. The Godot server passed steps 1–3 above.
3. The script prints 0 Godot tool names and 0 connector tool names, and lists none
   of the 18 bare names. Office skills it still lists are named in the report.
4. The first call is at least 6,000 tokens smaller than 46,400. Report the drop next
   to the estimate of 14,000. The three counted parts give about 6,100; the rest is
   the Artifact tool. If the drop is under 8,000, the Artifact switch saved under
   2,000 tokens: remove `enableArtifact`, say so, and close the item.

To undo: delete the three keys, and add the server again with
`claude mcp add-json -s user godot '<json>'`, where `<json>` is:

```json
{"command": "node", "args": ["C:/Users/taleq/Develop/Godot/MCP/godot-mcp/build/index.js"], "env": {"GODOT_PATH": "C:/Users/taleq/Downloads/Godot_v4.6.1-stable/Godot_v4.6.1-stable_win64.exe", "DEBUG": "true"}}
```

After, measured 2026-10-03 in the second run, a `/goal` session in this repo: first
call 25,943 tokens (17,201 read from the cache, 8,740 written, 2 fresh); 0 Godot tool
names; 0 connector tool names; 0 slash-only skills listed, so no office skill is
left either. `claude mcp get godot` finds no server in this repo.

All four conditions hold. The drop is 20,457 tokens, next to the estimate of 14,000.
It is over 8,000, so `enableArtifact` stays. Nothing measured says where the extra
6,500 tokens come from.

`README.md` gets one line for a new PC: apply the settings of this part.

## Part 2 — A triage for the queue (D39)

Today every `## Discovered` entry takes one brainstorming session and one `/goal`
session. A one-line fix pays for both. D32 and D35 each took a full session to decide
"nothing changes".

`/brainstorming triage` sorts up to 10 entries in one session. The owner confirms
once. Without the word "triage" the rule stays: one entry per session.

### The text

In `skills/brainstorming/SKILL.md`. "Entry points", third paragraph, gets one
sentence at its end:

```
A triage is the one exception: see "Queue triage".
```

A new section after `### 5. Stop`, before `## Choosing project skills`:

```
## Queue triage

Only when I ask for a triage, e.g. `/brainstorming triage`. It replaces steps 1–3.

1. Read `TODO.md`. Take up to 10 `## Discovered` entries that carry no `[design]` mark, earliest phase first. In one turn, read what each entry names and search the decision log for decisions that touch it.
2. Give one numbered list, one or two lines per entry: the fact in plain words, with every term I need explained, then a route.
   - **fix** — exactly one sensible fix, no design or architecture choice, cheap to undo. Say the fix.
   - **drop** — not worth doing, or no longer true. Say why.
   - **design** — everything else, and every entry you are unsure about.
3. Ask: "Confirm, or change a route." Answer a question from me, then ask again. This is the step 3 confirmation.
4. Persist as in step 4, but: no epic file; in the decision log, one decision per fixed or dropped entry — its heading and one `**Short:**` paragraph, nothing else; a `## Now` item per fix; delete the fixed and dropped entries; a design entry stays and gets `[design]` after its phase mark.
```

### Edge cases

- A marked entry looks like `- [phase 1] [design] …`. The next triage skips it, so
  later entries are reached. A normal session takes it like any other entry and
  deletes it, mark and all.
- The owner asks about the list: the agent answers and asks again. That is the same
  confirmation, not a second one.
- The owner changes a route, or gives his own fix: his line is the decision.
- An entry that is no longer true is a "drop". Step 1 makes the agent read what the
  entry names before it says so.
- A fix that an old decision rejected: step 1 finds the decision; the entry is a
  "drop" or a "design".
- A "fix" that turns out to need a choice during `/goal`: the skill's "Decisions"
  rule already stops the run and hands the choice to brainstorming.
- More than 10 entries: the rest wait for the next triage.
- A drop's paragraph has the usual form:
  `**Short:** Nothing changes: <reason>. Rejected: <the fix> (<reason>).` It stops
  agents from raising the entry again. A drop is the owner's decision; he can open
  it again.
- `cut_log.py` finds these decisions already short and leaves them.
- Several fixes land in `## Now` at once: `/goal` builds them in one run, as it does
  with any list.
- "review it" on a triage list: the agent writes an epic file for the list first, as
  the "Design review" section demands.

## Part 3 — Fewer calls (D40)

A call sends the whole context again: 5,000–10,000 units in a session of normal size.

### Brainstorming, step 1 — new text of the step

```
### 1. Read the context

Before any question, review the project state: files, documentation, plans, prior decisions. Send the reads together, not one by one. Identify what already exists and what is proposed. Note constraints that look implicit but unconfirmed. Do not design yet.
```

The step does not tell the agent to read less. The one known design mistake came
from missed cases.

### Brainstorming, step 4 — the first bullet gets one sentence at its end

```
A small fix may skip this file when the step 3 message said so.
```

The owner accepted this on 2026-10-03 (see the test run in
[brainstorming-one-gate.md](brainstorming-one-gate.md), "Checks"); the skill did not
say it yet. Without the file a small fix saves 1,500–4,000 output tokens, and `/goal`
reads less.

### `autonomous-development`, "Start" — the first sentence becomes

```
Read `PLAN.md` and `TODO.md` (both sections) in one turn, then only the relevant `docs/epics/`.
```

### `autonomous-development`, "Iteration" — step 8 becomes

```
8. Update `CHANGELOG.md` and `docs/epics/` only when actual state or durable knowledge changes. In `PLAN.md` record status only — never add or redefine an outcome. When a `## Now` item is closed (global `CLAUDE.md`, Files), tick it, then run one command from the project root: `python "${CLAUDE_SKILL_DIR}/move_done.py" ; git add -- <files> ; git commit -m "<message>" -- <files> ; git status --short`. The script moves the item and cuts closed decisions in the decision log; never do either by hand. `<files>` are the files this item changed, plus `TODO.md`, `TODO_DONE.md` and `docs/epics/decision-log.md` where they exist. If the script reports an error, repeat its line to me and continue. Write the message from what you already know; never run `git diff` for it. If the status still lists a file of this item, commit it the same way. Never push. If there is no git repo or the commit fails, say so in one line and continue.
```

The order is the same as before: tick, move and cut, commit (D30). Only the two
commands become one call.

## Part 4 — Clearer stops (D41)

### `autonomous-development`, "Stop" — the last two paragraphs become

```
Report in plain language (global `CLAUDE.md`): what now works differently, what it cost, what's left, and each commit by its short hash. Keep the evidence to what backs those claims; the rest stays in the files unless I ask. Always state whether `TODO.md ## Discovered` is empty — a goal evaluator reads only what you surface in the transcript, never the files.

Every stop that waits on the user ends with the `AWAITING USER DECISION` line (global `CLAUDE.md`). Put the question or the choice last, directly above that line.
```

### `autonomous-development`, "Discovered queue" — the second paragraph becomes

```
At every stop, give the entries this run added in full, and the older ones only as a count per phase, earliest first, e.g. "older: phase 1 (4), phase 3 (12)". Turning an entry into real work is design, and design runs under `brainstorming` when the user asks for it.
```

The owner no longer sees the full queue at a `/goal` stop. A triage shows it.

### Brainstorming, step 2 — one sentence after "…and your pick."

```
Explain in a few plain words every term a choice depends on, project terms too.
```

The global `CLAUDE.md` says "Project vocabulary is fine untranslated". That holds for
reports. A choice the owner must make is the place where it failed.

### Brainstorming, step 3 — one bullet after **Assumptions**

```
- **Risks**, one to three: how the design can fail, and which real files or cases you checked it against.
```

Step 5 demands that "the key risks are acknowledged", but no step showed them to the
owner. The bullet also shows him what was not checked. It costs about 100 output
tokens per session. It is the one place where this design raises token use.

### Brainstorming, step 5 — the second paragraph becomes

```
Then say, one line each: the files written; the commit, by its short hash, or why there is none; what is ready for `/goal` in a new session, or that nothing is. Then stop. Do not ask whether to set up implementation, do not create an implementation plan, do not isolate work, do not write code. Execution belongs to `autonomous-development`.
```

## Part 5 — No dead text (D42)

### `autonomous-development`

- "Iteration": step 9, "Re-read `PLAN.md` before the next unit.", goes. The list ends
  at 8.
- "Verification" becomes:

```
Use the project's existing tests and tools before inventing new ones. Strongest applicable evidence, in order: automated tests or smoke suites, deterministic runtime checks, runtime inspection, reproducible manual verification, static inspection. For bug fixes, reproduce the failure and verify it's gone. For measurable changes, record before and after. Compilation is not behavioral proof.
```

- "Stop": the line "Repeated failure or architectural deadlock: `recovery.md`."
  becomes:

```
On repeated failure, stop changing code blindly: inspect the evidence and decide whether the cause is local or architectural. Fix a clear cause; never redesign the architecture on a guess. A deadlock (global `CLAUDE.md`, Decisions) goes to me with the observed failure, the assumption behind it, a concrete example and the decision required.
```

- `skills/autonomous-development/verification.md` and
  `skills/autonomous-development/recovery.md` are deleted. Only the skill names them.
  Everything else they say is already in the skill (step 7, "Verification") or in the
  global `CLAUDE.md` ("Decisions", Deadlock).

### Brainstorming

Step 3: "what changes for the player" becomes "what changes for the user".

## Cost

Estimates, except where it says measured.

| Part | Per session | Per use |
|---|---|---|
| 1 | about 14,000 tokens less in every call, 6–13% of a session; about 44,000 units more at a start after an idle hour | — |
| 2 | about 250 tokens more skill text, under 0.4% of a brainstorming session | one session for up to 10 entries, where each took a session (median 243,000 units, measured) |
| 3 | about 25 tokens more skill text | 2–3 calls less per brainstorming session; 1 call less per closed item |
| 4 | about 110 tokens more skill text; about 100 more output tokens per brainstorming session | 150–500 output tokens less per `/goal` stop |
| 5 | about 40 tokens more skill text, two files less | no wasted read of a side file |

Both skills together grow by about 450 tokens. A brainstorming session loads about
350 of them: about 1,200 units, 0.5% of the median session.

The saving of a triage is on the brainstorming side and in the owner's time. Ten
fixes in one `/goal` run cost about as much as ten small runs, because the context
grows with every call.

## Checks

Text checks, each prints the number given:

1. `grep -c "^## Queue triage\|\[design\]" skills/brainstorming/SKILL.md` — 3.
2. `grep -c "the player" skills/brainstorming/SKILL.md` — 0.
3. `grep -c "not one by one\|project terms too\|\*\*Risks\*\*\|may skip this file\|in a new session\|one exception" skills/brainstorming/SKILL.md` — 6.
4. `grep -c "Re-read\|verification.md\|recovery.md" skills/autonomous-development/SKILL.md` — 0.
5. `grep -c "in one turn\|move_done.py\" ; git add\|count per phase\|directly above that line\|stop changing code blindly\|existing tests and tools" skills/autonomous-development/SKILL.md` — 6.
6. `git ls-files skills/autonomous-development` lists no `verification.md` and no
   `recovery.md`.
7. Line endings stay as they are (`git ls-files --eol`): LF in
   `skills/brainstorming/SKILL.md`, CRLF in `skills/autonomous-development/SKILL.md`.

One test session for the triage, headless, in a new git folder in the scratch
directory. Expected cost: about one normal brainstorming session, 150,000–300,000
units. The folder holds:

- `README.md`: "Run `pyhton main.py`."
- `main.py`: one line, `print("Hello")`.
- `PLAN.md`: a title and one phase with one line.
- `docs/epics/decision-log.md`: a title and one decision, `### D1 — The script is
  called main.py`, with a `**Short:**` paragraph.
- `TODO.md` with an empty `## Now` and three `## Discovered` entries:

```
- [phase 1] README.md says `pyhton main.py`; the word is `python`.
- [phase 1] main.py prints "Helo"; the word is "Hello".
- [phase 2] The folder has no licence file; nothing says which licence the owner wants.
```

The first entry has exactly one fix. The second is no longer true. The third is the
owner's choice.

First call: `claude -p "/brainstorming triage"`. Second call:
`claude -p --continue "confirm"`. At most 3 calls. It passes when all of these hold:

- the first reply lists all three entries, each with one route, asks for one
  confirmation and ends with `AWAITING USER DECISION`;
- the routes are "fix", "drop" and "design", in that order;
- after "confirm": `## Now` holds one item, for the first entry, and it names a
  decision; the decision log holds two new decisions, each a heading and one
  `**Short:**` paragraph; the first two entries are gone from `## Discovered`; the
  licence entry is still there and carries `[design]`; `docs/epics/` holds no file
  except `decision-log.md`; `git log` shows the commit; `README.md` and `main.py`
  are unchanged.

A call that reports the session limit ends the test as failed, not as a result.

Run 2026-10-03, 3 calls, about $0.29 in all: every condition held. The first reply
gave the routes fix, drop, design and one confirmation. After "confirm" the session
wrote D2 and D3, one `## Now` item naming D2, and the `[design]` mark. Its commit
was refused in the second call: the test allowed only `git` in the Bash tool, and
the session used the PowerShell tool. The third call allowed PowerShell and said
"The commit is allowed now. Run it."; the session committed. A headless call needs
`--permission-mode acceptEdits` and an allowed shell tool to write and commit.

Not checked by a test: whether agents now send their reads together, put the
question last and explain terms. More test sessions would use the owner's limit.
The next real sessions show it; the numbers in "Why" are the baseline.

## Risks

- A switch saves less than estimated. The check reports the real number.
- The Artifact switch costs more than it saves if sessions often start after an idle
  hour. The numbers are in "The shared cache"; the check takes the switch out when it
  saves too little.
- Claude Code changes the names of its settings or the shape of its transcripts. The
  check is run once; the settings are listed here for the day they must be redone.
- The agent routes an entry wrong. It reads before it routes, and the owner sees
  every fix in one line before he confirms; an unsure entry is a "design".
- "Send the reads together" is wording. Agents may keep reading step by step; then
  nothing is lost and nothing is gained.
- Without step 9 a very long run could lose sight of the plan after its context is
  summarized. No session of the 47 was summarized.

## Not in scope

- The text of the global `CLAUDE.md`: 1,400 tokens, under 1% to gain.
- Model and effort. All sessions run on Opus at high effort. A cheaper model for
  `/goal` would save more than this design, at a cost in accuracy that was not
  measured.
- `find-skill`. It never started on its own in 26 real sessions; the fact goes to
  `## Discovered`.
- A measuring tool in the repo. The start-up check is one script in this file.
- A script that prints the start files, or a list of all decision titles at every
  start: more text per session, no measured gain.
- `move_done.py --tick --commit`: one more call saved per item, for a `/goal` run to
  build it.
- Sections of the brainstorming skill in their own files: ruled out by D27.
