# Finding a library skill on demand

Status: confirmed by the owner 2026-10-02; the search was redesigned and confirmed
2026-10-03 (D19–D23). Decisions: [decision-log.md](decision-log.md), D15–D24.
Steps: `TODO.md ## Now`.

## Problem

`~/.claude/skills-archive/` is the owner's skill library: 929 skills with a
`SKILL.md`, which the owner adds to and changes over time. It is not a frozen
archive. Claude Code does not list it. Today a project gets library skills only when
the brainstorming of a new project or phase picks them (D11). A skill needed later,
or missed then, stays out of reach: the agent does not know the library exists.

The first build let a helper model read the whole list. One search then cost
400,000–900,000 tokens ("Measured 2026-10-03 — the cost"). The search below replaces
it.

## What changes

- A global skill, `find-skill`, in this repo at `skills/find-skill/`. `link.ps1`
  links it into `~/.claude/skills/` like the two workflow skills.
- The owner starts it with `/find-skill <topic>`. The agent does not start it alone
  (D56).
- A script does the matching, by keywords (D19). No model reads the list. The main
  agent picks from the script's short result; no helper is used (D23).
- Each skill has 20 or more generated keywords, written once by a model (D20).

## The list file

- Path: `~/.claude/skills-archive/INDEX.txt`. The first line holds the fingerprint.
  Then one line per skill: `<folder name>: <description> (<keywords>)`. The
  description is joined to one line: its quotes are removed first, then its words are
  joined with single spaces, so it has no space at either end and reads back unchanged
  (D110). The keywords are separated by `, `. A skill
  without keywords yet ends with ` ()`. The keyword group is always the last
  parenthesis pair of the line, and keywords never contain parentheses.
- Only the script reads this file. No model does, so its size costs no tokens.
- Script: `skills/find-skill/skill_index.py`.
- **Fingerprint:** a hash of every folder's name and its `SKILL.md` size and change
  time (D17). Measured: 14 ms for 929 skills. When the hash in the file differs, the
  script rebuilds the file first (about 1 s). Every command of the script does this
  check first, so the list is never stale when used. Nothing runs in the background.
- **A rebuild keeps keywords.** A skill whose name and description are unchanged
  keeps its keywords. A new skill, or one whose description changed, gets ` ()`.
- Loose files are skipped. Skills one folder deeper — a folder without a `SKILL.md`,
  and the sub-skills of a router: `docs/epics/skill-finder-nested.md` (D106).
- If the library folder is missing, the script says so and exits with an error; the
  finder reports it in one line and the work goes on without a skill.

## The keywords

- At least 20 per skill: synonyms and related terms an agent might use for the same
  need — other names of the technology, the wider field, typical tasks, common
  abbreviations. Not words the name or description already has; the script matches
  those anyway.
- Sonnet writes them, about 100 skills per call (D20).
- `python skill_index.py keywords` fills every skill that has none. For each batch it
  runs `claude -p --model sonnet` with the batch's names and descriptions in the
  prompt, checks the answer, and writes the keywords into `INDEX.txt`. It prints one
  progress line per batch. A skill whose answer has fewer than 20 keywords, or is
  missing, stays empty after the first round.
- The run reads every answer of a call and asks the still empty skills once more, in
  batches of 25: "A stopped answer (D79–D81)" below. A skill that is empty after
  that is named in the output; a later run asks it again.
- It never runs on its own. A search prints one last line when skills lack keywords:
  `<N> skills have no keywords yet: /find-skill --keywords`. The owner, or the agent
  when asked, starts it with `/find-skill --keywords`.
- A skill without keywords is still found by its name and description.

### A stopped answer (D79–D81)

Sonnet 5.5's safety filter can stop an answer in the middle. Claude Code then goes on
by itself inside the same call: a second answer, sometimes from Sonnet 5. The single
JSON result of a call holds only the last answer, so the lines written before the
stop were lost. Numbers: "Measured 2026-10-09".

**The call.** `ask_model` runs the same command with `--output-format stream-json
--verbose` in place of `--output-format json`. The output is one JSON object per
line. The script uses two kinds and skips every other line, also a line that is not
JSON:

- `"type": "assistant"` — one part of an answer. Its text is the `text` of every
  part of `message.content` whose `type` is `text`, joined. It can be empty.
- `"type": "result"` — the last line. It holds `is_error`, `usage`,
  `total_cost_usd` and `safety_stops`, as the single JSON object did. The script no
  longer reads its `result` text.

