# TODO

## Now

- [ ] [phase 5] `skill_update.py` updates the skill library from the collection's
  newest release. Design: `docs/epics/skill-library-update.md`; D74–D77 in
  `docs/epics/decision-log.md`.
  1. `skills/find-skill/skill_update.py`: the command, the seven steps, the "edited"
     rules, the checksum, the state file and the report, as "The script" defines
     them. Python's standard library only. The release lookup and the download are
     two functions of their own, so a test can replace them.
  2. `skills/find-skill/test_skill_update.py`: every case of "Testing". Temporary
     folders only; never the network, never the real library.
  3. `skills/find-skill/SKILL.md`: add the section of "The skill's text", word for
     word, after "The keywords". Change nothing else; the frontmatter stays.
  4. Do not run the script on the real library in this item, not as a dry run
     either.
  5. A `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py`,
  `python skills/find-skill/test_skill_index.py` and `python test_link.py` pass; in
  `skills/find-skill/SKILL.md` only the new section differs from before; and
  `skill_index.py` is unchanged.

- [ ] [phase 5] The first update of the real library. Design: "The first run" in
  `docs/epics/skill-library-update.md`; D74–D77. The owner confirmed this run and
  its changes to `~/.claude/skills-archive/` on 2026-10-08. Start only when the
  item above is closed. Call the scripts by their full paths.
  1. Copy `~/.claude/skills-archive/` whole to `~/.claude/skills-archive.backup/`.
     Check that both hold the same number of files. If the backup folder already
     exists, stop and report it.
  2. Run `skill_update.py --dry-run --edited-since 2026-02-26`. Expected: `edited by
     you` names only `imagen`; `not in the collection` names `automate-whatsapp`,
     `culture-index`, `docx`, `observe-whatsapp`, `pdf`, `pptx`, `research-engineer`,
     `vercel-deploy-claimable` and `xlsx`; `failed` is 0 or names a few folders. The
     counts of new and updated folders may differ from the design: the collection
     moves every day. If `edited by you` names any other folder, or the run stops
     with an error, stop and report it; change nothing.
  3. Run `skill_update.py --edited-since 2026-02-26`.
  4. Run `skill_update.py` once more. It must print `up to date`.
  5. Run `skill_index.py search telegram postgres`, so the list rebuilds.
  6. Record in the design, under a new heading "Measured — the first run" with the
     date: the release, the report's lines, the run's time, the number of skills
     without keywords from the search's last line, and every `failed` folder.
  7. Never start the keyword run and never delete the backup: both are the owner's.
     Tell the owner in the final report how many skills wait for keywords and the
     estimated cost from "Keywords after an update".
  8. A `CHANGELOG.md` entry with the measured numbers; `PLAN.md` phase 5 status
     `done` with the date.
  **Done when:** `~/.claude/skills-archive/UPSTREAM.json` names the release of the
  run; line 3 of `~/.claude/skills-archive/imagen/SKILL.md` still starts with
  `description: "Generate images from a text prompt`; the nine folders of step 2
  still hold their `SKILL.md`; the search of step 5 lists `telegram-bot-builder` and
  `postgresql`; the second run prints `up to date`; and the backup folder exists.

## Discovered

- [phase 1] `skill_index.py` lists only folders that hold a `SKILL.md` directly, so a
  skill one level deeper is never found by a search — skill_index.py:67. In the
  library 20 `SKILL.md` files sit deeper: 10 in `game-development/`, 5 in
  `libreoffice/`, 4 in `security/`, 1 in `app-builder/`. The collection's release
  v19.1.0 holds 105 such files. Measured 2026-10-08.
