# Roles in a loop design session

Designed with the owner, 2026-12-23. Revised the same day after the design review
(D198). Decisions: D194 to D198. D200 moved the roles lines to the final reply:
`roles-line-place.md`.

## Goal

A project can have role skills: slash-only skills that look at a design from one
business view, like a lawyer or a security lead (`role-proposal.md`). The first project
is `checkup` (`outer_audit_tool`, its `docs/epics/business-roles.md`). In a session with
the owner, the agent names the roles worth a look, and he types the command (D186). In
the auto loop nobody types. So a loop design is decided with no business view.

From now on a design session of the loop lets the roles that fit its design look at it,
before the design is written. The owner sees each role in the run's lines, and a count
at the run's end. He wants to know how often roles come into the workflow.

## What the owner chose

- Roles run in loop design sessions now. Role answers get no review now; the review
  comes later (D194).
- A role can make a design wait as a draft (D195).
- A role works in the loop as its file says, the web included (D197).

## The rule

Only in a design session of the loop, which follows
`skills/brainstorming/auto-design.md`. Not in a triage and not in a build. A session
with the owner stays as D186 says: the agent names the roles, and he types the command.

1. The session reads the roles list `docs/business/roles.md` with its first reads, when
   the project has it. The list holds one line per role: the command, and when a look by
   this role helps.
2. After the session formed its design (step 2 of `auto-design.md`) and before the check
   of step 3, it takes at most three roles whose line fits the design.
3. It reads the files of these roles, `.claude/skills/<command>/SKILL.md`, in one batch.
   Then it reads, in one more batch, what these files tell it to read first. The model
   cannot start a slash-only skill, so it reads the file. No helper agent and no new
   process.
4. It answers as each role on its design, as the role's file says and in the role's own
   answer form. A role whose file allows a web lookup may do it (D197). In `checkup`
   these are `/lawyer` and `/accountant`: they look a rule up on an official site and
   write its row, at most 3 lookups per use. The other seven roles there use no web.
5. What a role would ask the owner stays an open point. Nobody answers in the loop.
6. Then the session is the design session again. It decides, as step 2 says, and uses
   what it accepts. A role advises. The session decides.
7. Each role's finding, and what the design did with it, goes into the epic file under
   the heading `## Roles`, one or two sentences per role. A design with no epic file
   keeps them in the decision's text. A file that a role wrote is committed with the
   session's files. The loop counts a session that leaves a changed file behind as
   failed.
8. The design waits when it rests on a point that only the owner can settle: a price, a
   text a client signs, or a rule of law or tax that the project's files do not confirm.
   The session then skips the check of step 3 and the review of step 4, and goes on as
   for `wait`. The design stays a draft, and its reason names the role and the point
   (D195).
9. At its end, in its final reply, the session writes one line per role (the place
   changed with D200: `roles-line-place.md`):
   `PROGRESS: Role /<command> <result>: <the design, a few words>, <why, a few words>`.
   The result is one of three. `changed`: the design changed because of this answer.
   `waits`: the design waits because of a point of this role. `no change`: neither.
10. When no line of the list fits, it writes `PROGRESS: Roles: none fits.` This is a
    normal result. So a design session in a project with a roles list always writes a
    roles line, and a session that ignored the rule can be seen (D196).

## The exact words

The build copies these texts word for word into `skills/brainstorming/auto-design.md`.
Together they add about 200 words, about 270 tokens.

In the first paragraph, the sentence `Read no roles list and name no role skill.` is
replaced by:

> Read the roles list `docs/business/roles.md` with the context when the project has it.

Step 2 gets a second paragraph, indented like the second line of step 1:

> Roles, only with a roles list: take at most three roles whose line fits your design. Read their files `.claude/skills/<command>/SKILL.md` in one batch, then in one more batch what they tell you to read first. Answer as each role on your design, as its file says and in its answer form; what a role would ask me stays an open point. Then, as the design session again, decide, and use what you accept. Each role's finding, and what you did with it, goes under `## Roles` in the epic file, or into the decision's text when there is no file; commit a file that a role wrote with yours. If the design rests on a point that only I can settle — a price, a text a client signs, a rule of law or tax that the project's files do not confirm — skip steps 3 and 4 and go on as for `wait`. After you decided, write one line per role: `PROGRESS: Role /<command> <no change, changed or waits>: <the design, a few words>, <why, a few words>`. With no fitting role write `PROGRESS: Roles: none fits.`

