# Updating the skill library

Status: confirmed by the owner 2026-10-08. Decisions:
[decision-log.md](decision-log.md), D74–D78. Steps: `TODO.md ## Now`.

Since 2026-12-23 a folder with hidden characters is held back (D193,
[skill-update-hidden-characters.md](skill-update-hidden-characters.md)).

## Problem

`~/.claude/skills-archive/` is a copy of the `skills/` folder of one GitHub
collection, taken on 2026-02-25. It is a plain folder, not a git copy, so nothing
updates it. The collection was renamed from `sickn33/antigravity-awesome-skills` to
`sickn33/agentic-awesome-skills` and released v19.1.0 on 2026-10-08.

Measured 2026-10-08, the library against v19.1.0, by folder name:

| | Skill folders |
|---|---|
| In the library | 929 |
| In the collection | 2,560 |
| In both | 920 |
| Only in the collection (new) | 1,640 |
| Only in the library | 9 |

The 9 are `automate-whatsapp`, `culture-index`, `docx`, `observe-whatsapp`, `pdf`,
`pptx`, `research-engineer`, `vercel-deploy-claimable` and `xlsx`.

The owner changed one skill himself: `imagen` got a new description (D43).

## What changes

- The owner types `/find-skill --update`. A script brings the library to the
  collection's newest release: all of it, not a chosen part (D74).
- A folder the owner edited is skipped. A folder the collection no longer has is
  kept. The script names both (D75).
- The script calls no model and never starts the keyword run (D77).

## The script

`skills/find-skill/skill_update.py`, beside the search script. Python's standard
library only; no git.

    python skill_update.py [--library <folder>] [--dry-run] [--edited-since YYYY-MM-DD]

`--library` names another library than `~/.claude/skills-archive/`, as in
`skill_index.py`. The source is one constant at the top of the file:
`sickn33/agentic-awesome-skills`.

### The steps

1. **The release.** Read `tag_name` from
   `https://api.github.com/repos/<source>/releases/latest`. When the state file
   already holds this release, print `up to date: <release>, updated <date>` and
   stop. Nothing is downloaded.
2. **The download.** Stream
   `https://codeload.github.com/<source>/tar.gz/refs/tags/<release>` and unpack only
   what is under the archive's `skills/` folder, into a new temporary folder beside
   the library (`tempfile.mkdtemp(prefix="skills-update-", dir=<the library's
   parent>)`). The same drive makes every later move a rename.
   - The first two path parts (`<repo>-<release>/skills/`) are dropped, so paths
     stay short on Windows.
   - Only plain files and folders are unpacked, with `filter="data"`. A link or a
     special file is skipped.
   - A folder with a member that cannot be written is marked `failed`.
   - The unpacking keeps, for each folder, the list of the files it wrote (D78).
3. **The check.** When the download holds fewer folders with a `SKILL.md` than half
   of the library's folders with a `SKILL.md`, stop with an error. The library is
   untouched. This catches a broken download and a collection that changed its
   layout.
4. **The plan.** Every top-level folder of the download gets one state:

   | State | When | What happens |
   |---|---|---|
   | new | the library has no such folder | copied in; recorded |
   | unchanged | not edited, and the download's checksum equals the record | nothing |
   | updated | not edited, and the checksums differ | replaced; recorded |
   | edited | edited by the owner | skipped; named |
   | failed | the unpacking or the move failed, a file cannot be read, or a file of the list is missing (D78) | left as it is; named |
   | hidden | it would be new or updated, and a name or a text in it holds a hidden character (D193, [the check](skill-update-hidden-characters.md)) | not moved in; the library keeps its old folder and record; named |

   A top-level library folder that is not in the download is `not in the
   collection`: kept and named, with or without its own `SKILL.md` (D82). Its
   record, if any, is dropped.
5. **The changes.** With `--dry-run`, skip this step. A new folder is moved in. An
   updated folder: the library's folder moves into the temporary folder, the new one
   moves in; when the second move fails, the old one moves back and the folder is
   `failed`.
6. **The state file**, written last, through a temporary file and `os.replace`.
7. **The report**, then the temporary folder is deleted. It is deleted on an error
   too.

A `failed` folder that is new is not copied in. One that the library has keeps its
record.

The unit is a top-level folder, not a skill. A group folder such as `security/`,
which holds skills one level deeper, is one unit. The line `not in the collection`
names such a folder too: every top-level folder of the library that the download
does not have, with or without its own `SKILL.md` (D82).

### "Edited by the owner"

- **A folder with a record** is edited when its checksum today differs from the
  record.
- **A folder without a record** is edited. The script never overwrites a folder
  whose origin it does not know.
- **`--edited-since <date>`** changes the second rule for one run: a folder without
  a record is edited only when one of its files changed after that date. It is for
  the first run, when no state file exists.

