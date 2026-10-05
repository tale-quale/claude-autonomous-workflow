# TODO

## Now

## Discovered

- [phase 1] [design] `find-skill` did not start on its own in any of 26 real sessions on 3–4
  Oct UTC (12 `/goal` runs, 14 brainstorming sessions; MeshBowl and this repo).
  MeshBowl's work is Python, Postgres and LLM calls, which no listed skill covers.
  The description costs about 110 tokens in every session. Measured from the
  transcripts, 2026-10-03.
- [phase 1] The brainstorming session of commit 14b2384 wrote its decisions as a
  heading and a `**Short:**` paragraph only, with no understanding summary and no
  assumptions in the log (checked: the first and the fourth of its five decisions).
  Step 4 of the brainstorming skill asks for the summary, the assumptions and the
  full decision. Seen in `git show 14b2384:docs/epics/decision-log.md`, 2026-10-05.
- [phase 1] The Skeptic helper of the design review on 2026-10-05 used 105,775 tokens
  by the harness's count, in 2 tool uses and 764 seconds, to read one design file of
  about 28,000 bytes. `design-review.md` estimates a review at one helper with
  15,000–30,000 tokens of start-up text, plus the epic file and the reply.
- [phase 3] A wrong key passes `judge.py --check`, which looks only for the variable.
  Each proposal then gets `owner bad-answer` with no reason, and the design gives its
  entry `[owner]`. Measured 2026-10-05: one request with a made-up key answered status
  401, "User not found.".
- [phase 3] `judge.py` compares Jev's raw score with the pass line and prints two
  decimals, as the design says. A `may` of 0.647 at the pass line 0.65 prints
  `owner 0.65`. Checked with `verdict` in `judge.py`; not seen live.
- [phase 3] The first headless test call of 2026-10-05 could not read the side file:
  "Claude requested permissions to read from
  C:\Users\taleq\.claude\skills\brainstorming\auto-triage.md, but you haven't granted
  it yet." The session ran a normal triage and asked for a confirmation. The file lies
  outside the project folder, and `~/.claude/settings.json` holds no permission rules.
  A second call with the read allowed passed. What an interactive session does was not
  tested.
