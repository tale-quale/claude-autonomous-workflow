# TODO

## Now

- [ ] [phase 1] The design review's measured cost is in its design — D53 in
  `docs/epics/decision-log.md`. In `docs/epics/design-review.md`, and nowhere else:
  1. Under "Risks", in the last bullet, add after the first measurement: `Second real
     review, 2026-10-05: 105,775 tokens by the harness's count, in 2 tool uses and 764
     seconds, for an epic file of about 28,000 bytes.`
  2. Under "Cost", at the end of the "Per review" line, add: `Measured so far: 30,961
     and 105,775 tokens; see "Risks".`

  The review itself does not change. Do not touch `skills/brainstorming/SKILL.md`.
  **Done when:** both parts of the file hold `105,775`, and `git status --short` shows
  no other changed file.

- [ ] [phase 1] `find-skill` starts only on the owner's command — D56 in
  `docs/epics/decision-log.md`; it changes D15 and replaces D18. Design:
  `docs/epics/skill-finder.md`, "The skill's frontmatter".
  1. In `skills/find-skill/SKILL.md`, replace the `description:` line with this one
     line, word for word, and keep the file's line endings:
     `description: Use when the user types /find-skill <topic>. Searches the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a fitting skill, uses it now, and offers to copy it into the project.`
  2. In the body of the same file, delete the sentence `If you started this search on
     your own, say in one line which skill you use, then continue.` Change nothing
     else in the body.
  3. In `docs/epics/skill-finder.md`, under "The skill's frontmatter": give the new
     line as the live wording since the day of the change, and say that D56 removed
     the auto-start wording after 0 starts in 26 real sessions. Under the headless
     checks, mark check 3 as retired by D56. Leave every measured part as it is.

  Run no headless test: `/find-skill` is a command and does not depend on the
  description.
  **Done when:** the frontmatter holds the new line; a search for `MUST be used first`
  and for `on your own` in `skills/find-skill/SKILL.md` finds nothing; and
  `python skills/find-skill/test_skill_index.py` passes.

- [ ] [phase 3] `judge.py` names the HTTP status of a broken answer — D54 in
  `docs/epics/decision-log.md`; it builds on D47. Design: `docs/epics/auto-triage.md`,
  "Output" and "When something breaks".
  1. In `skills/brainstorming/judge.py`, every `bad-answer` carries the status of the
     answer it came from: `owner bad-answer 401`, and `owner bad-answer 200` for a
     broken body with status 200. The same in the `--cases` form. Nothing else changes:
     the proposal still goes to the owner, no new call, no retry, the same exit codes,
     and `--check` still uses no network.
  2. In `skills/brainstorming/test_judge.py`, bring check 9 and the `--cases` test in
     line, and add a case with status 401.
  3. In `docs/epics/auto-triage.md`, bring the text in line: the example under
     "Output", the "broken answer" bullet under "When something breaks", the `--cases`
     line that names `owner bad-answer`, and check 9 under "Checks".

  **Done when:** `python skills/brainstorming/test_judge.py` passes, and one of its
  tests gets `1 owner bad-answer 401` for an answer with status 401.

## Discovered

- [phase 3] The owner found the closing question of the auto triage confusing,
  2026-10-05: "Confirm a proposal by its number, or change a route." The owner asked
  whether it concerns only the proposals whose entries stay in `## Discovered`. The
  report did not say what a confirmation does, or what happens to a proposal that is
  not confirmed.