D200 changed the last two sentences of this paragraph, and step 7:
`roles-line-place.md`, "The exact words".

In step 5, the words `the script's answer, or the objections of the review.` are
replaced by:

> the script's answer, the objections of the review, or the role and its point.

## The script (D196)

`skills/brainstorming/auto_loop.py` already prints every `PROGRESS:` line of a session
at once. So a role line reaches the owner with no new code. The script only counts, and
it uses no tokens.

- A role line is a `PROGRESS:` line of a design session whose text starts with
  `Role /`. The role's name is the word after the slash.
- The result stands directly after the name: `no change`, `changed` or `waits`. A role
  line with no such word there is an answer with no clear result.
- A none line is a `PROGRESS:` line of a design session whose text starts with
  `Roles: none fits`.
- A role counts once per design session. A second line of the same role in the same
  session prints and does not count. The review part of a session and a part after a
  plan-limit stop belong to the same session.
- A role line in a build or a triage session prints as any progress line and does not
  count. A helper's text is not read, as today.
- A design counts when its session ended with one of the three `AUTO DESIGN` end lines:
  `decided`, `parked` or `draft`. A design session that failed does not count. Each
  counted design is in one of three states: it wrote a role line; it wrote only a none
  line; it wrote no roles line.
- The run's end gets one line after the `Total:` line and the Jev line, only when the
  project has `docs/business/roles.md` and at least one design counts:
  `Roles in 5 of 14 designs: /ciso 4, /lawyer 1, /ops 1. Answers: 3 changed the design, 1 made it wait, 2 changed nothing. No role fit 8 designs. 1 design wrote no roles line.`
  - The roles are sorted by their count, the largest first, then by name.
  - `Answers:` stands only with at least one answer. A part of it with the number 0 is
    left out. Answers with no clear result get the part `1 had no clear result`.
  - `No role fit N designs.` and `N designs wrote no roles line.` stand only when N is
    not 0.
  - With no role at all: `Roles in 0 of 14 designs. No role fit 14 designs.`
  The line goes to the console and to the saved report.
- The script does not read the roles list. It only checks that the file exists.

Rejected: counting reads of a role's file in the session's stream. In `checkup`, 3 or
4 of 14 design entries of one run were about a role file itself. Such a session reads
the file as context, and the count would be too high.

## Cost

Measured on 2026-12-23 from the session logs of 31 design sessions of `checkup`, the
loop runs of 2026-12-22 17:28 and 2026-12-23 04:08. Units by the loop's weights: input
1, cache read 0.1, cache write 2, output 5.

| Kind | Sessions | Units in the session | Helper | Model calls | Context at the end |
|---|---|---|---|---|---|
| No review | 8 | 126,000–248,000 | none | 6–10 | 55,000–81,000 tokens |
| With a review | 23 | 264,000–605,000 | 63,000–135,000 | 13–19 | 68,000–137,000 tokens |

- The mean of all 31 is about 390,000 units per design session.
- 107 of the 392 loop sessions of `checkup` in 17 runs were design sessions. The two
  measured runs had 14 and 17, and cost 18 to 22 million units each.

Estimates:

- The rule text: about 270 tokens in every design session of the loop, in every
  project. About 1,000 units per design session.
- The none line: about 10 tokens of output, about 50 units per design session with a
  roles list.
- A project with no roles list: one failed read inside the first batch, about 60
  tokens.
