# The roles lines stand in the final reply

Status: decided by the model, 2026-12-23.

This file changes one point of `docs/epics/roles-in-loop.md`: where a loop design
session writes its roles lines. It changes D196 in that point only.

## The problem

A loop design session writes one line per role, or a none line (D196). The script
`skills/brainstorming/auto_loop.py` counts these lines for the run's end.

The live check of 2026-12-23 failed in conditions 2 and 4
(`roles-in-loop.md`, "The live check's result"):

- The session used the role `/wording`. Its finding stands in the toy's D2.
- The session wrote no `PROGRESS:` line of any kind. The run counted
  `Roles in 0 of 1 designs. 1 design wrote no roles line.`
- The session wrote text only once: in its final reply. All earlier messages were tool
  calls with no text.
- Two rules met. `auto-design.md`, step 2, asks for the line "after you decided". The
  text that the script adds to every session (`PROGRESS_RULE`) says: write "none in
  your final reply". So the only text of the session was the one place where the line
  was not allowed.

The log does not say why the session left the line out. This is one run. The owner
chose no second run of the live check.

## The design

The roles lines move to the final reply, directly before the `AUTO DESIGN` end line.

- The final reply is the one text that every design session writes. The script needs
  its end line, so a session cannot skip it.
- The rule text says in plain words that the general rule against `PROGRESS:` lines in
  a final reply does not hold for the roles lines.
- The format of the lines does not change. The count line at the run's end does not
  change.
- The owner sees a roles line at the end of the design session, not in its middle. The
  end line follows at once, so he loses nothing.

### The exact words

The build copies these texts word for word into `skills/brainstorming/auto-design.md`.

In step 2, the last two sentences of the roles paragraph,

> After you decided, write one line per role: `PROGRESS: Role /<command> <no change, changed or waits>: <the design, a few words>, <why, a few words>`. With no fitting role write `PROGRESS: Roles: none fits.`

are replaced by:

> Step 7 writes one line per role: `PROGRESS: Role /<command> <no change, changed or waits>: <the design, a few words>, <why, a few words>`. With no fitting role the line is `PROGRESS: Roles: none fits.`

In step 7, the words `End with one line, and nothing after it:` are replaced by:

> With a roles list, first write the roles lines of step 2; the rule against `PROGRESS:` lines in a final reply does not hold for them. Then end with one line, and nothing after it:

Nothing else in the file changes.

Why these words (the review, D200):

- The session composes the lines at the end, from the design as it then stands. So a
  review that turns a role's finding around gives the right result word. The findings
  stand under `## Roles` or in the decision's text, so the session needs no memory of
  step 2.
- "With a roles list" stands in step 7 too. A project with no roles list gets no roles
  line, as today.
- The exception names the rule that it breaks, and it holds for the roles lines only.

### The script

No code changes. The script already does what the design needs:

- `take` reads every text block of the session's own messages, the final reply
  included. It prints each `PROGRESS:` line and gives it to the role count.
- `reply_lines` drops `PROGRESS:` lines before the script looks for the `AUTO DESIGN`
  end line. So a roles line before the end line does not hide it.

One unit test is added in `skills/brainstorming/test_auto_loop.py`. One text block
holds a role line and, after it, the `AUTO DESIGN decided` line. The test proves: the
role line prints, the role counts, and the design counts as decided.

### Other texts

- `docs/auto-loop-manual.md`, "OUTPUT", "Roles": one sentence says that these lines
  come at the end of the design session, directly before its outcome.
- `docs/epics/roles-in-loop.md`: step 9 and "The exact words" name the new place and
  point to this file. The design session wrote this; the build does not.

## Cost

- The rule text grows by about 30 words, about 40 tokens, in every design session of
  the loop. This is an estimate. A design session reads the file once and then from the
  cache: about 100 to 150 units per session, against a mean of 390,000.
- The roles lines cost the same output tokens as before.
- The script and the test use no tokens.
- The build: one `/goal` session, with two short text edits and one test. No headless
  run.

## The paths of a session

- Decided, parked or draft: the session ends with step 7. The roles lines stand before
  the end line.
