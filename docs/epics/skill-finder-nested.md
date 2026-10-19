# Skills one folder deeper

Part of the skill finder: `docs/epics/skill-finder.md`. Decisions: D106–D109.

## Problem

`skill_index.py` lists only folders that hold a `SKILL.md` directly. A skill one
folder deeper is never found by a search. On 2026-10-18 the library held 104 such
skills in 11 group folders (the `## Discovered` entry counted 20, before the update of
2026-10-08).

- 8 groups are **routers**: the group folder has its own `SKILL.md`, and its text
  sends the agent to a sub-skill, e.g. `game-development` → `game-development/2d-games`.
  91 sub-skills. A search finds the router, but its description does not name the
  sub-skills: `super-code` holds 16 language skills and its description names no
  language.
- 3 groups have **no main skill**: `libreoffice`, `security`, `sendblue`. 13 skills.
  A search never finds any of them. These 3 group folders hold nothing but their
  sub-skill folders.

Facts of 2026-10-18: every sub-skill's `name:` equals its folder name; no sub-skill's
folder name equals a top-level folder of the library; no sub-skill's `SKILL.md` links
to `../`.

## What changes

1. **A router's sub-skills fold into the router (D106).** Each sub-skill's folder
   name and description become search words of the router. A sub-skill gets no line of
   its own and no keywords. A copy takes the whole router folder, as today, so the
   sub-skills come along.
2. **A sub-skill of a group without a main skill gets its own line (D106).** Its name
   is `<group>/<sub>`, e.g. `libreoffice/calc`, always with `/`, also on Windows. It is
   a skill like any other: it gets keywords from the keyword run, and the search prints
   it.
3. **Only one level deeper (D106).** A `SKILL.md` two folders deep is not read. Today
   these are only the 9 claude.ai skills in `synced/`, which every session already
   loads.
4. **A copied `<group>/<sub>` skill goes to `.claude/skills/<sub>/` (D107).** Claude
   Code lists a project skill only from a folder directly in `.claude/skills/`
   (assumed, not tested here). The folder name then equals the skill's `name:`.
5. **A router's result line names the sub-skills that matched (D108),** so the agent
   sees why the router is in the list.

## The list file

- A top-level skill keeps its line: `<name>: <description> (<keywords>)`.
- A router's line is followed by one line per sub-skill, sorted by folder name: two
  spaces, then `<sub folder name>: <description>`. The description is joined to one
  line, as for any skill; a sub-skill without one gets an empty description. No
  keyword group: the whole text after `: ` is the description, also when it ends with
  a parenthesis.
- A `<group>/<sub>` skill has a normal line, sorted with the others by its full name.
- When the list is read back, a line that starts with two spaces belongs to the skill
  line above it. Such a line with no skill line above it is skipped.
- **Fingerprint.** It covers every `SKILL.md` the list uses: the top-level skills,
  the `<group>/<sub>` skills and the routers' sub-skills, each by its name
  (`<group>/<sub>` for the last two), size and change time — the same fields as today
  (`st_size`, `st_mtime_ns`). A change to any of them rebuilds the list.
- `LINE_FORMAT` stays as it is. In a library with nested skills the fingerprint
  changes anyway, so the first search after the build rebuilds the list once; a
  library without them gives the same file as before.
- **Keywords are kept by the skill's own description.** A skill whose name and own
  description are unchanged keeps its keywords, as today. A router's sub-skills are not
  part of its description: editing, adding or removing a sub-skill never drops the
  router's keywords.

## The search

- The rules stay as they are. Words split as today: a run of letters, digits and `_`,
  so `-` and `/` split a name. `aws-iam-best-practices` gives 4 words.
- Points per query word, as today: 3 when a word of the name starts with it, 2 for the
  keywords, 1 for the description. Each place counts once per query word, however many
  of its words match, so a query word gives at most 6 points.
- For a router, the keyword place also holds its sub-skills' folder names, and the
  description place also holds its sub-skills' descriptions. A query word found in the
  router's keywords and in a sub-skill's folder name gives 2 points, not 4.
- For `<group>/<sub>`, the name place holds the group's words and the sub's words.
  `sendblue/sendblue-api` and the query word `sendblue` give 3 points.
- A result line shows the skill's own description. The 300-character rule looks at
  that description only.
- **Matched sub-skills (D108).** A router's result line ends with
  ` [sub-skills: <a>, <b>, <c>]`: at most 3 of its sub-skills that a query word matches,
  by the same rule, in the folder name or the description. Order: more different query
  words matched first; then the score, 2 per query word in the folder name and 1 in the
  description; then the folder name. No part when no sub-skill matched. A line that is
  only the name, by the 300-character rule, gets the part too. Example:
  `super-code: Standing house style … [sub-skills: elixir]`.
- The last line counts skills without keywords. It counts `<group>/<sub>` skills; a
  router's sub-skills are not skills of the list and are not counted.

## The keyword run

Unchanged. It fills every skill without keywords, so after the build also the 13
`<group>/<sub>` skills: 1 Sonnet call, about 8,000 tokens (an estimate from the run of
2026-10-09, `skill-finder.md`: small calls cost about $0.06, batches of 100 cost
24,000–30,000 tokens). A router's prompt line holds only its own description. The
owner starts the run (D20, D77). `parse_answer` names an unknown name that holds a `/`
too.

## After a match

