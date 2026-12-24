# Role learning

Discussed with the owner, 2026-12-23. Revised the same day after the design review
(D191). A direction, not a build: nothing here is built until the owner starts the
design session (section 6). Decisions: D187 to D191.

## 1. Goal

A role skill is a slash-only skill that looks at a question from one business view,
like a lawyer or a marketer. The first project with roles is `checkup`
(`outer_audit_tool`, its `docs/epics/business-roles.md`). The roles are being built
there (2026-12-23).

The owner wants roles that learn: they gain knowledge the model lacks, keep it per
project, and answer better over time. He asked whether the paper of section 2 can
train them, or a learner that reads books, web articles and transcripts of
specialists. This file records what was refused, which direction stands, and what the
later design must still decide.

The first rule of this repo holds here too: the lowest token cost that keeps the
workflow reliable.

## 2. The paper

"EvoSkill v2: Fully Agentic Skill Evolution from Benchmark Adaptation to a Stateful
Evolver", Huang, Nama, Alzubi, arxiv.org/abs/2610.25931, read on 2026-12-23.

- It learns from practice, not from reading. A solver runs a fixed task list, three
  tries per task. A grader, a program that checks the result, scores every try. A
  second agent reads the tries and rewrites the skill folder. The model stays as it is.
- Result on spreadsheet tasks: 81 passed tries of 312 with no skill, 126 with the
  evolved skill. When the grader says only pass or fail: 105.
- Cost of the rewriting agent alone: $0.53 to $12.84 per run. The solver's tries are
  not in that number.
- The authors' own warnings: a higher score does not prove a better skill; an earlier
  version wrote a skill that used a defect of the grader; training scores rose far
  more than the scores on unseen tasks.

## 3. The paper's loop is not used for roles (D187)

- No grader exists for "good legal advice" or "a good marketing plan".
- A model as the judge teaches the role to please the judge.
- Cost, an estimate: 30 questions, 3 tries, 3 rounds are 270 runs per role. One
  headless role run is 30,000 to 50,000 tokens (`business-roles.md`, section 7). So 8
  to 13 million tokens per role.

The loop fits a skill with a result a program can check. That is a separate topic and
not part of this file.

One lesson is kept: a change counts as learning only when a test shows better answers.

## 4. The full form is refused for token cost (D188)

The owner's first form: a training session reads the best books and articles, fills
the role's instructions and a knowledge store, and the role later searches the web on
its own. Refused:

- The model already knows the well-known books. Anthropic's guide for skill authors
  says: write only what the model does not know (`growth-role.md` in `checkup`,
  section 10).
- One book is about 110,000 to 160,000 tokens. Five books for each of nine roles are 5
  to 7 million tokens (estimates).
- A skill that searches on its own is costly work that nobody asked for.
- Web text that becomes instruction text can carry hidden commands.
- Without a test, "trained" only means "longer".

## 5. The direction (D188, D189)

What the model lacks, and what is worth storing: fresh facts, local facts, facts of
the niche, transcripts of working specialists, and the business's own results.

### 5.1 Fixed by the owner

1. **Only at his word.** A learning run starts only when the owner asks for it.
2. **A lookup, never a whole read.** One script takes a question and returns the few
   pieces that fit, under a fixed limit of text, at most once per answer. So the cost
   of one use stays flat, however large the store grows.
3. **Hybrid search.** Word search and meaning search together, with a local model for
   the meaning part. The owner accepts the local setup work.
4. **The files are the truth.** The store may hold many whole documents. It is plain
   files in the project that owns the role. Every index is built from the files and
   can be built again. No database server, no MCP server, no helper agent.
5. **Stored text is data.** A learning run never changes a role's instruction file.
   A role follows no instruction that stands in a stored text.
6. **Heavy reading is not Claude's.** Local or low-cost models read the sources.
   Claude reads a short list only.
7. **No client detail in the store.** Only local models read the business's own
   results.
8. **A test.** A learning run counts only when answers to real questions get better.

### 5.2 Starting ideas, not fixed

The later design may change each of these.

- A short note per fact, made from a document: the fact, its document, the date, and a
  "use when" line.
- A learn command: the owner names a topic or sources, and a script fetches and scans
  them.
- A cleaning command, at the owner's word.
- The engine as a slash-only skill with scripts in this repo, like `genre-research`.
  The store stays in each project.

## 6. Timing (D190)

