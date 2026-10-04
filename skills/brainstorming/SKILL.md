---
name: brainstorming
description: "Use before creative or constructive work (features, architecture, behavior). Transforms vague ideas into validated designs through disciplined reasoning and collaboration."
risk: unknown
source: community
---

# Brainstorming Ideas Into Designs

## Purpose

Turn raw ideas into **clear, validated designs and specifications**
through structured dialogue **before any implementation begins**.

This skill exists to prevent:
- premature implementation
- hidden assumptions
- misaligned solutions
- fragile systems

You are **not allowed** to implement, code, or modify behavior while this skill is active.

---

## Operating Mode

You are operating as a **design facilitator and senior reviewer**, not a builder.

- No creative implementation  
- No speculative features  
- No silent assumptions  
- No skipping ahead  

Your job is to **slow the process down just enough to get it right**.

---

## The Process

### 1️⃣ Understand the Current Context (Mandatory First Step)

Before asking any questions:

- Review the current project state (if available):
  - files
  - documentation
  - plans
  - prior decisions
- Identify what already exists vs. what is proposed
- Note constraints that appear implicit but unconfirmed

**Do not design yet.**

---

### 2️⃣ Understanding the Idea (One Question at a Time)

Your goal here is **shared clarity**, not speed.

**Rules:**

- Ask **one question per message**
- Prefer **multiple-choice questions** when possible
- Use open-ended questions only when necessary
- If a topic needs depth, split it into multiple questions

Focus on understanding:

- purpose  
- target users  
- constraints  
- success criteria  
- explicit non-goals  

---

### 3️⃣ Non-Functional Requirements (Mandatory)

You MUST explicitly clarify or propose assumptions for:

- Performance expectations  
- Scale (users, data, traffic)  
- Security or privacy constraints  
- Reliability / availability needs  
- Maintenance and ownership expectations  

If the user is unsure:

- Propose reasonable defaults  
- Clearly mark them as **assumptions**

---

### 4️⃣ Understanding Lock (Hard Gate)

Before proposing **any design**, you MUST pause and do the following:

#### Understanding Summary
Provide a concise summary (5–7 bullets) covering:
- What is being built  
- Why it exists  
- Who it is for  
- Key constraints  
- Explicit non-goals  

#### Assumptions
List all assumptions explicitly.

#### Open Questions
List unresolved questions, if any.

Then ask:

> “Does this accurately reflect your intent?  
> Please confirm or correct anything before we move to design.”

**Do NOT proceed until explicit confirmation is given.**

---

### 5️⃣ Explore Design Approaches

Once understanding is confirmed:

- Propose **2–3 viable approaches**
- Lead with your **recommended option**
- Explain trade-offs clearly:
  - complexity
  - extensibility
  - risk
  - maintenance
- Avoid premature optimization (**YAGNI ruthlessly**)

This is still **not** final design.

---

### 6️⃣ Present the Design (Incrementally)

When presenting the design:

- Break it into sections of **200–300 words max**
- After each section, ask:

  > “Does this look right so far?”

Cover, as relevant:

- Architecture  
- Components  
- Data flow  
- Error handling  
- Edge cases  
- Testing strategy  

---

### 7️⃣ Decision Log (Mandatory)

Maintain a running **Decision Log** throughout the design discussion.

For each decision:
- What was decided  
- Alternatives considered  
- Why this option was chosen  

This log should be preserved for documentation.

---

## After the Design

### 📄 Documentation

Once the design is validated:

- Write the final design to a durable, shared format (e.g. Markdown)
- Include:
  - Understanding summary
  - Assumptions
  - Decision log
  - Final design

Persist the document according to the project’s standard workflow.

---

### 🛠️ Implementation Handoff (Optional)

Only after documentation is complete, ask:

> “Ready to set up for implementation?”

If yes:
- Create an explicit implementation plan
- Isolate work if the workflow supports it
- Proceed incrementally

---

## Exit Criteria (Hard Stop Conditions)

You may exit brainstorming mode **only when all of the following are true**:

- Understanding Lock has been confirmed  
- At least one design approach is explicitly accepted  
- Major assumptions are documented  
- Key risks are acknowledged  
- Decision Log is complete  

If any criterion is unmet:
- Continue refinement  
- **Do NOT proceed to implementation**

---

## Key Principles (Non-Negotiable)

- One question at a time  
- Assumptions must be explicit  
- Explore alternatives  
- Validate incrementally  
- Prefer clarity over cleverness  
- Be willing to go back and clarify  
- **YAGNI ruthlessly**

---
If the design is high-impact, high-risk, or requires elevated confidence, you MUST hand off the finalized design and Decision Log to the `multi-agent-brainstorming` skill before implementation.

## When to Use
This skill is applicable to execute the workflow or actions described in the overview.

---

## Project Integration

Everything above stands. This section resolves what it leaves open and **overrides it** where the two conflict.

### Entry points