A skipped folder gets no new record, so it stays protected. To take the
collection's version, the owner deletes the folder; the next update sees a new
folder and copies it in.

A folder the owner deleted comes back the same way. The library follows the whole
collection (D74).

### A file the antivirus blocks (D78)

Windows Defender reads a file when the script opens it. It can block that read, and
it can delete the file some seconds later. Measured 2026-10-08: see "Measured
2026-10-08 — the first dry run". Defender stays on; the script never changes a
security setting.

- **A read error.** When a file of a downloaded folder cannot be read for the
  checksum, the folder is `failed`. The same holds when a file of the library's
  folder of that name cannot be read: the script cannot tell whether the owner
  edited it.
- **A missing file.** After the checksum of a downloaded folder, every path of its
  list must exist as a file. If one is missing, the folder is `failed`. Only names
  are checked; no file is read.
- **Once more before the move.** In step 5, the same name check runs just before a
  new or updated folder moves. If a file is missing, the folder is `failed` and
  nothing of it moves.

The report does not say why a folder failed: the script cannot know the cause.

### The checksum

SHA-256 over the folder's files, sorted by their path relative to the folder, with
`/` as separator: for each file the path, a NUL byte, the size as decimal text, a NUL
byte, the bytes. `__pycache__` folders and `.pyc` files are left out, so running a
skill's script does not count as an edit.

### The state file

`~/.claude/skills-archive/UPSTREAM.json`. A loose file, so the search skips it.

    {
      "source": "sickn33/agentic-awesome-skills",
      "release": "v19.1.0",
      "updated": "2026-10-08",
      "folders": {"<folder name>": "<checksum of the folder as the collection had it>"}
    }

### The report

At most about ten lines. Counts for every state; names only for `edited`, `not in
the collection` and `failed`, at most 20 names per line, then `and <N> more`.

    v19.1.0 (was: none)
    new: 1640
    updated: 812
    unchanged: 107
    edited by you, kept: 1: imagen
    not in the collection, kept: 9: automate-whatsapp, culture-index, ...
    failed, kept as they were: 0

A dry run starts with `dry run, nothing changed:`. The numbers above are an example,
not a measurement.

Only when a folder is `hidden`, one more line follows the `failed` line. It names each
such folder with its first hit; see "The report" in
[skill-update-hidden-characters.md](skill-update-hidden-characters.md).

### What it never touches

Loose files of the library (`INDEX.txt`, `README.md`, the state file aside),
library folders that are not in the download (`docs`, `synced`, `SPDD`), the loose
files of the collection's `skills/` folder, and skills copied into projects or into
`~/.claude/skills/`.

### Built 2026-10-08

Three details the build settled, inside the rules above:

- `--edited-since` counts a file changed on that date too: from 00:00 local time.
- A download that ends before its announced length (`Content-Length`) stops the run
  with an error. Without it, `tarfile` ends a cut archive silently, and the missing
  folders would count as `not in the collection`.
- When the second move of an updated folder fails and the old folder cannot move
  back either, the run stops, keeps the temporary folder and names the place of the
  old folder. No state file is written.

### Failed folders after the run (D173)

Status: decided by the model, 2026-12-20. Nothing changes.

**The finding.** A real run writes the new release into the state file, also when
folders are `failed`. A second run on the same release prints `up to date` and stops
before the download. It does not try the failed folders again and does not name
them. Read from `update()` on 2026-10-08.

**The decision.** The script, the state file and the skill text stay as they are.

**Why.** Measured 2026-12-20: the collection published 12 releases in the 15 days
before (v21.11.0 on 2026-12-06 to v22.9.0 on 2026-12-20). So a run after a failure
nearly always meets a new release. It then runs in full, tries the failed folders
again and names them in its report. The only failure seen is permanent: Defender
blocks one file of `pentest-tools` in every run (3 of 3, all on 2026-10-08).

**What is lost.** For about one day after a run with failed folders, a second run
prints `up to date` and does not name them. A folder that failed for a passing
reason, such as a locked file, waits for the next release.

**Not picked.**

- **A list of the failed folders in the state file, and a second line after `up to
  date`.** The first draft. A build session of about 100,000 tokens (an estimate)
  for a gap of about one day. The real library's state file has no list, so it
  would show nothing before the next full run, which names the folder anyway.
- **A flag `--retry`.** No seen case needs it. For `pentest-tools` it downloads
  135 MB, takes about 3.5 minutes, fails again and makes Defender report the same
  file once more. It is a full update, so folders the owner deleted come back.
- **Every update tries the failed folders again by itself.** An endless download
  while one folder fails every time.
- **The state file keeps the old release after a failure.** The same endless
  download.