The design waits for the owner's word. Until the roles are used, nobody knows where a
role answers badly. No learning happens before that.

- Weak answers are collected in `checkup`, in `docs/business/role-notes.md`: the date,
  the role, the matter, what was weak or missing, who found it, and a link. No client
  detail.
- Three helpers fill the file (D192; that project's `role-answer-check.md`, its D214 to
  D217): a script logs every role answer, `/review-role-answer` checks one answer on
  the web, and `/role-note` records a later finding. The owner may still write a line
  by hand.
- A good moment to start the design: about 10 lines for one role. The engine is first
  built for that one role.
- The design session first sorts the lines by cause: a missing fact, a weak method in
  the role file, a missing fact of the profile, an unclear question. Only a missing
  fact speaks for the engine. When few lines have that cause, the engine is not built.

A limit that stays in part: the owner is not a lawyer or a marketer, and he cannot
notice an answer that is sure but wrong. The web review catches such an answer only
when a source speaks against one of its claims.

## 7. Open points for the later design

1. The test: who judges, how many runs per question, and what happens when the result
   is not better. Ten questions cannot show a small gain.
2. Questions kept apart: a learning run that aims at the test's own questions proves
   nothing about new ones (the paper's warning, section 2).
3. Whether a note is true. A weaker model writes it. The scan looks only for signs of
   hidden instructions, as in `business-roles.md` of `checkup`, section 8. It does not
   check a fact.
4. What the owner approves: every note, or only the sources of a learning run. Every
   note means much English reading for him.
5. Other sessions in the project can find the store by a plain search. That breaks the
   flat cost and point 5 of section 5.1.
6. When a role calls the lookup: at every use, or by its own choice.
7. The lookup needs one command line in a role file. A role file in `checkup` holds no
   command today, and seven of its nine roles do not use the web (that project's D188).
8. Nothing fits the question, or the script or the local model does not run. The
   lookup needs the local model at every use, not only at learning time. A role must
   say so and never fall back in silence.
9. Facts the model already knows. They take the few places under the limit.
10. Notes that disagree, and notes that are out of date. An old note is not a false
    note, and a merge by a model can join two facts into a false one.
11. A knowledge graph as one more index, or not. A graph helps with questions that link
    facts across many documents. It does not help to find one fitting fact, and a small
    local model builds a graph with wrong and missing links. Local models make the
    build free of Claude tokens, but a graph answer brings several thousand tokens per
    use. The test questions decide.
12. Which local models and which index tools, for the languages of the sources.

## 8. Cost

Estimates.

- Now: nothing is built. No session loads anything new.
- One lookup: about 500 to 1,000 tokens, and one more model step in the role's answer.
  At most one lookup per answer.
- One learning run: 20,000 to 40,000 Claude tokens. The heavy reading costs no Claude
  tokens with a local model, and under one dollar with a low-cost model.
- One compare of the test, for one role: at least 10 role runs of 30,000 to 50,000
  tokens each when they are headless, so 300,000 to 500,000 tokens. This is the
  largest cost, about ten times a learning run. The later design must make it smaller
  or accept it. The owner hears the number of runs and the cost before each batch.
- Session start: no change. The skill is slash-only.

## 9. Risks

1. Nobody collects weak answers. Then the later design starts from guesses. Guards:
   the waiting entry in `TODO.md` and the notes file.
2. A stored web text reaches the role at every use, and the owner cannot read every
   document of a large store. Guards: the scan at entry, and point 5 of section 5.1.
   Open points 3 and 5 must be settled first.
3. A large store with weak notes gives worse answers than a small clean one. The test
   is the guard, and it is not designed yet (open points 1 and 2).
4. The weak answers come from the role's method and not from missing facts. Then the
   engine solves the wrong problem. Guard: the sort by cause in section 6.

## 10. Not included

The paper's loop for roles. Reading whole books. A search that a skill starts on its
own. A learning run that edits a role's instructions. Training of model weights. Any
build before the design session. Any change to the roles design of `checkup` now.

## 11. The review

One review, 2026-12-23: REVISE (D191). The Skeptic gave 12 objections. The owner
accepted all of them, and none was rejected. Six changed what this file fixes:
sections 5.1, 5.2, 6, 8 and 10. The others became open points of section 7. The list
and its outcome stand in D191.

Measured: the Skeptic helper used 30,568 tokens, and the helper that read the paper
29,936.