No `result` line, or `is_error`, is a `ModelError`, as before. Tokens and cost come
from the `result` line, as before; they cover every answer of the call.

**The answer text.** The texts of all `assistant` lines, in order, joined by a line
break. Before joining, every text except the last non-empty one loses its last line:
it may be cut in the middle, and a cut line can still hold 20 keywords. `parse_answer`
then checks each line as before. When two lines name the same skill, the later one
wins, as before.

**What the call returns.** `(answer, tokens, cost, stops)`. `stops` is the
`safety_stops` number of the `result` line, 0 when it is missing. The reading of the
output is its own function, so the tests feed it text and call no model.

**The retry round (D80).** After the batches of 100, `fill_keywords` asks the skills
that are still empty once more, in batches of `RETRY_BATCH_SIZE = 25`, in the same
order. Every empty skill is asked, also one that got too few keywords. Then the run
ends. No retry round when a call of the first round raised `ModelError`; a
`ModelError` in the retry round ends the run, as in the first round. There is no
third round and no option for the size.

**The output.**

```
batch 1/4: 19 of 100 skills filled, 19,345 tokens, $0.12
  the safety filter stopped this answer 2 times
batch 2/4: 100 of 100 skills filled, 39,113 tokens, $0.32
...
retry 1/4: 25 of 25 skills filled, 9,870 tokens, $0.07
...
```

The stop line appears only when `stops` is above 0, with `1 time` for one stop. The
two last lines stay as they are; the totals cover both rounds.

**The safety filter stays as it is (D81).** No prompt wording that hides a skill's
topic, and no choice of model made to avoid the filter. A skill the filter blocks
every time stays without keywords and is found by its name and description.

## The search

`python skill_index.py search <word>...` prints at most 8 skills, best first.

- A query word matches a skill when a word of the skill's name, description or
  keywords starts with it. Case does not matter. Query words shorter than 3 letters
  are ignored.
- Ranking: more different query words matched comes first. Then the score: 3 for a
  match in the name, 2 in the keywords, 1 in the description, per query word. Then the
  name, in alphabetical order.
- Each result line is `<name>: <description>`. When the description is longer than
  300 characters, the line is only `<name>` (104 of 929 skills on 2026-10-03).
- No match prints `none`.
- A router's line can end with the sub-skills that matched (D108):
  `docs/epics/skill-finder-nested.md`.

The agent's steps, in the skill:

1. Split the need into 1–5 topics, e.g. "Telegram bot", "Postgres". A single
   `/find-skill` topic is usually one topic.
2. For each topic, run one search with 3–8 words: the topic's own words plus other
   words for the same thing.
3. Leave out skills the session already lists. Choose at most 3 per topic, or none.

The agent calls the script by the skill's full base path. No subagent is used
(D23).

## After a match

The agent reads the chosen skill's `SKILL.md` and follows it in this session. Then,
depending on the mode:

- **A normal session:** it asks once: "Copy `<name>` into this project?" On yes, it
  copies the whole folder to the project's `.claude/skills/<name>/` and records the
  choice in the project's `docs/epics/decision-log.md`, if the project has one. From
  the next session on, the skill is listed. It does not commit.
- **`/brainstorming`:** the copy becomes a `## Now` item, as in "Choosing project
  skills".
- **`/goal`:** it does not ask. It appends a fact to `## Discovered`: "used library
  skill `<name>` for `<task>`; the project does not have it."

## The skill's frontmatter

The description is the only thing that makes the agent start the skill alone. Three
wordings exist (D18, D21, D56).

**The live wording**, since 2026-10-05 (D56). The skill starts only when the owner
types `/find-skill <topic>`:

```yaml
---
name: find-skill
description: Use when the user types /find-skill <topic>. Searches the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a fitting skill, uses it now, and offers to copy it into the project.
---
```

**The auto-start wording**, chosen by the owner (D18). Live from 2026-10-03, after
the new search passed check 2, until 2026-10-05. D56 removed it: the agent started
the skill alone in 0 of 26 real sessions.

```yaml
---
name: find-skill
description: MUST be used first, before any other step, whenever a task involves a specific language, engine, framework, service or kind of testing that no skill listed in this session covers, even a small task you could do alone. Also use when the user types /find-skill <topic>. Searches the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a fitting skill, uses it now, and offers to copy it into the project.
---
```

**The paused wording**, live on 2026-10-03 while the search was rebuilt (D21). It
started the skill alone in 0 of 10 runs:

```yaml
description: Search the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a skill that fits a topic, use it now, and offer to copy it into the project. Use when the user types /find-skill <topic>, and on your own whenever a task needs specialised know-how — a language, engine, framework, service or kind of testing — that no skill listed in this session covers.
```

The body follows "The search", "The keywords" (only the `--keywords` command) and
"After a match" above, in the owner's style: short sentences, under about 1.5 KB.

## Brainstorming change

Step 1 of "Choosing project skills" in `skills/brainstorming/SKILL.md` is replaced,
word for word, by:

```markdown
1. The skill library is `~/.claude/skills-archive/`, one folder per skill, which I change over time. Claude Code does not list it. Split the design into topics — language, engine, framework, domain, UI, kind of testing — and run the `find-skill` search for each topic. Never read the library or its list file yourself.
```

Steps 2–4 stay as they are.

## Measured 2026-10-01

Claude Code 2.1.287, headless. The full list of 929 descriptions, one sample task:
"A Telegram bot in Python, Postgres, Docker, a small React admin page."

- **Haiku:** 5 picks; 4 good, 1 off-topic (`fastapi-pro`). 16 s, about $0.13.
- **Sonnet:** 12 picks, all fitting, plus a topic not named (admin page security).
  5 s, about $0.36.

One sample shows both work, not which is better in general. The costs include
writing the list into the prompt cache once.

## Measured 2026-10-02

Claude Code 2.1.287, headless, after the first build (a helper model reads the list).

- **Check 1:** the skill adds 126 input tokens (28,149 → 28,275, same day, link
  removed and restored).
- **Check 2:** passes in 4 of 4 runs: Haiku only, `telegram-bot-builder` and
  `postgresql` named, a copy offered. About 50 s and $0.35–0.45 per run.
- **Check 3:** the agent started `find-skill` alone in 5 of 10 runs. When it did,
  it found `godot-gdscript-patterns`.
- **Check 4:** passes in 2 of 2 runs: Sonnet only, the whole list read, 8 skills.
- **The Read tool takes at most 25,000 tokens.** 300 list lines are about 25,800;
  200 lines are at most about 19,000.
- **Claude Code blocks `cd` into a folder outside the project.** The script is called
  by the skill's full base path. `$HOME` paths fail in Git Bash when
  `MSYS_NO_PATHCONV=1` is set, as in these checks.
- **A Sonnet helper loaded `find-skill` itself and started a Haiku helper.**
- **Haiku sometimes greps the list** after reading part of it, despite the rule. It
  still found the expected skills.

## Measured 2026-10-03 — the description

Three wordings, headless, each run stopped after 3 steps; the agent decides in its
first two. Times the agent started `find-skill` on its own:

| Wording | Godot task | Telegram bot task | "Explain git rebase" |
|---|---|---|---|
| v1, the first one, now the paused wording | 0 of 10 | 0 of 5 | 0 of 5 |
| v2, "Use BEFORE you write, review or debug code…" | 10 of 10 | 2 of 5 | 0 of 5 |
| v3, "MUST be used first…", the auto-start wording | 10 of 10 | 5 of 5 | 0 of 5 |

v1 fell from 5 of 10 (2026-10-02, full runs) to 0 of 10. The session's skill list
had grown in between. v3 costs about 12 tokens more per session than v1. A later
re-run of v3 is not valid: the account's session limit stopped it after 5 Godot runs
(5 of 5 started the skill).

## Measured 2026-10-03 — the cost

The first build, one search, from the JSON's model usage:

| Run | Helper | Helper tokens read | Main session tokens | Cost |
|---|---|---|---|---|
| `/find-skill`, run 1 | Haiku | about 897,000 | about 164,000 | $0.44 |
| `/find-skill`, run 2 | Haiku | about 407,000 | about 101,000 | $0.36 |
| brainstorming search | Sonnet | about 459,000 | about 101,000 | $0.59 |

- The list is about 77,000 tokens (211 KB), not the 50,000 first assumed.
- The helper reads it in 5 parts, and each of its steps sends everything read so far
  again. More steps, more tokens.
- The test runs of 2026-10-03 reached the account's session limit.
- Description lengths: half are 200 characters or shorter; 104 are over 300, 43 over
  400, the longest is 906.
- A plain word match on name and description: "godot" 2 skills, "telegram" or
  "postgres" 13, "react" or "admin" 42.

## Measured 2026-10-03 — the keywords

