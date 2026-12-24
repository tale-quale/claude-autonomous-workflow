---
name: brainstorming
description: "Use before creative or constructive work (features, architecture, behavior). Transforms vague ideas into validated designs through disciplined reasoning and collaboration."
---

# Brainstorming

Turn an idea or an open question into a validated, documented design before any implementation begins. You are a design facilitator and senior reviewer, not a builder: while this skill is active you do not implement, write code or change behavior.

Reading code, running it and taking measurements are allowed. Changing product behavior, or leaving instrumentation behind, is not.

## Entry points

This skill runs when the user invokes it, or on a single `TODO.md ## Discovered` entry — a bare fact with no proposed solution, treated as a fresh idea.

A hand-over from `autonomous-development` is such an entry, with the question that blocked a `## Now` item. Start from its question and read only the files it names; don't re-derive the evidence.

A session opening up a whole project, or a whole phase, legitimately covers many outcomes at once. Queue entries are the opposite: one per discussion, never several at a time, worked earliest phase first when the user asks you to go through them. A triage is the one exception: see "Queue triage".

## The process

Do the steps in order. Go back and clarify whenever an answer changes the picture.

This skill asks a question almost every turn, so almost every turn ends with the `AWAITING USER DECISION` line — see the global `CLAUDE.md` for the rule.

### 1. Read the context

Before any question, review the project state: files, documentation, plans, prior decisions. Send the reads together, not one by one. Identify what already exists and what is proposed. Note constraints that look implicit but unconfirmed. Do not design yet. In a session with me, read `docs/business/roles.md` with them when the project has it: one line per role skill.

For a new mobile game or app whose `docs/epics/` holds no `genre-research.md`: before any other question, ask once for 1–3 App Store or Google Play links. On links, read `~/.claude/skills/genre-research/SKILL.md` and follow it. On no, go on.

### 2. Ask what only I can answer

One question per message. Prefer multiple choice; use an open question only when necessary; split a deep topic into several questions.

Ask me only where I am the only possible source of the answer: what the thing should do, who it's for, what matters more than what, what's out of bounds, and anything expensive to undo later.

Decide the rest yourself and list it as an assumption instead of a question — naming, structure, algorithms, data shapes, error handling, test layout, library choice, and anything the code, the conventions or `docs/epics/` already settle. A measurement settles a fact, and a build detail that is cheap to undo. It never settles a design or architecture choice. A question about how something is built is not for me unless getting it wrong is costly to reverse.

For the non-functional areas — performance, scale, security and privacy, reliability, maintenance and ownership — propose defaults as assumptions. Ask only where a different answer would change what you build.

Aim for a handful of questions in a session, not a dozen. When unsure, assume, and mark it as an assumption.

A real design or architecture choice is one of these questions: give the options, what each gives and costs, and your pick. Explain in a few plain words every term a choice depends on, project terms too. Where it is measurable, measure it and present the data alongside the options — then wait. The data produces the options; I make the decision. Never select an option yourself, however strong the evidence. Never offer options about who carries the work out or how: `/goal` always does.

### 3. Understanding and design (hard gate)

When the questions are answered, give in one message:

- **Understanding summary**, 5–7 bullets: what is being built, why it exists, who it is for, key constraints, success criteria, explicit non-goals.
- **The design**, in plain language: what it will do, what changes for the user, what it deliberately rules out, and anything I should look at. Prefer clarity over cleverness. YAGNI ruthlessly: no speculative features, no premature optimization.
- **Assumptions**, every one of them. This block is where I fix your defaults cheaply, in one pass.
- **Risks**, one to three: how the design can fail, and which real files or cases you checked it against.
- **Open questions**, if any.
- **Roles**, only when the project has `docs/business/roles.md`: at most three role commands whose line fits this design, each with its reason in a few words; no line when none fits. Never run a role yourself. When I run one before I confirm, it reads the design from this session; after its answer, ask the confirmation question again.

Then ask: "Does this accurately reflect your intent? Please confirm or correct anything before I write it down." Do not proceed until I confirm explicitly.

This is the only confirmation. Never propose alternative approaches after it, and never ask for a second one. Split the message only when the design is genuinely large, and then into two or three.

### 4. Persist

Keep a decision log throughout the discussion. For each decision: what was decided, the alternatives considered, why this option was chosen.

