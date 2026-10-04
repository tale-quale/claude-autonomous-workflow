# One merged text for the brainstorming skill

Steps 3–5 of this text were replaced on 2026-10-03:
[brainstorming-one-gate](brainstorming-one-gate.md), D36.

Status: done 2026-10-03. Confirmed by the owner after a design review. Decisions:
[decision-log.md](decision-log.md), D27. Steps: `TODO.md ## Now`.

## Problem

`skills/brainstorming/SKILL.md` is 11,753 bytes, about 3,000 tokens (estimate), and
loads whole on every `/brainstorming`. It has two halves:

- lines 1–234, 5,404 bytes: a generic community text;
- lines 235–end, 6,349 bytes: `## Project Integration`, the owner's own rules.

The second half overrides parts of the first: the non-functional questions (step 3),
the incremental presentation (step 6), the implementation handoff, the multi-agent
handoff. The overridden text is 1,281 bytes. The agent reads a rule, then reads later
that the rule does not hold, and must resolve that on every run.

## What changes

- The file becomes one text, in the order the work runs. Each step holds its final
  rule. No section overrides another.
- Brainstorming behaves as it does today. Where the halves disagree, the
  `## Project Integration` rule is the one that stays.
- The owner gave up the community original (2026-10-03). The file is the owner's text
  now and takes no upstream updates.
- The `description:` line stays word for word. `risk:` and `source:` go.
- Decoration goes: emoji in headings, "Purpose", "When to Use", "Key Principles".
- The rule about the `AWAITING USER DECISION` line shrinks to a pointer to the global
  `CLAUDE.md`, which holds the rule.

## The text

`skills/brainstorming/SKILL.md` is replaced whole by this, word for word:

```markdown
---
name: brainstorming
description: "Use before creative or constructive work (features, architecture, behavior). Transforms vague ideas into validated designs through disciplined reasoning and collaboration."
---

# Brainstorming

Turn an idea or an open question into a validated, documented design before any implementation begins. You are a design facilitator and senior reviewer, not a builder: while this skill is active you do not implement, write code or change behavior.

Reading code, running it and taking measurements are allowed. Changing product behavior, or leaving instrumentation behind, is not.

## Entry points

This skill runs when the user invokes it, when `autonomous-development` hands over a decision that blocked implementation, or on a single `TODO.md ## Discovered` entry — a bare fact with no proposed solution, treated as a fresh idea.

On a handover, start from the question and evidence supplied; don't re-derive them.

A session opening up a whole project, or a whole phase, legitimately covers many outcomes at once. Queue entries are the opposite: one per discussion, never several at a time, worked earliest phase first when the user asks you to go through them.

## The process

Do the steps in order. Go back and clarify whenever an answer changes the picture.

This skill asks a question almost every turn, so almost every turn ends with the `AWAITING USER DECISION` line — see the global `CLAUDE.md` for the rule.

### 1. Read the context

Before any question, review the project state: files, documentation, plans, prior decisions. Identify what already exists and what is proposed. Note constraints that look implicit but unconfirmed. Do not design yet.

### 2. Ask what only I can answer

One question per message. Prefer multiple choice; use an open question only when necessary; split a deep topic into several questions.

Ask me only where I am the only possible source of the answer: what the thing should do, who it's for, what matters more than what, what's out of bounds, and anything expensive to undo later.

Decide the rest yourself and list it as an assumption instead of a question — naming, structure, algorithms, data shapes, error handling, test layout, library choice, and anything the code, the conventions, `docs/epics/` or a measurement already settle. A question about how something is built is not for me unless getting it wrong is costly to reverse.

For the non-functional areas — performance, scale, security and privacy, reliability, maintenance and ownership — propose defaults as assumptions. Ask only where a different answer would change what you build.

Aim for a handful of questions in a session, not a dozen. When unsure, assume, and mark it as an assumption.

### 3. Understanding Lock (hard gate)

Before proposing any design, give:

- **Understanding summary**, 5–7 bullets: what is being built, why it exists, who it is for, key constraints, success criteria, explicit non-goals.
- **Assumptions**, every one of them. This block is where I fix your defaults cheaply, in one pass.
- **Open questions**, if any.

Then ask: "Does this accurately reflect your intent? Please confirm or correct anything before we move to design." Do not proceed until I confirm explicitly.

### 4. Explore approaches

Propose 2–3 viable approaches, the recommended one first. Explain the trade-offs: complexity, extensibility, risk, maintenance. Prefer clarity over cleverness. YAGNI ruthlessly: no speculative features, no premature optimization. Then wait for my choice.