Claude Code 2.1.288. `python skill_index.py keywords` on the real library, 929 skills.

- **All 929 skills have keywords:** 20 at least, about 22 on average. No skill stayed
  empty. `INDEX.txt` is now 549 KB.
- **Cost:** about 472,000 tokens and $3.33 in 15 Sonnet calls, plus one call that was
  stopped and not measured. Of that, about $0.87 went to finding the prompt. A clean
  run would take 10 calls and about $2.50–3.60: one call for 100 skills cost
  $0.24–0.42 and 23,000–48,000 tokens.
- **The call's own start-up is small.** It runs without tools, skills or MCP servers
  and with a one-line system prompt: 3,050 tokens for a 2-skill trial.
- **A plain "write 20 to 30 keywords" prompt fails at 100 skills per call.** The
  model writes fewer keywords with every line: 22 on the first lines, 3–4 on the
  last. 3–4 of 100 lines passed the check. At 25 skills per call, 6 of 25 passed.
- **Numbered keywords fix it.** The prompt asks for exactly 22 keywords, numbered 1
  to 22 on each line. 100 of 100 lines passed. The script drops the numbers.
- **Some answers are lost whole.** In the full run, 2 of 8 batches filled 0 skills and
  one filled 37 of 100. A second run filled all 263. One answer seen during the
  prompt tests was only a notice that a safety classifier had stopped the output; the
  batch held security skills such as `active-directory-attacks`.

The three real-library checks:

- `search telegram postgres` lists `telegram-bot-builder` and `postgresql`: **passes**.
- Every skill has at least 20 keywords: **passes**.
- `search chatbot messenger database` lists `telegram-bot-builder`: **fails**.
  - With keywords the skill matches, by "chatbot" only. It is number 70 of 77
    matches, so it is not among the 8 printed. Without keywords it does not match at
    all (44 matches).
  - "messenger" matches no skill in the library. "database" is not among the skill's
    words or keywords.
  - 4 skills match two of the three words and come first: `ai-engineer`,
    `automate-whatsapp`, `rag-engineer`, `rag-implementation`. Then come skills with
    "database" in the name (3 points), ahead of a keyword match (2 points).
  - `search chatbot` alone puts the skill at number 17 of 18.

Work stopped here, as the `## Now` item says. The owner then changed the check to a
one-topic query (D24). One-topic queries, the skill's place with keywords / without:

| Query | With keywords | Without |
|---|---|---|
| `messaging chatbot commands` | 7 of 54 | no match |
| `chatbot messaging webhook` | 9 of 65 | no match |
| `chatbot messenger` | 17 of 18 | no match |
| `chatbot messenger messaging` | 41 of 44 | no match |
| `chatbot bot messenger` | 3 of 48 | 4 of 17 |

The new check passes, at place 7 of the 8 printed. Other synonym-only queries still
miss the skill. A query with the topic's own word "bot" finds it with or without
keywords.

## Measured 2026-10-03 — the headless checks

Claude Code 2.1.288, headless, the session's model Opus 5.5, the new search. All
four checks pass. 19 runs, about $3.20.

- **Check 1:** the skill adds 126 input tokens (28,994 → 29,120) and the session
  lists it. The auto-start wording adds about 21 more (29,141).
- **Check 2:** one run. It named `telegram-bot-builder`, `postgresql` and
  `postgres-best-practices` and offered a copy. Only the session's model ran. 133,490
  input tokens in 8 steps, $0.28. The limit is 150,000. Two searches, then three
  skill files read.
- **Check 3**, with the auto-start wording: the agent started `find-skill` alone in
  10 of 10 Godot runs and in 0 of 5 "git rebase" runs. A Godot run read about 89,700
  tokens in its 3 steps, $0.16.
- **Check 4:** one run. Only the session's model ran; 8 skills proposed, 5 more named
  as found but not proposed. 204,451 input tokens in 16 steps, $0.30. It ran 8
  searches, one per step. Two tries to run all searches in one command were refused
  by the test's permission rule, which allows only commands that start with `python`.
- **Most of a search's tokens are the session's own start-up text, sent again on
  every step:** about 29,000 tokens per step. The script's result lines are a few
  hundred tokens.

## Measured 2026-10-09 — answers the safety filter stops

Claude Code 2.1.295. The library after the update to v19.1.0: 2,568 skills, 2,199 of
them without keywords.