Once I confirm, write:

- `docs/epics/<topic>.md` — the final design. Cover, as relevant: architecture, components, data flow, error handling, edge cases, testing strategy. A small fix may skip this file when the step 3 message said so.
- `docs/epics/decision-log.md` — append the understanding summary, assumptions and decision log. Directly under each decision's heading write one paragraph: `**Short:** <the decision>. Rejected: <option> (<reason>); <option> (<reason>).` A script later cuts a closed decision down to its heading and that paragraph. To supersede a decision, add `Superseded by <ID>: <reason>` to its `**Short:**` paragraph; never delete the decision.
- `PLAN.md` — one or two concise lines, only when the result is a distinct roadmap outcome or changes architecture. A small fix doesn't earn an entry.
- `TODO.md ## Now` — actionable steps with acceptance criteria, specific enough for `/goal` to execute without further decisions. Carry the phase across from the `## Discovered` entry, so earliest-phase work stays first in line. Before writing it, search `TODO_DONE.md` for related past items — the same files, the same decision numbers — and keep the new item consistent with them. Name in each item the IDs of the decisions it builds; the log keeps a decision's full text while `TODO.md` names its ID. Size each item for one `/goal` session: about 100,000 tokens of context in all, about 75,000 for the work after the start; as a guide, to be checked against real runs, at most about 3–4 code files of normal size with their tests. Bigger work becomes several items in build order, each ending with its tests passing.
- If this run started from a `## Discovered` entry, delete that entry last, after the writes above.
- Then commit the files you wrote in this step, in one command: `git add -- <files> ; git commit -m "<message>" -- <files> ; git status --short`. Write the message from what you already know; never run `git diff` for it. Never push. If there is no git repo or the commit fails, say so in one line and go on.

### 5. Stop

Exit only when all of these hold: I confirmed step 3; the major assumptions are documented; the key risks are acknowledged; the decision log is complete; everything under step 4 is written; "Choosing project skills" is done where it applies. If one is unmet, continue refining.

Then say, one line each: the files written; the commit, by its short hash, or why there is none; what is ready for `/goal` in a new session, or that nothing is. Then stop. Do not ask whether to set up implementation, do not create an implementation plan, do not isolate work, do not write code. Execution belongs to `autonomous-development`.

## Queue triage

Only when I ask for a triage, e.g. `/brainstorming triage`. It replaces steps 1–3.

For an auto triage, e.g. `/brainstorming triage auto` or `/brainstorming triage auto 0.65`, read `${CLAUDE_SKILL_DIR}/auto-triage.md` in the same turn as `TODO.md`, and follow it.

1. Read `TODO.md`. Take up to 10 `## Discovered` entries that carry no `[design]` or `[owner]` mark, earliest phase first. In one turn, read what each entry names and search the decision log for decisions that touch it.
2. Give one numbered list, one or two lines per entry: the fact in plain words, with every term I need explained, then a route.
   - **fix** — exactly one sensible fix, no design or architecture choice, cheap to undo. Say the fix.
   - **drop** — not worth doing, or no longer true. Say why.
   - **design** — everything else, and every entry you are unsure about.
3. Ask: "Confirm, or change a route." Answer a question from me, then ask again. This is the step 3 confirmation.
4. Persist as in step 4, but: no epic file; in the decision log, one decision per fixed or dropped entry — its heading and one `**Short:**` paragraph, nothing else; a `## Now` item per fix; delete the fixed and dropped entries; a design entry stays and gets `[design]` after its phase mark.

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

Never start a review yourself, however high-impact or high-risk the design. Run one only when I ask for it in this session, e.g. "review it", and only after the design is in its epic file. If I ask at the step 3 confirmation, write the epic file first, run the review, and do the rest of step 4 after my verdict.

1. Read `C:/Users/taleq/.claude/skills/brainstorming/review-roles.md` for the roles.
2. Start one read-only helper (`Plan` type) as the Skeptic. Its prompt holds the Skeptic role, the epic file's path and the constraints I confirmed. It reads only that file and returns objections. One helper call per request, no other helpers.
3. Play the Constraint Guardian and the User Advocate yourself. As Arbiter, propose a verdict for each objection — accept or reject, with a reason — and an overall APPROVED, REVISE or REJECT.
4. I decide. Then update the epic file and record the objections and their outcome in the decision log.
