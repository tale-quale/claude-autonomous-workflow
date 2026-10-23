---
name: find-skill
description: Use when the user types /find-skill <topic>. Searches the owner's skill library (~/.claude/skills-archive/, not listed in this session) for a fitting skill, uses it now, and offers to copy it into the project.
---

# Find a library skill

A script searches. Never read the library or its list file yourself. Start no subagent.

## The search

1. Split the need into 1–5 topics, e.g. "Telegram bot", "Postgres". A `/find-skill` topic is usually one topic.
2. For each topic, run one search with 3–8 words: the topic's own words plus other words for the same thing.

   `python "<this skill's base directory>/skill_index.py" search <word>...`

   Give the full path. It prints at most 8 skills, best first, or `none`.
3. Leave out skills this session already lists. Choose at most 3 per topic, or none.

If the script says the library is missing, say so in one line and go on without a skill.

## The keywords

A last line `<N> skills have no keywords yet: /find-skill --keywords` is for the owner: pass it on, never act on it. Only for `/find-skill --keywords`, or when the owner asks, run `python "<this skill's base directory>/skill_index.py" keywords`. Report its last lines.

## The update

Only for `/find-skill --update`, or when the owner asks, run `python "<this skill's base directory>/skill_update.py"`. It downloads the newest release of the collection into the library. Report its lines. Never start the keyword run after it.

## After a match

Read the chosen skill's `SKILL.md` in `~/.claude/skills-archive/<name>/` and follow it now. Then:

- **Normal session:** ask once: "Copy `<name>` into this project?" On yes, copy the whole folder to `.claude/skills/<name>/`, for a name with a `/` to `.claude/skills/<last part>/` (`libreoffice/calc` → `.claude/skills/calc/`), and record the choice in `docs/epics/decision-log.md` if the project has one. Don't commit.
- **`/brainstorming`:** the copy becomes a `## Now` item, as in "Choosing project skills".
- **`/goal`:** don't ask. Append to `## Discovered`: "used library skill `<name>` for `<task>`; the project does not have it."