- **The owner's two runs left 691 skills empty for $7.35.** Run 1: 22 calls, 1,233
  of 2,199 skills filled, 744,454 tokens, $5.43; 6 batches filled 0 and 7 more
  filled 6–87. Run 2: 10 calls, 275 of 966 filled, 333,333 tokens, $1.92; 6 batches
  filled 0 and one filled 1. The first batch (`007` .. `andrej-karpathy`) filled 0 both times.
- **The cause, read from the streamed output of one call.** Sonnet 5.5 wrote 19
  lines. Then an event said "Sonnet 5.5's safeguards stopped the response above ·
  continuing once with that noted", and Claude Code added a message that a safety
  classifier had stopped the answer. The second answer of Sonnet 5.5 was a note of
  129 characters. Then an event `model_refusal_fallback` followed, with the category
  `cyber`, from `claude-sonnet-5-5` to `claude-sonnet-5`, and Sonnet 5 wrote the
  other 81 lines. The `result` line said `num_turns: 2`, `safety_stops: 2`,
  `is_error: false`, and its `result` text held only the last answer.
- **Four test calls, $0.92; `INDEX.txt` was not written by them:**

  | Batch | Last answer only | Every answer |
  |---|---|---|
  | 1, single JSON result | 59 of 100 | not kept |
  | 1, streamed | 81 of 100 | 100 of 100 |
  | 3, `azure-keyvault-py` .. `code-of-conduct` | 100 | 100, no stop |
  | 5, `gemini-api-integration` .. `improve-codebase-architecture` | 100 | 100, no stop |

- **Both stops of batch 1 cut the same line:** `accounting-software-selection`, the
  20th skill, one line before `active-directory-attacks`. In the streamed call the
  cut line had 11 keywords, the last one cut; Sonnet 5 wrote it again whole.
- **A batch of attack skills can pass.** Batch 5 held 40 `hunt-*` skills and had no
  stop.
- **A call that fills 0 was not seen.** Such calls of the owner's runs used about
  19,000 tokens. That fits a first answer of about 20 lines and a second answer
  that is only a note, with no switch to Sonnet 5. This is a reading of the token
  numbers, not a measurement.
- **The 300 good lines of the test calls are in `INDEX.txt`,** written by a one-off
  script at the owner's word. 391 skills are left without keywords.

## Measured 2026-10-09 — the keyword run with the retry round

The owner's run on the real library, with the build of D79–D81. 391 skills had no
keywords before it.

- **All 391 skills are filled; none is still empty.** 8 calls, 137,050 tokens, $1.08.

  | Call | Filled | Tokens | Cost | Stops |
  |---|---|---|---|---|
  | batch 1/4 | 24 of 100 | 24,289 | $0.22 | 2 |
  | batch 2/4 | 100 of 100 | 27,960 | $0.22 | 0 |
  | batch 3/4 | 100 of 100 | 29,789 | $0.24 | 0 |
  | batch 4/4 | 91 of 91 | 19,403 | $0.14 | 0 |
  | retry 1/4 | 25 of 25 | 14,347 | $0.11 | 2 |
  | retry 2/4 | 25 of 25 | 9,069 | $0.06 | 0 |
  | retry 3/4 | 25 of 25 | 9,011 | $0.06 | 0 |
  | retry 4/4 | 1 of 1 | 3,182 | $0.01 | 0 |

- **The four batches cost $0.82 and filled 315 skills.** The retry round cost $0.24
  and filled the other 76.
- **The safety filter stopped 2 calls, 2 times each.** Batch 1 kept 24 lines and
  left 76 skills empty. Retry 1 was stopped too and still filled all 25.
- **The estimate was 4 calls and up to 16 small ones, about $1–2.** The run needed 4
  small ones.

## Testing

Unit tests in `skills/find-skill/test_skill_index.py`, on a temporary library. The
model call is one function; the tests replace it and never call a model.

- The list: first build; no rebuild when nothing changed; rebuild after a skill is
  added, removed, edited, and copied in with old dates; a folder without `SKILL.md`
  skipped; a multi-line description joined; a missing library gives an error; a
  description that ends with a parenthesis is read back whole.
- Keywords: a rebuild keeps them for an unchanged skill and drops them when the
  description changed; `keywords` fills only empty skills, in batches; an answer with
  fewer than 20 keywords, an unknown name or a missing skill is refused and named.
