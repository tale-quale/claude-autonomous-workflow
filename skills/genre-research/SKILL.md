---
name: genre-research
description: Use when the user types /genre-research <store links>. Studies about 20 apps of one mobile genre in the App Store and Google Play, and writes what players love, hate and pay for into the project.
disable-model-invocation: true
---

# Genre research

A script and a low-cost model read the reviews. You read only the digest and the pictures. Never read a raw review file, or any other file of the work folder. Start no subagent.

Input: 1–3 links to App Store or Google Play app pages. With no link, ask for one and stop.

## The run

1. **Find.** Choose 2–3 search phrases for the sub-genre, such as "merge story"; a store category is too broad. Run:

   `python "$HOME/.claude/skills/genre-research/genre_research.py" find <link>... --term "<phrase>"... [--country us]`

   It prints the work folder and at most 30 app lines. `yes` marks the proposed set of up to 20 apps.
2. **The owner confirms the list.** Show the lines as they are, and stop. The owner removes or adds apps. Nothing paid has run yet.
3. **Fetch, tag, count.** Run, with the shell tool's time limit set to 10 minutes:

   `python "$HOME/.claude/skills/genre-research/genre_research.py" run "<work folder>" --apps <id>,<id>... [--add <link>...]`

   `--apps` holds the ids of the confirmed apps; `--add` names an app that the list does not hold. When the time limit ends the run, run the same command again: it keeps what is done. When it prints "The research stopped", pass the reason on and stop. Never read the reviews yourself instead.
4. **Read once.** In one message, read `digest.md` of the work folder and every picture that its last section names; their paths start at the work folder. Read nothing else there.
5. **Write** the outputs below.

## The research epic

`docs/epics/genre-research.md` of the project; a new run replaces it. Plain simple English, at most about 250 lines. It opens with the date, the country, the app list with marks, the failed sources, the number of untagged reviews, and the limits: no real income numbers, one country, a biased sample of reviews. Then these sections, in this order:

1. **Who plays** — what players say about themselves, when and where they play.
2. **What attracts** — first-impression praise; what screenshots, icons and trailers promise.
3. **Why players stay** — praise from long-time players.
4. **Why players leave** — quit reasons: ads, paywalls, hard levels, bugs, lost progress.
5. **Winners against losers** — the themes and facts with the biggest gap.
6. **Money** — the pay model, the price points, the purchases players call fair or greedy.
7. **Visuals** — the styles of the best apps: art style, colours, characters, captions, how much interface the screenshots show, what trailers show. Each finding says how many of the top-income apps show it; then winners against losers.
8. **Promise against reality** — "the game is not like the ad".
9. **Unmet wishes** — "I wish it had…": the gaps a new product can fill.
10. **Sharing** — what makes a player recommend the app; social features asked for.
11. **Must-haves** — what every winner has.
12. **Can a small team compete** — who makes the winners, how old they are, whether a young app entered the chart.
13. **Quality bar** — crashes, size, loading, battery.
14. **Store words** — words in the winners' titles and subtitles.
15. **Red flags** — e.g. two publishers hold the whole chart.

Every claim names its evidence: a share, or a quote with its app. A claim that rests on a `weak` group says so.

## The other outputs

- **`CLAUDE.md` of the project:** one block under `## Genre rules`, at most 12 lines: the player in 1–2 lines, 5–8 rules, a pointer to the epic. A new run replaces the block.
- **`TODO.md ## Discovered`:** one entry per finding that contradicts a design in the project's `docs/epics/` or `PLAN.md`: the fact, with its phase. Never a rule, and change nothing for it.

**A manual run:** write the epic, show the `CLAUDE.md` block, and stop. On the owner's yes, or with his changes, write the block and commit the epic, `CLAUDE.md` and `TODO.md` in one commit, without push.

**Inside `/brainstorming`:** write the epic at once. Do not stop for the block and do not commit: the block joins the step 3 message, and step 4 writes and commits it with the rest.