The agent reads `~/.claude/skills-archive/<name>/SKILL.md`, as today; this works for
`<group>/<sub>`. In `skills/find-skill/SKILL.md`, the copy sentence gets: for a name
with a `/`, the folder is `.claude/skills/<last part>/`, e.g. `libreoffice/calc` →
`.claude/skills/calc/`. Nothing else in the skill text changes.

## Not changed

- `skill_update.py`: its unit stays the top-level folder (D82).
- No guard against a copy whose short name a project already uses, e.g. `go`.
- No check that a sub-skill's `name:` equals its folder name; top-level copies have
  none either.

## Testing

Unit tests in `skills/find-skill/test_skill_index.py`, on a temporary library. No test
calls a model.

- A group without its own `SKILL.md`: each sub-folder with a `SKILL.md` is listed as
  `<group>/<sub>`, with exactly that string; a sub-folder without one and loose files
  are skipped.
- A router: listed once, under its own name; its sub-skills are no entries; their
  names and descriptions are written to the list file and read back.
- A sub-skill line: an empty description, and a description that ends with a
  parenthesis, are read back unchanged. An indented first line is skipped.
- A `SKILL.md` two folders deep, under a router and under a group, is not read.
- Editing a router's sub-skill rebuilds the list and the router keeps its keywords;
  editing a `<group>/<sub>` skill rebuilds the list.
- The first build after the change, on a list file with keywords, keeps the keywords
  of unchanged skills, routers included.
- A query word found only in a sub-skill's folder name finds the router with 2 points;
  one found only in a sub-skill's description, with 1 point; one found in the router's
  keywords and in a sub-skill's folder name, with 2 points.
- `<group>/<sub>` is found by its group word and by its sub word; a hyphenated part
  splits into words.
- Matched sub-skills: at most 3, in the order above; no part when only the router's
  own text matched; the part also on a line that is only the name.
- A keyword answer line for `<group>/<sub>` is accepted; an unknown name with a `/` is
  named. A router's prompt line holds only its own description.
- The last line counts `<group>/<sub>` skills, not a router's sub-skills.

**On the real library**, searches only, no keyword run. First, before any change, one
search notes the count of the last line; no last line counts as 0. After the build:

- `search libreoffice calc spreadsheet ods` lists `libreoffice/calc` first.
- `search glassmorphism frosted glass ui` lists `design-it` among the first 3, with
  `glassmorphism` in its sub-skill part.
- `search imessage sms texting api` lists `sendblue/sendblue-api`.
- `search mobile game development unity` lists `game-development` and no
  `game-development/...` line.
- The count of the last line is 13 higher than before.

A failed check stops the item with the search output; the checks do not change.

## Measured 2026-10-18 — every sub-skill on its own line

A temporary copy of the library, today's keywords, every sub-skill as `<group>/<sub>`,
6 searches. The right sub-skill came first in 4 (`libreoffice/calc`,
`design-it/glassmorphism`, two `sendblue` skills), 5th in one (`security/aws-iam-
best-practices`), and was missing in "rust idiomatic code style" (8 skills with
keywords ranked above `super-code/rust`). One group took 4 of 8 places twice:
`game-development` in "mobile game development unity" and `libreoffice` in
"libreoffice calc spreadsheet ods". `mobile-developer` and `flutter-expert` dropped
out.

## Measured 2026-10-19 — sub-skills folded into the router

The real library, read only, with the fold of D106, without D108's part.

- **11 searches.** `design-it` moved from 3rd to 2nd in "glassmorphism" and in
  "glassmorphism frosted glass ui"; `game-development` from 2nd to 1st in "mobile game
  development unity". The three groups without a main skill gave the same places as on
  2026-10-18. "react dashboard components", "python data pipeline", "rest api design",
  "kotlin coroutines android" and "rust idiomatic code style" did not change;
  `super-code` was 1st in the last before and after.
- **50 broad searches** — design, code, system design, games, office, messaging. The
  order changed in 12; a router entered the 8 in 10. `design-it` entered 6 of 15
  design searches, `super-code` 2 ("elixir phoenix liveview", "dart flutter widgets"),
  `game-development` 2 ("pixel art sprites", "multiplayer netcode"). In each a
  sub-skill fits the search, e.g. `dark-mode` for "dark theme toggle css". Dropped out,
  among others: `tailwind-patterns`, `theme-factory`, `brand-guidelines-anthropic`,
  `screenshots`, `algolia-search`.

## Ruled out

- Every sub-skill on its own line: one group took 4 of 8 places in 2 of 6 searches,
  and the keyword run would get 104 skills, 2 calls and about 35,000–45,000 tokens (an
  estimate). The owner first picked it, then chose the fold.
- Model keywords for the routers' sub-skills: a keyword run for 91 skills, while their
  folder names and descriptions already hold the words a search needs.
- Lines only for the 13 skills, routers unchanged: a router's description does not
  name its sub-skills.
- Copying the whole folder of a group without a main skill: Claude Code would list
  nothing from it.
- Any depth: only `synced/` lies deeper, and every session already loads it.
- A router's line without its matched sub-skills: the agent cannot see why the router
  is listed, e.g. `super-code` for "elixir phoenix liveview".

## Risks

1. A router takes a place in more searches: in 10 of 50 broad searches, 6 of them
   `design-it` in design searches. A sub-skill fitted each time, but a direct skill
   such as `theme-factory` lost its place.
2. A group without a main skill fills its own search: 4 of 8 places in "libreoffice
   calc spreadsheet ods". Only these 3 groups, 13 skills, can do this.
3. A router gains only a sub-skill's name and one-line description. "kotlin coroutines
   android" does not list `super-code`; better Kotlin skills fill the list.