Where a choice is measurable, measure it and present the data alongside the options — then wait. The data produces the options; I make the decision. Never select an option yourself, however strong the evidence.

### 5. Present the design

Write the design itself to the epic file. Cover, as relevant: architecture, components, data flow, error handling, edge cases, testing strategy. In chat, give one plain-language summary: what it will do, what changes for the player, what it deliberately rules out, and anything I should look at. Confirm once.

Break it into checkpoints only when the design is genuinely large, and then two or three.

### 6. Persist

Keep a decision log throughout the discussion. For each decision: what was decided, the alternatives considered, why this option was chosen.

The epic file exists since step 5. Once I confirm the design, bring it in line with my corrections and write the rest:

- `docs/epics/decision-log.md` — append the understanding summary, assumptions and decision log. Mark superseded decisions as superseded, with a reason; never delete them.
- `docs/epics/<topic>.md` — the final design.
- `PLAN.md` — one or two concise lines, only when the result is a distinct roadmap outcome or changes architecture. A small fix doesn't earn an entry.
- `TODO.md ## Now` — actionable steps with acceptance criteria, specific enough for `/goal` to execute without further decisions. Carry the phase across from the `## Discovered` entry, so earliest-phase work stays first in line. Before writing it, search `TODO_DONE.md` for related past items — the same files, the same decision numbers — and keep the new item consistent with them.
- If this run started from a `## Discovered` entry, delete that entry last, after the writes above.

### 7. Stop

Exit only when all of these hold: I confirmed the Understanding Lock; I explicitly accepted an approach; the major assumptions are documented; the key risks are acknowledged; the decision log is complete; everything under step 6 is written; "Choosing project skills" is done where it applies. If one is unmet, continue refining.

Then state that the item is ready for `/goal`, and stop. Do not ask whether to set up implementation, do not create an implementation plan, do not isolate work, do not write code. Execution belongs to `autonomous-development`.

## Choosing project skills

Run this when the session opens a new project or a new phase, after its core design is written to `docs/epics/`. Skip it for a single `## Discovered` entry, and when I decline.

1. The skill library is `~/.claude/skills-archive/`, one folder per skill, which I change over time. Claude Code does not list it. Split the design into topics — language, engine, framework, domain, UI, kind of testing — and run the `find-skill` search for each topic. Never read the library or its list file yourself.
2. Leave out skills the project's `.claude/skills/` already has.
3. Propose a short list, about eight at most. Give each one a plain-language reason tied to the design. Each chosen skill adds a line to every session of the project. I choose; never pick for me.
4. Persist my choice:
   - the project's `docs/epics/decision-log.md` — the chosen skills and why, and the ones offered but not chosen;
   - a `TODO.md ## Now` item for `/goal`: copy each chosen folder whole from `~/.claude/skills-archive/<name>/` to the project's `.claude/skills/<name>/`. Done when a new session in the project lists them;
   - the project's `CLAUDE.md` — a line only for a skill whose trigger its own description does not state, e.g. "Run `godot-gdscript-patterns` before reviewing any `.gd` file." No line for a skill whose description already says when to use it.

## Design review

Never start a review yourself, however high-impact or high-risk the design. Run one only when I ask for it in this session, e.g. "review it", and only after the design is in its epic file.

