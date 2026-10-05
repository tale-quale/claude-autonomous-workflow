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

- [phase 1] [owner] `find-skill` did not start on its own in any of 26 real sessions on 3–4
  Oct UTC (12 `/goal` runs, 14 brainstorming sessions; MeshBowl and this repo).
  MeshBowl's work is Python, Postgres and LLM calls, which no listed skill covers.
  The description costs about 110 tokens in every session. Measured from the
  transcripts, 2026-10-03.
- [phase 3] [owner] The first headless test call of 2026-10-05 could not read the side file:
  "Claude requested permissions to read from
  C:\Users\taleq\.claude\skills\brainstorming\auto-triage.md, but you haven't granted
  it yet." The session ran a normal triage and asked for a confirmation. The file lies
  outside the project folder, and `~/.claude/settings.json` holds no permission rules.
  A second call with the read allowed passed. What an interactive session does was not
  tested.