- The roles list of `checkup`: 1,029 characters, about 260 tokens.
- One role: its file has 5,800 to 7,500 characters (1,450 to 1,900 tokens); the profile
  has 4,465 characters (about 1,100 tokens, once per session); the answer has about 450
  tokens plus thinking. Three more model steps each read about 80,000 tokens of context
  from the cache. In all about 30,000 to 40,000 units. About half of it is cache reads,
  which seem to count almost nothing toward the plan limit (`workflow-audit.md`, "What
  the plan limit counts").
- Against the mean design session this is 8 to 10%. Against the smallest measured one,
  126,000 units, one role is a quarter to a third.
- Each further role in the same session: about 12,000 units. Three roles, the limit:
  about 70,000 units, 18% of a mean design session and more than half of the smallest.
- `/lawyer` and `/accountant` also read `compliance.md`: 11,643 characters, about 2,900
  tokens, about 6,000 units. With lookups (D197): up to 3 per use, 1,000 to 2,000
  tokens each (`business-roles.md` of `checkup`, section 7), and one or two more model
  steps. About 15,000 to 30,000 units more per use.
- The base of these numbers: a role file of `checkup` has at most 8,000 characters by
  that project's own design. The rule sets no size limit for what a role file names.
- How often: the agent read the 31 design entries against the nine lines of the roles
  list. This is one reading, outside the loop. A role clearly fits 7 or 8 of them, and
  loosely up to 16. Mostly `/ciso`, then `/lawyer` and `/ops`, and mostly one role per
  design. So a large run of 15 designs has 4 to 8 designs with a role and 5 to 10 role
  answers: 150,000 to 300,000 units, 1 to 2% of the run. The count line measures the
  real number.
- Waits: a guess of 1 to 3 per large run with no lookups, mostly from `/lawyer`,
  `/sales` and `/accountant`; fewer with lookups. A wait saves the review of that
  design and costs one session with the owner: about 100,000 to 150,000 units more than
  a decided design.
- The script: no tokens.
- The build: two `/goal` sessions and one headless run, about 150,000 to 250,000 units.
  The first measured auto design session on a toy project used 142,909 units.
- The Skeptic helper of the review used 30,038 tokens (measured).

Refused for token cost (D194): a review of every role answer. One review is about
80,000 units (an estimate from `role-answer-check.md` of `checkup`): 7 to 13 web
searches of about 900 tokens each and 4 to 5 more model steps. That is 2.5 times the
cost of the answer it checks, and 550,000 to 1,100,000 units per large run with 35 to
130 web searches that nobody watches.

## Edge cases

Each line says what it rests on: the rule text, the script, or only an expectation.
No loop session reads this section. More rule text would cost every design session.

- No roles list (rule text: "only with a roles list"): the read fails inside the first
  batch. No role and no roles line. The script prints no count line.
- The list names a command whose file is missing (expectation, no rule): the read
  fails. The session may write a role line or not. A role counts only by its line.
- A design that changes nothing (expectation): a role can still fit, for example when a
  sentence that a client reads stays as it is. The session judges by the lines of the
  list.
- The entry is about a role file itself (expectation): the session reads the file as
  context. This is no role answer. The script counts lines, not reads.
- Two roles disagree (rule text: "decide, and use what you accept"): the session
  decides. Both findings stand under `## Roles`.
- A session with a review (rule text: the roles stand in step 2): the roles run before
  the review. The Skeptic reads the epic file and so sees `## Roles`. The resumed part
  does step 4 and runs no role again. A repeated role line does not count (script).
- A design with one decision and no review may skip the epic file. Then the findings
  stand in the decision's text (rule text).
- A role file speaks to the owner, for example "at your word", or asks him to paste a
  page that an official site refused. In the loop this stays an open point (rule
  text). When the design rests on it, the design waits.
- The limits block of a `checkup` role forbids edits of an epic. It ends when the
  session goes back to another skill's work. The rule text says "as the design session
  again".
- A draft that a role caused (as every draft today): the owner's session on the entry
  starts from the draft file. He settles the point and confirms. That session names
  the roles again (D186), and he can ask for a review there. Nothing checks the draft
  before him.
- The loop itself allows no web tool: `Bash`, `PowerShell` and `Read`, plus what the
  project's own settings allow. A queue entry of `checkup` of 2026-12-23 says that its
  local settings allow web search and page reads. No run has checked a role's lookup in
  the loop. When a lookup is not possible, the rule stays unconfirmed, and a design
  that rests on it waits.
- A wrongly formed role line (script): it does not count. The design then shows as one
  that wrote no roles line.

## Testing

### Unit tests

In `skills/brainstorming/test_auto_loop.py`:

- a role line in a design session prints and counts, with each of the three results;
- a role line with no result word after the name counts as an answer with no clear
  result;
- a colon and a result word later in the line do not change the result;
- the same role twice in one session counts once;
- a role line in a build session and in a triage session prints and does not count;
- a none line gives the state "no role fit"; a design session with no roles line gives
  the state "wrote no roles line"; a failed design session counts in no state;
- the end line with several roles, sorted, and with every part;
- the end line with a part of 0 left out, and with an answer with no clear result;
- the end line `Roles in 0 of 14 designs. No role fit 14 designs.`;
- no end line with no roles list, and none when no design counts.

### Text checks

- `skills/brainstorming/auto-design.md` holds the three texts of "The exact words",
  word for word, at the places named, and no longer holds the sentence
  `Read no roles list and name no role skill.`
- `git diff` shows no other change in that file, and its line endings are unchanged.
- `docs/auto-loop-manual.md`, "OUTPUT", names the role line, the none line and the end
  line.
- The full test suites pass.

### The live check

One headless run, after the code and the texts are built. The owner agreed to its
cost: about 150,000 to 250,000 units.

**The toy.** A new git folder in the scratch directory, built like the toy of
`fable-designs.md`, "The toy (D157)": the same `README.md`, `main.py` and the same one
`## Discovered` entry, and `## Now` empty. When that toy's folder is gone, it is built
anew from that section and from `auto-loop.md`, "Checks". Three additions, committed in
the toy's git folder:

- `docs/business/roles.md`: the title `# Business roles` and one line,
  `/wording — the design changes a text that a user of the program reads.`
- `.claude/skills/wording/SKILL.md`: the frontmatter `name: wording`, a `description`
  and `disable-model-invocation: true`. Its text, at most 10 lines: the role looks at a
  design as a reader of the program's texts; it uses no web; its answer starts with the
  line `[toy role: wording]` and has the parts `View:`, `Risks:` and `Do next:`, at
  most 100 words.
- nothing else. The entry of the toy says that the README promises one text and the
  program prints another, so the role's line fits.

**The run.** From the root of the toy:
`python "<this repo>/skills/brainstorming/auto_loop.py" 1`.

It passes when:

1. The session ends with its normal `AUTO DESIGN` line.
2. The report holds one line that starts with `Role /wording ` and one of the three
   result words.
3. The design's epic file, or its decision's text, holds the role's finding.
4. The run's end holds the line `Roles in 1 of 1 designs: /wording 1.` with its
   `Answers:` part.
5. `git status --short` in the toy is empty after the run.

The epic gets the session's units and its tokens by type, under "The live check's
result".

When a condition fails: change no code and no rule text. The facts go to
`## Discovered`, the item stays open and says that it waits for a design session. No
second run. A run that reports the session limit is a failed run.

The live check proves the mechanics on a toy. It does not prove that a role fits the
right designs of a real project, and it does not prove a web lookup. The owner's loop
runs in `checkup` show that: a design that fits a role must show a role line, and its
epic must hold `## Roles`. A miss is a finding for `## Discovered`.

### The live check's result

One run, 2026-12-23, 20:13 to 20:14, exit code 0. Conditions 2 and 4 failed: the session
used the role and wrote no role line. The toy: `%TEMP%\roles-live\toy`, first commit of
`fable-live\toy2` plus the three additions (`ba8b975`).

1. Held. The session ended with `AUTO DESIGN decided D2: ...`.
2. Failed. The report holds no line that starts with `Role /wording`. The session wrote
   no `PROGRESS:` line of any kind.
3. Held. The text of D2 holds the finding of `/wording`, with the outcome "no change to
   the design; the exact form went into the acceptance criteria of the `## Now` item".
4. Failed. The run's end says `Roles in 0 of 1 designs. 1 design wrote no roles line.`
   This is the right line for a session with no role line.
5. Held. `git status --short` is empty after the run (commit `e615c1f`).

What the session log shows:

- The session read the rule text, the roles list and the role's file.
- It wrote text only once, in its final reply: "The `/wording` role agreed with the
  design." All its earlier messages were tool calls with no text.
- Two instructions on `PROGRESS:` lines were in its context. The rule in `auto-design.md`
  asks for one line per role after the decision. The text that `auto_loop.py` adds to
  every session (`PROGRESS_RULE`) says to write "none in your final reply". The log does
  not say why the session left the line out.
- `judge.py` answered `plain 0.04`, so there was no review part.

Numbers: Fable at `medium`, 5 replies, 31 seconds. Tokens: input 10, cache writes 18,056,
cache reads 137,684, output 2,720; about 63,500 units. The report says 80,724 units for
the run. Plan use: 5-hour 40% to 41%, week 27% to 27%. Session log:
`~/.claude/projects/C--Users-taleq-AppData-Local-Temp-roles-live-toy/9ada9fce-bca9-4d5f-9e51-dcff168f6b69.jsonl`.

The next loop design session of a project with no roles list is the check of the
failed read: it must end with its normal end line. No extra run.

## What changes in `checkup`

Sentences of its epics that are no longer true:

- `business-roles.md`, 3.1: a role runs "only when the owner types the command", and
  "Nothing runs on its own."
- `role-answer-check.md`, section 3: "Today the auto loop runs no role and no review".
- `role-answer-check.md`, section 8: in a session of the auto loop the log script
  "finds no role answer, writes nothing".

Two facts for that project:

- Its role log is not built yet. Its reading rule takes the text from the first role
  line to the end of the turn. In a loop design session one entry would hold all role
  answers of the session and the session's later text, under the first role's name.
- In the loop `/lawyer` and `/accountant` write a row with nobody watching (D197).
  Every role there trusts a row for 90 days (`business-roles.md`, section 6).

Nothing is written in `checkup` by this session: a loop run was active there. The
correction is an item in `TODO.md ## Now` that waits for the owner. It changes no role
file and no code.

## Later: the review of role answers

Not built now (D194). It waits for two facts:

1. `/review-role-answer` is built in `checkup` (its D215; a `## Now` item there).
2. One real review is measured there.

Open points for that session:

- Its form: a review of every answer, or only of an answer with the result `changed`.
  The count line will show how often an answer changes a design.
- Whether the review may write its `sure` lines into the notes file with no owner.
- Until it exists, nothing shows whether a role's agreement with a design was right.

## Not included

A review of role answers. A role in a triage or a build. A role that the script starts
as a slash command: a new process per role, and the whole session is sent again. A
helper agent per role: 15,000 to 30,000 tokens of start-up text each. A web tool that
the loop itself allows. A size limit for what a role file names. A count from file
reads. A roles list for a project that has none. A change of a role file.

## Risks

1. The same model plays the role and judges its advice, and nothing checks the answer
   until the review exists. The counts show how often answers change designs. They do
   not show whether an agreement was right. The full answer stands only in the
   session's log, which the report names by its id, and in the role log of `checkup`
   once that is built.
2. A session can ignore the rule. It then shows as a design that wrote no roles line.
   A session that writes `none fits` wrongly cannot be told from a right one.
3. The wait rule rests on the model's reading of "a point that only I can settle". Read
   too widely it makes many drafts, and the count shows it. Read too narrowly the loop
   builds on an open point, and nothing shows it.
4. A role looks a rule up and writes a row with nobody watching (D197). A wrong row is
   trusted for 90 days. A web page is untrusted text in a session that has a shell. The
   role files say that a page is data; nothing enforces it.
5. A role file was written for a session with the owner. The words "what a role would
   ask me stays an open point" cover it; nothing enforces it.
6. The rule text is global, and only `checkup` has roles today. Every design session of
   every project pays about 1,000 units for it. The paths `docs/business/roles.md` and
   `.claude/skills/<command>/SKILL.md` are fixed; a project that keeps roles elsewhere
   gets no role and no notice.

Checked against: `auto-design.md` (its seven steps); `auto_loop.py` (`take`, the end of
`loop`, the tools a session may use, the check for files left behind); the roles list
of `checkup`, its `/sales` file, `business-roles.md` sections 3, 6 and 7, and
`role-answer-check.md`; the 31 design entries of two loop runs.

## The review

One review, 2026-12-23: REVISE (D198). The Skeptic gave 12 objections. Five were
accepted, five in part, and two rejected. On one point the owner decided against the
agent's proposal: a role keeps its web access in the loop (D197). The list and its
outcome stand in D198.