- A design with a review: the first part ends with `AUTO DESIGN review <file>` alone.
  That is step 4, not step 7, so it holds no roles line. The resumed part ends with
  step 7 and writes the lines. A role counts once per session in any case.
- A draft that a role caused: steps 3 and 4 are skipped. Step 7 still ends the session,
  with a `waits` line.
- A session cut by the plan limit and resumed: it ends with step 7 as any other.
- A failed session: its design does not count, as today.
- A project with no roles list: no roles line, as today. Step 2 says "only with a roles
  list".
- A session that still writes a roles line in its middle: the line prints and counts.
  The same role again in the final reply prints and does not count twice.

## Proof

- The unit test proves the script's part.
- A text check proves the two changed places in `auto-design.md`, word for word, with
  no other change and the same line endings.
- No second live run: the owner chose this. The model's part stays unproven until a
  real run.
- The proof comes from the owner's next loop run in a project with a roles list. The
  run's end line shows it at no cost: a design with the part
  `wrote no roles line` is a miss.
- The open `## Now` item "The live check of the roles rule" changes: it waits for that
  run. It closes, and phase 12 is marked done, when the owner reports a run whose end
  line counts at least one design with a role (`Roles in N of M designs`, N at least 1)
  and has no part `wrote no roles line`. A run with only none lines proves nothing and
  closes nothing. A miss goes to `## Discovered` with the session's id, and with the
  fact whether the line stood in the session's final reply.

Result, reported by the owner on 2026-12-27: passed. The run's end line: `Roles in 2 of 2
designs: /ciso 1, /cmo 1, /lawyer 1. Answers: 1 changed the design, 2 changed nothing.`

## Not picked

- Stronger words for a line in the middle of the session. The session of the live check
  wrote no text there at all. More words do not make such a text.
- A change of `PROGRESS_RULE`. It would add text to every build and triage session, and
  they have no roles lines.
- A script that reads the roles from `## Roles` in the epic file. A design with one
  decision has no epic file, and the result word would need a new fixed form.
- Plain role lines in the final reply, with no `PROGRESS:` word. This needs new script
  code for the same thing.
- A second live run. The owner ruled it out.

## Assumptions

- The model writes the lines when they are part of the end form of step 7. One failed
  run is the only evidence; no run has shown the new place.
- The final reply of a session reaches the script as a text block of the session's own
  message. The code of `take` and the present tests rest on this too.
- The owner accepts that he sees a roles line at the end of a design session.
- The owner's next loop run in `checkup` is the proof, and phase 12 stays open until
  then.

## Risks

- The session leaves the lines out again. Then the run's end says so, and the finding
  goes to `## Discovered`. Nothing else breaks: the design is decided as before.
- A session writes a roles line after the `AUTO DESIGN` line. The script still finds
  the end line, and the role still counts.
- Another rule text of the future repeats "none in your final reply" more strongly. The
  words in step 7 name the conflict, so the newer text must be checked against them.

## The review (D200)

One review, 2026-12-23, by the model: no owner was in the session. The Skeptic gave 8
objections. The verdict: REVISE, applied above.

Accepted:

- 2: the exception said "another rule" and did not name it. Step 7 now names the rule
  against `PROGRESS:` lines in a final reply.
- 3: the closing condition could pass with only none lines. It now needs a design with
  a role.
- 7: step 7 named roles lines for every project. It now starts with "With a roles
  list".
- 8: a line kept from step 2 could be stale after a review, and the exception could
  cover other progress lines. Step 2 no longer says "keep", and the exception holds
  "for them" only.

Rejected:

- 1: the cause is not known, and the fix is a guess. True, and "Assumptions" says so.
  The fix costs two text edits and one test. A miss shows in the run's end line.
- 4: the session must remember step 2 over many steps. The findings stand in the files
  that the session wrote, and a resumed session keeps its context. A review part that
  is never resumed is a failed session, and it does not count.
- 5: a final reply may hold the line as a bullet or in a code block. The `AUTO DESIGN`
  line has the same risk, and the loop reads it from the final reply in every design
  session. A wrongly formed line shows as a miss.
- 6: no live run shows that the final reply reaches `take` as a text block. The stream
  holds the final message as a message of the session, as every earlier one. A miss
  with the line in the reply would show this, and the closing condition asks for that
  fact.
