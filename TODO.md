# TODO

## Now

- [ ] [phase 1] The library skill `imagen` gets a description — D43 in
  `docs/epics/decision-log.md`. The file is outside this repo, so no commit holds it.
  1. In `~/.claude/skills-archive/imagen/SKILL.md`, replace line 3, `description: |`,
     with this one line, and change nothing else:
     `description: "Generate images from a text prompt with Google Gemini's image model. Use when the user asks to generate or create an image, picture, icon, logo, illustration or UI asset."`
  2. Run one `skill_index.py` search for `image generation`, so the list file
     refreshes itself.
  **Done when:** the `imagen:` line of `~/.claude/skills-archive/INDEX.txt` holds the
  new description and still holds its keywords, and the search returns `imagen`.

- [ ] [phase 1] The cut design names the real line endings — D44 in
  `docs/epics/decision-log.md`. In `docs/epics/decision-log-cut.md`, under "The skill
  texts", replace `Both files have CRLF line endings; keep them.` with
  `` `skills/autonomous-development/SKILL.md` has CRLF line endings and `skills/brainstorming/SKILL.md` has LF; keep them. ``
  **Done when:** the file holds the new sentence, and `git ls-files --eol` still shows
  CRLF for `skills/autonomous-development/SKILL.md` and LF for
  `skills/brainstorming/SKILL.md`.

- [ ] [phase 1] The four lost design links come back — D45 in
  `docs/epics/decision-log.md`. In that file, add one line directly under each of
  these session headings, with a blank line before and after it, in the form of the
  existing `Epic: [cheaper-sessions](cheaper-sessions.md)` line:
  - `## 2026-09-29 — Split closed items out of …` → `todo-done-split`
  - `## 2026-10-01 — The workflow moves into its own git repo` → `workflow-repo`
  - `## 2026-10-01 — Archive the skill pack; …` → `skill-archive`
  - `## 2026-10-02 — A finder for library skills` → `skill-finder`

  Do not change `cut_log.py`.
  **Done when:** each of the four sessions has its `Epic:` line, each linked file
  exists in `docs/epics/`, and a `cut_log.py` run after the commit leaves the four
  lines in place.

## Discovered

- [phase 1] [design] `find-skill` did not start on its own in any of 26 real sessions on 3–4
  Oct UTC (12 `/goal` runs, 14 brainstorming sessions; MeshBowl and this repo).
  MeshBowl's work is Python, Postgres and LLM calls, which no listed skill covers.
  The description costs about 110 tokens in every session. Measured from the
  transcripts, 2026-10-03.
