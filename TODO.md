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
  **Waits for the owner (2026-10-03):** step 1 is done and the list file holds the new
  description. The refresh dropped the 22 keywords: `skill_index.py` keeps keywords
  only while the description is unchanged (`skill-finder.md`, "A new skill, or one
  whose description changed, gets ` ()`"). The search for `image generation` no longer
  returns `imagen`. The owner chooses how the keywords come back.

## Discovered

- [phase 1] [design] `find-skill` did not start on its own in any of 26 real sessions on 3–4
  Oct UTC (12 `/goal` runs, 14 brainstorming sessions; MeshBowl and this repo).
  MeshBowl's work is Python, Postgres and LLM calls, which no listed skill covers.
  The description costs about 110 tokens in every session. Measured from the
  transcripts, 2026-10-03.