## The skill's text

`skills/find-skill/SKILL.md` gets one section after "The keywords". The frontmatter
stays as it is.

```markdown
## The update

Only for `/find-skill --update`, or when the owner asks, run `python "<this skill's base directory>/skill_update.py"`. It downloads the newest release of the collection into the library. Report its lines. Never start the keyword run after it.
```

## Keywords after an update

Nothing changes in `skill_index.py`. The next search sees a new fingerprint and
rebuilds the list. A new skill, and a skill whose description changed, has no
keywords; it is still found by its name and description. The search's last line
says how many wait. The owner starts `/find-skill --keywords` when he wants.

Estimated for the first update: about 2,190 skills without keywords: 1,640 new and
about 550 of the 920 old ones, whose description differs from the collection's
`skills_index.json` (compared 2026-10-08; the real count comes with the first run).
At the measured $0.24–0.42 and 23,000–48,000 tokens per 100 skills
([skill-finder.md](skill-finder.md), "Measured 2026-10-03 — the keywords") that is
about 22 Sonnet calls, $5–9 and 0.5–1.05 million tokens, before retries.

## The first run

No state file exists, so the first run needs three things more:

1. **A backup.** Copy the whole library to `~/.claude/skills-archive.backup/` first
   (51.5 MB, 3,577 files). The owner deletes it when he is content.
2. **`--edited-since 2026-02-26`.** Measured 2026-10-08: the only folders with a
   file changed after that day are `imagen` (the owner's edit) and `synced` (not in
   the collection).
3. **A dry run before the real run.** It must name `imagen` as the only edited
   folder.

## Token cost

- **Per session:** none. The frontmatter is unchanged, and the body loads only on
  `/find-skill`.
- **Per `/find-skill` use:** about 70 tokens more for the new section (estimated
  from its 280 characters).
- **Per update:** one command and a report of about ten lines in the main session.
  The script calls no model.
- **The keyword run** is the only costly part. The owner starts it; the update
  never does (D77).

## Measured 2026-10-08

- `git ls-remote` and `git clone` could not connect to `github.com` from this PC's
  Git Bash (three tries: "Failed to connect to github.com port 443"). `curl` reached
  `github.com`, `api.github.com`, `codeload.github.com` and
  `raw.githubusercontent.com` in the same shell.
- The release archive of v19.1.0: HTTP 200, 135,118,804 bytes, 12.6 s.
- The collection's `skills/` folder is flat: 2,560 top-level folders with a
  `SKILL.md`, and 2,665 `SKILL.md` files in all. The other 105 sit one level deeper.
- The collection's own index gives 2,665 entries. By its `risk` field: 1,272
  `critical`, 1,110 `safe`, 143 `offensive`, 103 `none`, 37 `unknown`.
- The library holds one `__pycache__` folder.

## Measured 2026-10-08 — the first dry run

- The backup was made: library and backup hold 3,577 files each.
- `skill_update.py --dry-run --edited-since 2026-02-26` stopped after 3 min 46 s with
  an error and printed no report: `[Errno 22] Invalid argument` for
  `pentest-tools/src-hunter/references/payloader/by-category/web/xss跨站脚本.md` in the
  temporary folder. The library was unchanged, and the temporary folder was deleted.
- Windows Defender lists that file at the same minute as
  `Trojan:HTML/Redirector.BQ!atmn`, severity 5 (severe). The file is a list of XSS
  payloads. The unpacking wrote it; the read for the checksum was blocked.
- `pentest-tools` is not in the library: it would be a new folder.
- The run stopped at the first blocked file, so the number of such folders is not
  known.
- The download alone took 12.6 s before. How much of the 3 min 46 s is Defender's
  scanning was not measured.

## Measured 2026-10-08 — the first run

After D78. The release: v19.1.0.

- The dry run, 3 min 41 s, and the real run, 3 min 35 s, printed the same lines:

      v19.1.0 (was: none)
      new: 1641
      updated: 922
      unchanged: 0
      edited by you, kept: 1: imagen
      not in the collection, kept: 9: automate-whatsapp, culture-index, docx, observe-whatsapp, pdf, pptx, research-engineer, vercel-deploy-claimable, xlsx
      failed, kept as they were: 1: pentest-tools

- `failed`: only `pentest-tools`, a new folder. It is not in the library. Defender
  flagged the same one file in each of the three runs, and no file inside the
  library.
- A second run printed `up to date: v19.1.0, updated 2026-10-08` in 1.5 s.
- The library grew from 3,577 files (61 MB on disk) to 8,475 files (111 MB), and
  from 929 to 2,568 folders with a `SKILL.md`. The backup still holds 3,577 files.
- `UPSTREAM.json` holds 2,563 records. After the run, the checksum of every recorded
  folder equals its record: no file was lost after the move.
