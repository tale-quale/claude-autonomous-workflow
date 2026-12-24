# The update holds back skills with hidden characters

Status: decided by the model and built, 2026-12-23.

Decision: [decision-log.md](decision-log.md), D193, with the review and its outcome.
Belongs to [skill-library-update.md](skill-library-update.md). It adds one check to
`skills/find-skill/skill_update.py`. Steps: `TODO.md ## Now`.

## Problem

`/find-skill --update` downloads a community collection into
`~/.claude/skills-archive/`. Nothing checks the skill texts. A search of the script
for scan, inject, unicode, hidden and malicious found only its checksum code
(2026-12-23).

A skill from the library reaches a model in two ways:

- `/find-skill` uses a found skill at once, straight from the library.
- "Choosing project skills" copies a chosen folder whole into a project.
  `outer_audit_tool` has four such folders.

A study confirmed 157 malicious skills among 98,380 community skills (arXiv
2602.06547). The entry does not say how many of them used hidden characters. The
collection published 12 releases in 15 days (measured 2026-12-20, D173).

Hidden characters here are two groups. A person does not see them on the screen. A
model reads them.

- Unicode tag characters, U+E0000–E007F.
- Text-direction controls, U+202A–202E and U+2066–2069.

Measured 2026-12-23 on the library:

- First measurement, 7,222 text files: 0 hold a character of the two groups. 16
  skills hold a phrase like "ignore previous instructions"; ordinary security skills
  are among them. The scan took 118 s in one process.
- Second measurement, with the rules of "The check" below, all 8,476 files: 74 hold
  a NUL byte and are skipped. The other 8,402 are all valid UTF-8. 0 hold a hidden
  character. 0 folder or file names hold one. The run took 22 s; the files were
  already read once that day, so a first read is slower.

## The decision

The update checks every folder it is about to move into the library. A folder with
a hidden character is not moved in. The report names it. No model is called.

This narrows D74: the library follows the whole collection, except folders with
hidden characters. D78 did the same for folders the antivirus blocks.

## The check

**Which characters.** Exactly the two groups above.

**Which folders.** Only a downloaded folder whose state would be `new` or
`updated`. An `unchanged` folder is not moved. An `edited` folder is the owner's and
is not moved. A `failed` folder is not moved.

**Where it looks.** In three places:

- The name of the top-level folder.
- The path of every file that `files_of` lists, relative to the folder.
- The content of every such file that holds no NUL byte. The script reads the bytes
  and decodes them as UTF-8 with `errors="replace"`. So one bad byte does not switch
  the check off for that file.

A file with a NUL byte is not text for this check: a picture, an archive, a text in
UTF-16. Its content is skipped; its path is still checked. A file that cannot be
read makes the folder `failed`, as today (D78).

**A hit.** One character of the two groups in one place is enough. The folder gets
the new state `hidden`:

- A new folder is not moved in. It gets no record.
- An updated folder is not replaced. The library keeps the old folder and its old
  record.
- The temporary folder is deleted at the end, as today. Nothing of the hit stays on
  the disk.

The check runs in the plan, so a dry run reports the same folders.

**The library as it is.** An update does not scan it. It was measured clean on
2026-12-23, and the build checks it once more (see "The build's own check"). An
`unchanged` folder has the same bytes as its record. A folder without a record, or
one the owner edited, is the owner's: no update replaces it and no update checks it.

## The report

One more line, after the `failed` line, and only when a folder has a hit. A run
without a hit prints no such line, so no line reads as "the skills are safe".

    hidden characters, not taken: 1: some-skill (references/notes.md, U+E0049)

- Each folder is named with its first hit: the file's path inside the folder and
  the code point. A hit in a name gives `(name, U+E0049)`.
- A hidden character inside a printed name or path is written as `U+XXXX`, never
  as the character itself. The model that relays the report then gets no hidden text.
- At most 20 folders, then `and <N> more`, as in the other lines.

A second run on the same release prints `up to date` and does not name the folder
again. The next release is checked in full and names it again while the hit is
there. This is the same behavior as for `failed` folders (D173).

## What the owner does on a hit

Nothing is needed: the folder is simply not in the library, or it stays at its old
version. To judge the hit, the owner opens the named file in the collection on
GitHub. There is no flag that lets a named folder in.

To take such a folder anyway, the owner copies it into the library by hand. It then
has no record. So later updates treat it as his: they never replace it and never
check it.

