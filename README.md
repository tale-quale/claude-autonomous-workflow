<div align="center">
<img src="docs/assets/logo.svg" width="160" alt="claude-autonomous-workflow logo">
<h1>claude-autonomous-workflow</h1>
<p><b>A token-efficient workflow for Claude Code: plan with <code>/brainstorming</code>, build with
<code>/goal</code>, and let a script run both for hours without you.</b></p>
<p>
<a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="license: MIT"></a>
<a href="#requirements"><img src="https://img.shields.io/badge/tested%20on-Windows-blue" alt="tested on: Windows"></a>
<a href="#requirements"><img src="https://img.shields.io/badge/Python%203-no%20dependencies-blue" alt="Python 3: no dependencies"></a>
<a href="https://claude.com/claude-code"><img src="https://img.shields.io/badge/built%20for-Claude%20Code-D97757" alt="built for: Claude Code"></a>
</p>
</div>

This repo holds a complete, tested setup for working with
[Claude Code](https://claude.com/claude-code), Anthropic's coding agent. It gives you:

- one global `CLAUDE.md` with working rules for every project;
- two core skills: `brainstorming` designs, `autonomous-development` builds;
- `auto_loop.py`, a script that runs design and build sessions in turn, unattended,
  until your plan limit or your work runs out;
- two extra skills: `find-skill` (search a large skill library) and `genre-research`
  (study mobile app store reviews).

Every rule here was measured on real sessions. The main goal is simple: **get
reliable work from the agent at the lowest token cost.** Your plan's 5-hour and weekly
limits then last longer.

## Contents

- [The idea in one picture](#the-idea-in-one-picture)
- [How it saves tokens, and how much](#how-it-saves-tokens-and-how-much)
- [Requirements](#requirements)
- [Install](#install)
- [Make it yours: language level and other settings](#make-it-yours-language-level-and-other-settings)
- [Daily use by hand](#daily-use-by-hand)
- [The auto loop: `auto_loop.py`](#the-auto-loop-auto_looppy)
- [The extra skills](#the-extra-skills)
- [Does it work with other agents?](#does-it-work-with-other-agents)
- [Repo layout](#repo-layout)
- [About this project](#about-this-project)
- [License](#license)

## The idea in one picture

The workflow has two modes. They never mix.

- **`/brainstorming` decides.** It turns an idea or an open question into a written
  design. It never changes code.
- **`/goal` builds.** It builds exactly one planned item, checks it, commits it, and
  stops. It never invents scope or design.

```mermaid
flowchart LR
    I[Idea or question] --> B["/brainstorming"]
    B -->|writes| P["PLAN.md<br/>docs/epics/<br/>TODO.md ## Now"]
    P --> G["/goal<br/>one item per session"]
    G -->|commits code| C[CHANGELOG.md<br/>TODO_DONE.md]
    G -->|finds a side problem| D["TODO.md ## Discovered"]
    D --> T["/brainstorming triage"]
    T -->|small fix| P
    T -->|needs design| B
```

All state lives in plain files in your project:

| File | What it holds |
|---|---|
| `PLAN.md` | The roadmap, in phases. Under 150 lines. |
| `TODO.md` | Open work only. `## Now` is ready to build. `## Discovered` holds raw findings. |
| `TODO_DONE.md` | Closed items, moved there by a script. Never read whole. |
| `docs/epics/` | Designs, requirements and the decision log. |
| `CHANGELOG.md` | What was done. |

Each fact has one home. An agent reads only the file that the current step needs.

When the agent needs you, its reply ends with the exact line
`AWAITING USER DECISION`. A loop or a script can match that line. It does not have to
guess from the text.

## How it saves tokens, and how much

Claude Code sends the whole context again on every call. So a long start-up text, a
long session or a big file read costs you on every following call. The tricks below
attack exactly that.

"Units" below are weighted tokens: a fresh input token is 1, a cache read 0.1, a cache
write 2, an output token 5. These are API price ratios. Anthropic does not publish how
the plan limit counts tokens.

| Trick | Effect | Source |
|---|---|---|
| Unused tools and skills are hidden from the start-up text (settings keys) | First call of a session: 46,400 → 25,900 tokens | measured |
| A 935-skill pack moved out of the global skill list into an archive | about 7,500 tokens less at every session start | measured size |
| One item per `/goal` session, items sized for one session | about 11% fewer units overall, 33% fewer in the longest session | measured on 21 sessions |
| Triage sorts up to 10 findings in one session | one session instead of up to 10 (median 243,000 units each) | measured median |
| Closed decisions shrink to one short paragraph, cut by a script | decision logs about 50% smaller | measured on 3 projects |
| Scripts move closed items and cut logs; no model reads the whole file | a model never reads `TODO_DONE.md` whole | design rule |
| `/find-skill` matches by a keyword script, not by a helper model | one search: 400,000–900,000 → about 133,000 tokens | measured |
| `/genre-research`: a cheap model reads 3,300 reviews; Claude reads only counts and quotes | Claude reads about 65,000 tokens; the cheap model costs about $0.40 | measured |
| No helper agent for a job the main agent can do | a helper costs 15,000–30,000 tokens of start-up text | measured range |
| The auto loop itself is a script | the loop uses no tokens; only its sessions do | by design |
| Short reports, no repeated queue lists at each stop | 150–500 output tokens less per stop | estimate |

**All together (estimate):**

- A normal build or design session costs about **20–35% fewer units** than the same
  work with a default setup. The start-up text is about half its old size, and
  sessions stay short.
- Some jobs cost **70–90% less**: sorting the queue, searching the skill library,
  reading store reviews.
- These numbers combine measured parts. The total was not measured in one A/B test.

> [!NOTE]
> A live check suggests that cache reads count almost nothing toward the
> plan limit. So the start-up savings help your API bill more than your plan limit.
> Short sessions and fewer sessions help both.

Every number has its source in [docs/epics/](docs/epics/), for example
[cheaper-sessions](docs/epics/cheaper-sessions.md),
[one-item-sessions](docs/epics/one-item-sessions.md) and
[workflow-audit](docs/epics/workflow-audit.md).

## Requirements

- [Claude Code](https://claude.com/claude-code), on a Pro or Max plan. The auto loop
  reads your plan limits. On a Max plan its designs run on the strongest model.
- Windows with PowerShell. The setup script and the auto loop were built and tested on
  Windows only. See [Install](#install) for macOS and Linux.
- Git. Each project must be a git repo.
- Python 3. The scripts use only the standard library: no `pip install`.
- Optional: an [OpenRouter](https://openrouter.ai) key in the user variable
  `OPENROUTER_API_KEY`. The auto triage, the auto loop and `/genre-research` need it.
  The auto loop's checks cost less than $0.01 per run. Each auto triage sends the
  project line, the text of the findings and the proposals to OpenRouter.

## Install

1. Fork or clone this repo. A fork is better: you will edit the rules.
2. In PowerShell, in the repo folder, run:

   ```powershell
   .\link.ps1
   ```

   It needs no admin rights. It writes one import line into `~/.claude/CLAUDE.md`. It
   links the four skills into `~/.claude/skills/` as folder links (junctions). It
   changes nothing if a real file or folder is already there.
3. Start a new Claude Code session. It now loads the rules and the skills.

Edit the files in this repo, not in `~/.claude`. Every new session uses them at once.
Run `.\link.ps1` again after you move or rename the repo folder.

> [!WARNING]
> **macOS or Linux:** the first of the manual commands below overwrites your global
> `~/.claude/CLAUDE.md`. Back it up first.

<details>
<summary><b>macOS or Linux:</b> create the same links by hand</summary>

```sh
echo "@$PWD/CLAUDE.md" > ~/.claude/CLAUDE.md   # overwrites your global CLAUDE.md
for s in autonomous-development brainstorming find-skill genre-research; do
  ln -s "$PWD/skills/$s" ~/.claude/skills/$s
done
```

The skills should work there. `auto_loop.py` was never run on macOS or Linux; Ctrl+X
works only on Windows.

</details>

> [!TIP]
> Optional, but it saves the most: hide the features you do not use from the
> start-up text.

In `~/.claude/settings.json`:

```json
{
  "enableArtifact": false,
  "disableClaudeAiConnectors": true,
  "skillOverrides": {
    "anthropic-skills:pptx": "user-invocable-only",
    "simplify": "user-invocable-only"
  }
}
```

`"user-invocable-only"` hides a skill from the model, but you can still type
`/name`. Hide only skills that you never want the agent to start alone. The full list
used here and the check: [cheaper-sessions](docs/epics/cheaper-sessions.md), Part 1.

<details>
<summary><b>Optional, if you use the auto loop:</b> a hook that holds your manual sessions off a project</summary>

It holds them off while the loop runs in that project. Add this to
`~/.claude/settings.json`, with your own full path:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write|NotebookEdit|Bash|PowerShell",
        "hooks": [
          { "type": "command", "command": "C:/Users/you/.claude/skills/brainstorming/loop_lock.sh" }
        ]
      }
    ]
  }
}
```

It refuses file edits and changing git commands there until the loop ends. It uses no
tokens without a loop, and adds about 0.1 seconds to each edit and shell call (about
1 second while the loop runs). Tested on Windows only.

</details>

## Make it yours: language level and other settings

`CLAUDE.md` holds the rules of the original author. Read it once and change what does
not fit you. The most useful places:

- **English level.** The section `## Language style` asks for plain English at level
  B1: short sentences, common words, active voice. It applies to the agent's
  explanations only, never to code. Change the level, or delete the section if you
  want normal prose. You can also ask for another language here.
- **How to talk to me.** Short chat reports; details go to files. Change it if you
  prefer long reports.
- **Decisions.** What the agent may decide alone, and when it must stop and ask.
- **Discovered findings.** Side problems go to `## Discovered`, not into the current
  change.

`.claude/CLAUDE.md` holds rules for work on this repo only. Its main rule: the agent
must refuse a skill design that raises token cost, explain why with numbers, and offer
a cheaper design. You can copy that rule into your own tool projects.

## Daily use by hand

1. **Plan.** Type `/brainstorming` and describe an idea. The skill asks questions,
   shows options with their cost, and writes the result: a phase in `PLAN.md`, a design
   in `docs/epics/`, and small items in `TODO.md ## Now`.
2. **Build.** Type `/clear`. Then type `/goal` as a command, with the line from
   [`skills/autonomous-development/SKILL.md`](skills/autonomous-development/SKILL.md),
   section "Goal condition". A pasted `/goal` line sets no goal.

   ```
   /goal Follow the autonomous-development skill: build the next open item of
   TODO.md ## Now until its acceptance criteria pass and verification is green,
   then stop. The goal is equally met when the response ends with the literal
   line AWAITING USER DECISION. End with a report of what changed, the evidence,
   and any new ## Discovered entries with their phase.
   ```

   The agent builds one item, runs the checks, commits (it never pushes), and stops.
3. **Repeat** step 2 for the next item. A fresh session for each item keeps the
   context small.
4. **Sort findings.** The builds add side problems to `## Discovered`. Type
   `/brainstorming triage` to sort up to 10 of them in one session: fix, drop or
   design. `/brainstorming triage auto` decides the light ones without you (needs the
   OpenRouter key).

When the agent ends with `AWAITING USER DECISION`, it waits for you. Answer, and it
goes on.

## The auto loop: `auto_loop.py`

A script that runs the whole cycle without you. Before each step it reads `TODO.md`
and picks the next job:

1. **triage** of new findings;
2. **build** of the next open item;
3. **design** of a finding that needs one, with no questions to you.

Each step is a new headless Claude Code session (`claude -p`). The script holds no
model and spends no tokens itself.

**Start it** in PowerShell, in the root of a project:

```powershell
python "$HOME\.claude\skills\brainstorming\auto_loop.py"
```

By default it runs until your weekly limit. At the 5-hour limit it waits for the reset
and goes on. Common options:

| Option | What it does |
|---|---|
| `6` (a number) | Start at most 6 sessions. |
| `--until 5h` | Stop near the 5-hour limit, instead of waiting for its reset. |
| `--week-line 60` | Stop before the weekly limit reaches 60%. Keeps time for your own work. |
| `--ask` | When a build waits for you, ask at once and pause up to 50 minutes. |
| `--watch` | Show live what each session does, in the same terminal. |
| `--g-effort high` | More thinking for builds (default `medium`). Also `--b-effort`, `--r-effort`. |
| `--pass 0.8` | Let the model decide fewer findings alone. |
| `--review 0.5` | Send more designs to a review by a Skeptic helper. |

**What keeps it safe:**

- A design that spends money, reaches outside the project, or deletes data that git
  cannot restore is never decided by the model. It stays a draft for you.
- The loop never designs a new phase. Only you shape a phase, in `/brainstorming`.
- It never pushes. Each session commits its own work, so `git` can undo anything.
- It stops on a failed session, on files left uncommitted, and on no progress.
- Its OpenRouter key is not passed to build sessions, so project code cannot spend it.

**Stop it** with Ctrl+X: the current session finishes, then the run stops. Ctrl+C
stops at once.

**What you get:** live progress lines, then a list `waits for you:` with each open
question, and a summary. The report is saved to
`~/.claude/auto-loop-reports/<project>-<date>-<time>.txt`.

```
10:47 |  Plan used now: 5-hour 12%, week 31%.
10:47 |  Session 1 started: triage of 2 new queue entries. Opus, effort medium, up to 30 minutes.
11:02 |  Session 1 finished after 15 minutes: 2 entries handled. Plan used: 5-hour 18%, week 33%.
11:02 |  Session 2 started: build of 1 open item. Opus, effort medium, no time limit.
12:15 |  Session 2 finished after 1 hour 13 minutes: 1 item closed. Plan used: 5-hour 100%, week 38%.
12:15 |  The 5-hour limit is 100% used. The run waits for its reset at 13:30.
```

> [!WARNING]
> Don't work in the project while a run goes on: a session may commit your unfinished
> edits. An optional hook holds your manual Claude sessions off; see [Install](#install).
> Full manual: [docs/auto-loop-manual.md](docs/auto-loop-manual.md).

## The extra skills

Only you start them; the agent never starts them alone. `genre-research` is also
hidden from the skill list, so it costs no start-up tokens.

- **`/find-skill <topic>`** searches your own skill library in
  `~/.claude/skills-archive/` (for example a large community collection). A script
  matches keywords, the agent picks from at most 8 results and uses the skill at once.
  `/find-skill --update` brings the library to the newest release of its source and
  keeps your own edits. Design: [skill-finder](docs/epics/skill-finder.md).
- **`/genre-research <store links>`** studies about 20 apps of one mobile genre in the
  App Store and Google Play. A cheap model reads the reviews; Claude writes what players
  love, hate and pay for into a research epic. About $0.40 per run on OpenRouter.
  It sends public store reviews to OpenRouter. Design:
  [genre-research](docs/epics/genre-research.md).

## Does it work with other agents?

Partly.

- **The method works anywhere.** Plan and build in separate sessions, one item per
  session, state in `PLAN.md` and `TODO.md`, a fixed stop line. Any agent that reads an
  instruction file can follow it: Codex CLI (`AGENTS.md`), Gemini CLI (`GEMINI.md`),
  Cursor or Windsurf rules, Aider. Copy `CLAUDE.md` and the text of the two core
  `SKILL.md` files into that file.
- **The tools are Claude Code only.** Skills, `/goal`, the settings keys and
  `auto_loop.py` (it calls `claude -p` and reads Claude Code's plan limits) need Claude
  Code. They were not tried with another agent.

## Repo layout

```
CLAUDE.md                 global rules, imported into every session
.claude/CLAUDE.md         rules for work on this repo only
link.ps1                  links CLAUDE.md and the skills into ~/.claude
skills/
  brainstorming/          design skill, auto triage, auto design, auto_loop.py
  autonomous-development/ build skill, move_done.py, cut_log.py
                          cut_plan.py: cuts done phases in PLAN.md to heading and links
  find-skill/             library search and update scripts
  genre-research/         store review research
docs/
  auto-loop-manual.md     full manual of the loop
  epics/                  one design per feature, plus decision-log.md
PLAN.md, TODO.md, CHANGELOG.md   this workflow's own plan and history
```

Run the tests with `python -m unittest` in a skill folder.

## About this project

This workflow is built with itself: every change went through `/brainstorming` and
`/goal`. Since September 2026 it has, as of December 2026:

- 15 phases of work, each with a measurable "done when" condition;
- 226 recorded decisions, each with its reason and the options it rejected;
- 38 design documents, many with measured costs before and after;
- 449 unit tests for its Python scripts.

What it shows, for a reader who evaluates the author's work:

- **LLM cost engineering.** Token costs measured from real session transcripts, then
  cut where the data showed waste. Ideas that did not hold up in measurement were
  dropped and documented.
- **Agent orchestration.** An unattended loop over headless agent sessions, with plan
  limit handling, resume after a cut, and safe stop rules.
- **Prompt and skill design.** Rules that make an agent stop and ask instead of
  guessing, and a strict split between deciding and building.
- **Practical Python.** Standard-library scripts with tests; no dependencies.

Issues and ideas are welcome.

## License

[MIT](LICENSE). You may use, change and share it, also in commercial work. Keep the
license text with your copy.

<details>
<summary>Credits for the <code>brainstorming</code> skill</summary>

The `brainstorming` skill and its review roles
([`review-roles.md`](skills/brainstorming/review-roles.md)) began from the skills
`brainstorming` and `multi-agent-brainstorming` of the collection
[sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills). The
text was changed: I rewrote it for this workflow. The collection gives its written texts
under [CC BY 4.0](https://github.com/sickn33/agentic-awesome-skills/blob/main/LICENSE-CONTENT),
unless a text names its own license. These two skills name the MIT license:
`brainstorming` is adapted from [obra/superpowers](https://github.com/obra/superpowers)
([MIT](https://github.com/obra/superpowers/blob/a08f088968d0789a44a4f5f5f7d8d6bbe46a0b44/LICENSE),
Copyright (c) 2025 Jesse Vincent), and `multi-agent-brainstorming` was submitted by
munir-abbasi
([MIT](https://github.com/sickn33/agentic-awesome-skills/blob/ae3d038711182b5f81b7f6b1588be38a6aa6b12e/LICENSE),
Copyright (c) 2026 Antigravity User).

</details>

> Keywords: Claude Code workflow, CLAUDE.md template, Claude Code skills, autonomous
> coding agent, AI agent loop, token optimization, prompt caching, headless
> `claude -p`, `/goal`, AI pair programming, agentic software development.
