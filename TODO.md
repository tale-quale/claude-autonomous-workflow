# TODO

## Now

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
- [phase 1] `docs/epics/skill-finder.md` still says the agent starts `find-skill`
  alone, after D56 removed that: "What changes" ("The agent starts it alone when a
  task needs know-how…"), "After a match" ("If the agent started the finder alone, it
  says in one line which skill it uses…", a sentence the skill body no longer has),
  and the first bullet under "Risks". The D56 item named only "The skill's
  frontmatter" and the headless checks. Seen 2026-10-05 while closing that item.
- [phase 1] `docs/epics/design-review.md`: the heading "Cost (estimates, not
  measured)" now stands over a line with two measured values, 30,961 and 105,775
  tokens. The D53 item named only the two added sentences. Seen 2026-10-05.
