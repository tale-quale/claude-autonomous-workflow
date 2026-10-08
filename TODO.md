# TODO

## Now

- [ ] [phase 5] `skill_update.py` skips a folder with a blocked or missing file.
  Design: "A file the antivirus blocks" in `docs/epics/skill-library-update.md`;
  D78.
  1. `unpack` and `download_release` return two things: the failed folders, and the
     files written per folder as `{folder name: [paths relative to the folder, with
     /]}`. The fake downloads of the tests return the same.
  2. The plan: a read error (`OSError`) in the checksum of a downloaded folder, or
     of the library's folder of that name, makes the folder `failed`. After the
     checksum of a downloaded folder, every path of its list must exist as a file;
     if not, the folder is `failed`.
  3. The changes: the same name check runs again just before a new or updated
     folder moves. If a file is missing, the folder is `failed` and nothing of it
     moves.
  4. A `failed` folder keeps its record, if it has one. The report's lines stay as
     they are.
  5. `skills/find-skill/test_skill_update.py`: the five D78 cases of "Testing".
  6. Do not run the script on the real library in this item, not as a dry run
     either.
  7. A `CHANGELOG.md` entry.
  **Done when:** `python skills/find-skill/test_skill_update.py`,
  `python skills/find-skill/test_skill_index.py` and `python test_link.py` pass, and
  `skill_index.py` and `skills/find-skill/SKILL.md` are unchanged.

- [ ] [phase 5] The first update of the real library. Design: "The first run" in
  `docs/epics/skill-library-update.md`; D74–D78. The owner confirmed this run and
  its changes to `~/.claude/skills-archive/` on 2026-10-08. Start only when the
  item above is closed. Call the scripts by their full paths.
  1. Done 2026-10-08: `~/.claude/skills-archive.backup/` exists and holds the
     library's 3,577 files. Do not copy again. Check that the library and the backup
     still hold 3,577 files each; if not, stop and report it.
  2. Run `skill_update.py --dry-run --edited-since 2026-02-26`. Expected: `edited by
     you` names only `imagen`; `not in the collection` names `automate-whatsapp`,
     `culture-index`, `docx`, `observe-whatsapp`, `pdf`, `pptx`, `research-engineer`,
     `vercel-deploy-claimable` and `xlsx`; `failed` names `pentest-tools` (D78) and
     maybe a few more folders. The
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
- [phase 5] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 5] A group folder without its own `SKILL.md` (e.g. `security/`) that the
  collection removes is kept but not named in the report: `not in the collection`
  lists only folders with a `SKILL.md` — skill_update.py, `skill_folders()`. Read
  from the code 2026-10-08.
- [phase 1] `move_done.py` printed `decision log: cut 0`, and the same run removed 26
  lines from `docs/epics/decision-log.md`: the "Understanding" and "Assumptions"
  blocks of the 2026-10-08 session (D74–D77). One `## Now` item that names D74–D77
  was still open. Seen in commit 994cd66, 2026-10-08.