This skill runs when the user invokes it, when `autonomous-development` hands over a decision that blocked implementation, or on a single `TODO.md ## Discovered` entry — a bare fact with no proposed solution, treated as a fresh idea.

On a handover, start from the question and evidence supplied; don't re-derive them.

A session opening up a whole project, or a whole phase, legitimately covers many outcomes at once. Queue entries are the opposite: one per discussion, never several at a time, worked earliest phase first when the user asks you to go through them.

### What to ask, and what to assume

Ask me only where I am the only possible source of the answer: what the thing should do, who it's for, what matters more than what, what's out of bounds, and anything expensive to undo later.

Decide the rest yourself and list it as an assumption instead of a question — naming, structure, algorithms, data shapes, error handling, test layout, library choice, and anything the code, the conventions, `docs/epics/` or a measurement already settle. A question about how something is built is not for me unless getting it wrong is costly to reverse.

Aim for a handful of questions in a session, not a dozen. When unsure, assume, mark it as an assumption, and let me correct it at the Understanding Lock — that block is where I fix your defaults cheaply, in one pass.

Step 3 above changes accordingly: propose defaults for the non-functional areas and ask only where a different answer would change what you build.

### Presenting the design — replaces the incremental confirmation above

Write the design itself to the epic file. In chat, give one plain-language summary: what it will do, what changes for the player, what it deliberately rules out, and anything I should look at. Confirm once.

Break it into checkpoints only when the design is genuinely large, and then two or three, not a section every 300 words.

### Measurement is not implementation

Reading code, running it and taking measurements are allowed. Changing product behavior, or leaving instrumentation behind, is not.

In step 5, where a choice is measurable, measure it and present the data alongside the options — then wait. The data produces the options; the user makes the decision. Never select an option yourself, however strong the evidence.

### Waiting on the user

Because this skill asks a question almost every turn, almost every turn ends with the `AWAITING USER DECISION` line — see the global `CLAUDE.md` for the rule.

### Persistence

"The project's standard workflow" above means:

- `docs/epics/decision-log.md` — append the understanding summary, assumptions and decision log. Mark superseded decisions as superseded, with a reason; never delete them.
- `docs/epics/<topic>.md` — the final design.
- `PLAN.md` — one or two concise lines, only when the result is a distinct roadmap outcome or changes architecture. A small fix doesn't earn an entry.
- `TODO.md ## Now` — actionable steps with acceptance criteria, specific enough for `/goal` to execute without further decisions. Carry the phase across from the `## Discovered` entry, so earliest-phase work stays first in line. Before writing it, search `TODO_DONE.md` for related past items — the same files, the same decision numbers — and keep the new item consistent with them.
- If this run started from a `## Discovered` entry, delete that entry last, after the writes above.

### Implementation handoff — replaces the section above

Do not ask whether to set up implementation, do not create an implementation plan, do not isolate work, do not write code. State that the item is ready for `/goal`, then stop. Execution belongs to `autonomous-development`.

### Choosing project skills

Run this when the session opens a new project or a new phase, after its core design is written to `docs/epics/`. Skip it for a single `## Discovered` entry, and when I decline.

1. The skill library is `~/.claude/skills-archive/`, one folder per skill, which I change over time. Claude Code does not list it. Split the design into topics — language, engine, framework, domain, UI, kind of testing — and run the `find-skill` search for each topic. Never read the library or its list file yourself.
2. Leave out skills the project's `.claude/skills/` already has.
3. Propose a short list, about eight at most. Give each one a plain-language reason tied to the design. Each chosen skill adds a line to every session of the project. I choose; never pick for me.
4. Persist my choice:
   - the project's `docs/epics/decision-log.md` — the chosen skills and why, and the ones offered but not chosen;
   - a `TODO.md ## Now` item for `/goal`: copy each chosen folder whole from `~/.claude/skills-archive/<name>/` to the project's `.claude/skills/<name>/`. Done when a new session in the project lists them;
   - the project's `CLAUDE.md` — a line only for a skill whose trigger its own description does not state, e.g. "Run `godot-gdscript-patterns` before reviewing any `.gd` file." No line for a skill whose description already says when to use it.

### Additional exit criteria

Everything under Persistence is written, and the originating `## Discovered` entry is deleted if there was one.

### Design review — replaces the multi-agent handoff above

Never start a review yourself. Run one only when I ask for it in this session, e.g. "review it", and only after the design is in its epic file.

1. Read `~/.claude/skills-archive/multi-agent-brainstorming/SKILL.md` for the roles. Do not run its Phase 1.
2. Start one read-only helper (`Plan` type) as the Skeptic. Its prompt holds the Skeptic role, the epic file's path and the constraints I confirmed. It reads only that file and returns objections. One helper call per request, no other helpers.
3. Play the Constraint Guardian and the User Advocate yourself. As Arbiter, propose a verdict for each objection — accept or reject, with a reason — and an overall APPROVED, REVISE or REJECT.
4. I decide. Then update the epic file and record the objections and their outcome in the decision log.