- `unchanged` is 0: of the 929 `SKILL.md` files the backup shares with the library,
  919 differ now. The 10 that are the same are `imagen` and the 9 kept folders. Why
  every old folder differs was not examined.
- `imagen` keeps the owner's description, and the 9 folders keep their `SKILL.md`.
- `skill_index.py search telegram postgres` rebuilt the list in 2.2 s: 2,568 skills,
  **2,199 without keywords**. It lists `postgresql`, but not `telegram-bot-builder`.
  28 skills match `postgres` and 10 match `telegram`; the list holds 8, and it shows
  7 `postgres` skills and `telegram-automation`. `telegram-bot-builder` lost its
  keywords, because its description changed, so it ranks lower. `search telegram`
  and `search telegram bot` both list it.
- The keyword run was not started. For 2,199 skills the estimate of "Keywords after
  an update" gives about 22 Sonnet calls, $5–9 and 0.5–1.05 million tokens.

## Testing

Unit tests in `skills/find-skill/test_skill_update.py`, on temporary folders. The
release lookup and the download are two functions; the tests replace them with a
local fake. No test uses the network or the real library.

- A new folder is copied in and recorded.
- A changed folder that was not edited is replaced. An unchanged one is left, and
  the change time of its `SKILL.md` stays.
- An edited folder is skipped and named, and its record stays.
- A folder without a record is skipped. With `--edited-since`, an old one is
  replaced and one with a newer file is skipped.
- A library folder that the download lacks is kept and named, with or without a
  `SKILL.md` (D82). A group folder with one `SKILL.md` one level deeper is named
  too, and not named when the download has it.
- A deleted folder comes back.
- `--dry-run` changes no file, writes no state file and prints the same counts.
- A download with too few skill folders stops with an error and changes nothing.
- The same release stops before the download.
- A move that fails leaves the old folder in place and names it.
- A `__pycache__` folder inside a skill does not make it edited.
- `INDEX.txt` and the other loose files are untouched.
- The unpacking, on a small archive built in the test: members outside `skills/`
  are left out, a link is skipped, the first two path parts are dropped.
- A list of more than 20 names ends with `and <N> more`.
- D78: a downloaded folder with a file that cannot be read is `failed` and named;
  its library folder is unchanged, and the other folders are updated.
- D78: a downloaded folder that lacks a file of its list is `failed`, in a dry run
  too.
- D78: a file that disappears between the plan and the move makes its folder
  `failed`; a new folder is then not copied in.
- D78: a library folder with a file that cannot be read is `failed` and unchanged.
- D78: the unpacking returns the files it wrote, per folder.

On the real library, in the first run: see "The first run" and the `## Now` item.

## Ruled out

- **Refresh only the 920 skills the library has.** The owner wants the new skills
  too (D74).
- **New skills only from chosen topics.** A filter to keep up on every update (D74).
- **The collection always wins.** The owner's edits would be lost silently (D75).
- **Delete what the collection removed.** The owner keeps them and deletes by hand
  (D75).
- **A git copy that is pulled.** git could not connect on this PC, the repository
  is about 280 MB, and the library must stay a flat folder (D76).
- **One download per file through the API.** About 12,000 requests against a limit
  of 60 per hour without a login (D76).
- **A side folder for the owner's own versions.** The owner would have to remember
  to edit there, not in the library (D76).
- **The newest unreleased state.** A release is a state the collection's owner
  marked as finished (D76).
- **A schedule or a reminder.** The owner starts each update (D76).
- **The keyword run starts after the update.** Paid work that nobody asked for
  (D77).
- **The library is excluded from the antivirus.** A security setting changes, and
  files the antivirus calls a trojan land in the library (D78).
- **Only a read error counts, with no check for missing files.** A file the
  antivirus deleted silently would leave an incomplete folder in the library (D78).
- **Phase 5 stops because of such content.** The owner wants the collection (D78).

## Risks

- **The collection changes its layout.** It was renamed once and is growing into a
  larger product. The check in step 3 stops the run before the library changes.
- **The keyword run is long.** About 22 calls can reach the account's session
  limit, and batches of security skills were stopped by a safety filter before
  ([skill-finder.md](skill-finder.md)). The run stops cleanly and a second run goes
  on.
- **A file name the collection allows and Windows does not.** That folder is
  `failed`: left as it is and named.
- **The antivirus deletes a file after its folder is in the library.** The script
  cannot see that. At the next update the folder's checksum differs from its
  record, so the report names it under `edited by you` (D78).
- **A folder the antivirus blocks never arrives.** Every update names it under
  `failed` again. On 2026-10-08 that is `pentest-tools`; how many more is not known
  before the next dry run (D78).