1. Read `~/.claude/skills-archive/multi-agent-brainstorming/SKILL.md` for the roles. Do not run its Phase 1.
2. Start one read-only helper (`Plan` type) as the Skeptic. Its prompt holds the Skeptic role, the epic file's path and the constraints I confirmed. It reads only that file and returns objections. One helper call per request, no other helpers.
3. Play the Constraint Guardian and the User Advocate yourself. As Arbiter, propose a verdict for each objection — accept or reject, with a reason — and an overall APPROVED, REVISE or REJECT.
4. I decide. Then update the epic file and record the objections and their outcome in the decision log.
```

## Rule map

Every rule of the old file, and where it is in the new text. "Old" line numbers are
those of the file at commit `8707963`.

| Old rule | Old lines | New place |
|---|---|---|
| No implementing, coding or changing behavior while active | 21, 27–34 | intro |
| Facilitator and reviewer, not builder | 27 | intro |
| "No speculative features" | 30 | step 4 (YAGNI) |
| "No silent assumptions" | 31 | steps 2 and 3 |
| "No skipping ahead", "slow the process down" | 32–34 | "Do the steps in order"; hard gate in step 3 |
| Review the context before any question; do not design yet | 40–52 | step 1 |
| One question per message; multiple choice; split deep topics | 56–66 | step 2 |
| Focus list: purpose, users, constraints, success criteria, non-goals | 68–74 | step 2 "only possible source" list; step 3 summary bullets, which name success criteria since the review |
| Non-functional areas: must clarify each | 77–92 | step 2, in the form Project Integration gave it (old 255): defaults as assumptions, ask only where it changes the build |
| Understanding Lock: summary, assumptions, open questions, explicit confirmation | 94–117 | step 3 |
| 2–3 approaches, recommended first, trade-offs, YAGNI | 121–134 | step 4, with "Then wait for my choice", which the old exit criteria implied |
| Present in 200–300-word sections, ask after each | 138–146 | dropped: replaced by old 257–261, now step 5 |
| Design covers architecture … testing strategy | 148–155 | step 5 |
| Decision log: what, alternatives, why | 158–167 | step 6 |
| Write the design to a durable format, with summary, assumptions, log, design | 173–184 | step 6 bullets (old 273–281) |
| Ask "Ready to set up for implementation?", plan, isolate work | 188–197 | dropped: replaced by old 283–285, now step 7 |
| Exit criteria, five conditions | 201–213 | step 7 |
| Key principles list | 217–226 | each one is in steps 2–4 and "The process"; the list itself is dropped |
| High-impact design MUST go to `multi-agent-brainstorming` | 228 | dropped: replaced by old 303–310, now "Design review" |
| "When to Use" | 230–232 | dropped: says nothing |
| Entry points | 239–245 | "Entry points", word for word |
| What to ask, what to assume | 247–255 | step 2; old 249 and 251 word for word; the last sentence of old 253 moved to step 3 |
| Presenting the design | 257–261 | step 5; old 259 with the "Cover, as relevant" sentence inside it; old 261 without "not a section every 300 words", which pointed at the dropped rule |
| Measurement is not implementation | 263–267 | intro (first paragraph) and step 4 (second paragraph) |
| Waiting on the user | 269–271 | "The process", second paragraph |
| Persistence | 273–281 | step 6, bullets word for word; a new lead-in says the epic file exists since step 5 |
| Implementation handoff | 283–285 | step 7 |
| Choosing project skills | 287–297 | same heading, word for word |
| Additional exit criteria | 299–301 | step 7 ("everything under step 6 is written"; the entry deletion is the last bullet of step 6). Step 7 also names "Choosing project skills" |
| Design review | 303–310 | same heading, word for word, plus "however high-impact or high-risk the design" in place of the old line 228 |

## Cost

- Per session: 0 tokens of change. The `description:` line is the same.
- Per `/brainstorming` load: the file on disk is 8,146 bytes against 11,753 (both
  measured, 2026-10-03). That is 3,607 bytes less, about 900 tokens (estimate from
  bytes).

## Checks

No headless test runs. The checks are mechanical:

1. The file on disk equals the text above, byte for byte. A short script compares
   them; nobody compares by eye.
2. The `description:` line equals the one at commit `8707963`.
3. The words "replaces" and "overrides" do not appear in the file.
4. Every row of the rule map names a place that exists in the new text.
5. `TODO.md` no longer points at `skills/brainstorming/SKILL.md:277`; it points at the
   new line of "never delete them".
6. The owner's own lines survive unchanged. The script takes these lines of the old
   file (`git show 8707963:skills/brainstorming/SKILL.md`): 241, 243, 245, 249, 251,
   265, 277–281, 289, 291–297, 307–310. Each one must be a whole line of the new
   file, character for character.

The generic half has no such check. Its rows in the rule map are checked by eye; the
review found one lost rule there ("success criteria").

## Review, 2026-10-03

One Skeptic helper read this file and gave 8 objections. The owner accepted 6 and
rejected 2; the list and the outcomes are in the decision log, D27. The text, the rule
map and the checks above already hold the 6 fixes. The helper used 30,961 tokens
(measured).

## Ruled out

- Two rare sections in their own files (approach B): about 550 tokens less in a
  normal session, but an extra read that an agent can skip.
- Cutting only the dead text and keeping two halves (approach C): about 650 tokens
  less, and the split stays.
- New rules, or changed ones.
- Edits to older epics. They describe the file as it was on their date.

## Risks

- The checklist proves that no rule is lost. It does not prove that an agent behaves
  the same on the new wording. The first real `/brainstorming` sessions are the test.
- The steps are renumbered: 7 steps before, 7 now, with different content. Old epics
  and old log entries name the old steps and sections.
- Rules that sat in a list with "Mandatory" or "Non-Negotiable" in a heading now sit
  in running text. An agent may weigh them less.