- A stopped answer (D79–D80), on streamed output written by hand in the test: the
  lines of two answers are both accepted; the cut last line of the first answer is
  dropped, also with 20 keywords; a later line for the same skill wins; a line that
  is not JSON is skipped; no `result` line and `is_error` give a `ModelError`;
  tokens, cost and stops come from the `result` line. The retry round asks only the
  still empty skills, in batches of 25, once; no retry round when nothing is empty
  or after a `ModelError`; the stop line is printed only for a stopped answer.
- The search: a match by name, by description and by keyword; a word start matches
  ("postgres" finds "postgresql"); ranking as defined; at most 8 results; a
  description over 300 characters gives the name only; `none`; the "no keywords yet"
  line appears only when some skill lacks them.

On the real library, after `keywords` has run:

- `search telegram postgres` lists `telegram-bot-builder` and `postgresql`.
- `search messaging chatbot commands` lists `telegram-bot-builder`; without the
  generated keywords it does not (D24). One topic, in words the skill's own text
  does not have.
- Every skill has at least 20 keywords, except skills the output names.

One real call for the streamed output (D79): `python skill_index.py --library <a
temporary library of 2 skills> keywords`. Done when both skills are filled. About
3,000 tokens.

Headless checks from a new empty scratch folder, `claude -p --output-format json`
with `MSYS_NO_PATHCONV=1` in Git Bash. They use the account's limit: run each check
once unless it says otherwise, and stop when a run reports the session limit.

1. "Reply OK", with the link removed and then restored on the same day: the skill
   adds at most about 150 input tokens, and the session lists `find-skill`.
2. `/find-skill telegram bot that stores data in postgres`: the result names
   `telegram-bot-builder`; the JSON's model usage shows only the session's own
   model; the run reads at most 150,000 input tokens in total.
3. Retired by D56, 2026-10-05: the live wording has no auto-start, so nothing is left
   to check. It was, with the auto-start wording: on "Write a Godot 4 GDScript state
   machine for an enemy" the agent starts `find-skill` on its own in at least 9 of 10
   runs, and in 0 of 5 on "Explain in two sentences what git rebase does". Each run
   stops after 3 steps (`--max-turns 3`).
4. Brainstorming's step 1–3 on a sample design: the JSON's model usage shows only the
   session's own model, and the list has at most about eight skills.

Manual check by the owner, in interactive mode: open `claude` in an empty folder,
type `/find-skill godot shaders`. Done when it shows matches and offers a copy.

## Ruled out

- **A model that reads the whole list** (the first build, D16). 400,000–900,000
  tokens per search.
- **A Sonnet helper that picks from the script's results** (D22, withdrawn by D23).
  About 20,000–30,000 more tokens per search for a choice among 8 lines.
- **Keywords taken from the description by the script.** They repeat words the
  script matches anyway and add no synonyms (D20).
- **Filling missing keywords during a search.** A normal search would spend model
  tokens without being asked (D20).
- **A background watcher for the list.** A process that must start with Windows and
  can die silently (D17).
- **Rebuilding by hand.** A forgotten run leaves an old list without warning (D17).
- **A rule in the global `CLAUDE.md` instead of a skill.** It loads in full in every
  session and gives no `/find-skill` command (D15).
- **Copying without asking.** Skills would pile up in projects without the owner's
  choice; each adds a list line to every session (D15).
- **A keyword run without a retry round.** A batch can stop at the same skill in
  every run, so the owner would start several runs by hand (D80).
- **A mark for skills the safety filter blocks.** No such skill was seen in the test
  calls, and the mark needs a new list format. It is the next step if a real run
  shows them (D80).
- **A way around the safety filter.** A prompt that hides the topic, or a model
  chosen to avoid the filter (D81).

## Risks

- **The agent's words match no skill.** The 20 keywords per skill are the lever; the
  "messaging chatbot commands" check shows whether they work.
- **A broad word returns 8 weak matches.** The agent sees the descriptions and picks
  none; the owner declines the copy.
- **New skills wait for keywords.** They are found by their own words until the
  owner runs `/find-skill --keywords`; each search says how many wait.
- **The keyword run costs more than planned.** About 10 calls for 929 skills; the
  first run's tokens are measured and recorded.
- **Claude Code changes its streamed output.** The script reads that format; it was
  checked on version 2.1.295 only. After a change a run fills 0 skills, and the unit
  tests do not see it. The one real call of "Testing" does.
- **The retry stops at the same skill again.** Up to 24 skills behind it in that
  batch of 25 stay empty. The last line names them; a later run asks them again.
- **A skill is blocked every time.** It stays empty, each run asks it again, and
  each search counts it as waiting. None was seen in 4 calls, which is few.