## What changes in the files

- `skills/find-skill/skill_update.py`: one function that returns the first hit of a
  folder, or nothing; the state `hidden` in `planned()`; the report line; the module
  text at the top.
- `skills/find-skill/test_skill_update.py`: the cases of "Testing".
- `skills/find-skill/SKILL.md`: no change. It already says "Report its lines".

## The build's own check

Before the build item closes, the new function runs once over every top-level
folder of the real library, by a one-off command. The script gets no flag for it.
The result and the time go into this file. A hit is a finding for `## Discovered`.
This covers updates that ran between 2026-12-23 and the day the check is built.

Result, 2026-12-23: 0 hits in 2,575 top-level folders with 8,469 files, and no read
error. The run took 2.3 s; the files were already read that day.

## Token cost

- **Per session:** none. No text that a session loads changes.
- **Per `/find-skill` use:** none.
- **Per update:** nothing without a hit. With a hit, one report line of about 30
  tokens. The script calls no model.
- **Time per update:** the files of new and updated folders are read a second time.
  The whole library took 22 s when its files were read before, and 118 s in the
  first measurement. An update reads each file for the checksum first, so the second
  read should be near the lower number. The build's own check measures it.

## Testing

Unit tests on temporary folders, with the fake download, as in the existing tests.

- A new folder with a tag character in `SKILL.md` is `hidden`: not in the library,
  no record, named in the report with the file and the code point.
- A new folder with a text-direction control in a file one level deeper is `hidden`.
- An updated folder with a hit is `hidden`: the library's folder keeps its old
  content and its old record.
- A folder with a hit does not stop the others: a clean new folder in the same run
  is copied in.
- A dry run names the same folder and changes nothing.
- A file with a bad UTF-8 byte and a tag character is a hit.
- A file with a NUL byte and the bytes of such a character is no hit.
- A hidden character in a file's name is a hit. The report line holds `U+` and the
  code point, and no character of the two groups.
- A hidden character in the top-level folder's name is a hit, printed the same way.
- An `edited` folder and an `unchanged` folder are not checked: a hit in the
  library's own edited folder does not change its state.
- A clean run prints no `hidden characters` line.
- Every character range has one case at its first and its last code point, and one
  neighbor code point outside the range is no hit (U+2029, U+202F, U+2065, U+206A).

## What is lost

The check finds one narrow kind of attack. These are not caught:

- A harmful instruction in plain, visible text.
- A harmful script inside a skill folder.
- Hidden text in other forms: zero-width characters, HTML comments, a text file
  with a NUL byte, such as UTF-16.

So a skill from the library stays untrusted text. The owner still reads a skill
before he trusts it in a project.

## Not picked

- **Nothing changes.** A hidden instruction could arrive with any of the frequent
  releases, and nobody would see it.
- **A list of phrases like "ignore previous instructions".** 16 skills match today,
  ordinary security skills among them. A reworded attack passes.
- **A model reads every skill.** Refused on token cost: an estimated 5 million
  tokens for one pass over the 2,568 skills, at about 2,000 tokens per `SKILL.md`,
  before the other files of a folder. It would also start paid work inside an
  update (D77).
- **A check only when a skill is copied into a project.** `/find-skill` also uses a
  skill straight from the library, with no copy.
- **A scan of the whole library on every update.** A second read of folders whose
  bytes did not change.
- **Only files that are valid UTF-8.** The first draft. One bad byte would switch
  the check off for a file (the review's objection 1).
- **Zero-width characters (U+200B–200D, U+FEFF) in the list.** Ordinary texts hold
  them, in emoji and at the start of a file. They were not measured.
- **A flag that lets a named folder in.** No seen case needs it: 0 hits today.

## Risks

- **A false sense of safety.** The check can read as "the skills are safe". "What
  is lost" says they are not, and a clean run prints no line. Checked against the
  measurement: the 16 phrase hits pass this check.
- **An honest skill is held back.** The flags of England, Scotland and Wales are
  emoji built from tag characters. Text copied from a Windows dialog can hold
  U+202A. A skill about right-to-left text can hold a text-direction control. One
  such character holds back its whole top-level folder, a group folder too, at every
  release. Today 0 of 8,402 text files hold one. The report names the file, and the
  owner can copy the folder by hand.
- **An attacker changes the form.** Zero-width characters or a NUL byte pass. The
  check costs almost nothing, so it is still worth having.
