# TODO

## Now

- [ ] **[phase 6]** `genre_research.py` finds the apps of a genre and fetches their
  store data; no model yet. Design: `docs/epics/genre-research.md`; D85, D86 and D88 in
  `docs/epics/decision-log.md`.
  1. `skills/genre-research/genre_research.py`, Python standard library only, with
     the commands `find` and `run` as "One run", steps 1 and 3, define them. In this
     item `run` does the **Fetch** and **Reviews** parts and stops before any model
     call, with the line that names the number of reviews and the expected cost.
  2. The sources and their addresses are the ones under "Facts measured 2026-10-10".
     Winner and loser marks, the proposed set and the review mix are the ones of
     "One run". Work data goes to `~/.claude/genre-research/<project folder>-<date>-<time>/`;
     a `--work` option names another folder, for the tests.
  3. `skills/genre-research/testdata/`: one saved answer of each source, cut down to
     a few apps and reviews. Fetch them once from the test app of the design.
  4. `skills/genre-research/test_genre_research.py`: the cases of "Testing" that need
     no model, and the cases of "Error handling" for a failed source and a wrong
     link. Tests on temporary folders, never the network.
  **Done when:** the tests pass; `find https://apps.apple.com/us/app/royal-match/id1482155847 --term "match 3"`
  on the real stores prints 15–20 candidate lines with a proposed set that holds
  winners and losers; `run` on that set fetches the data of every app and prints the
  number of reviews, and a second `run` fetches nothing again.
  **Status 2026-10-10:** steps 1–4 are built, 31 tests pass, the real `find` and both
  `run`s behave as asked; not committed. Not ticked: Apple's review feed gave no
  reviews from 21:22 on, so the real `run` fetched Google Play reviews only. It waits
  for the real `run` of the next item; tick both then. Pairing is decided: D91. Facts:
  `docs/epics/genre-research.md`, "Built 2026-10-10".

- [ ] **[phase 6]** The App Store site's review address gives the reviews when the
  feed gives none. Design: `docs/epics/genre-research.md`, "One store is enough; the
  site's review address when the feed gives none"; D91 and D93 in
  `docs/epics/decision-log.md`. Before the tagging item. It replaces the Chrome item
  of D92: Chrome read 10 reviews per app, so its measurement did not pass. The test
  set is the 7 apps of the first real run:
  `1482155847,553834731,1176027022,6449094229,1105855019,1195621598,1546690510`.
  **Built 2026-10-10, not committed, 33 tests pass:** the `run` report names failed
  sources of one kind and one reason once, in the order of the apps; `facts.json`
  holds every failed source and each app's `reviews_by_source`; the saved App Store
  page decides between a failed feed and no written reviews.
  1. In `run`, steps 2–8 of "The site's review address (D93)". One function reads
     the reviews of one answer. One function waits, and the tests replace it.
  2. The `run` line of reviews names the sources, as step 9 there gives it.
  3. `skills/genre-research/testdata/`: one saved answer of the address, cut down to
     a few reviews, without author names.
  4. Tests, no network and no real waiting: the reading of the saved answer and the
     800-character cut; the address is asked only for a feed order that failed, and
     gives at most 100 most recent and 50 most helpful; an app with no written
     reviews asks nothing and is no failed source; a review that both sources give
     is counted once; an answer "capacity exceeded" is asked again and then read;
     after 3 such answers the address is asked no more in that run, what was read is
     kept, and the missing orders are failed sources printed once; a second `run`
     asks neither the feed nor the address again; the line of reviews names the
     sources.
  5. Uninstall what the measurement installed:
     `python -m pip uninstall -y selenium trio trio-websocket outcome sniffio sortedcontainers h11 wsproto websocket-client pysocks certifi urllib3 typing_extensions`,
     and delete the folder `~/.cache/selenium`.
  6. Bring "Built 2026-10-10" of the design and the script's first comment up to
     date.
  **Done when:** the tests pass; one real `run` on the test set, in the work folder
  of the first real run, gives App Store reviews for each of the 7 apps, from the
  feed or from the web, and the report says from which; a second `run` makes 0
  requests. If the feed answers again by then, check once on a copy of that work
  folder where one app's two first feed pages are replaced by an answer with no
  reviews. If the address gives fewer than 100 reviews for one of the 6 big apps, do
  not tick: report the numbers and wait for the owner.

- [ ] **[phase 6]** `find` proposes 20 apps: 10 top-income apps, every loser the store
  shows, and the keyword search for the rest. Design: `docs/epics/genre-research.md`,
  "The set of 20: top-income apps, every loser the store shows, the search for the
  rest"; D94 in `docs/epics/decision-log.md`. After the review-address item, before
  the tagging item. It changes what the first item built in `find`.
  1. The search asks 200 results a phrase.
  2. The marks of "The marks and the set (D94)": the loser, the winner of both kinds;
     the rule of the 5 most rated apps goes.
  3. `find` reads the App Store page of each loser, at most 20, those with the most
     ratings first. A loser whose page shows no review is left out. A page that
     cannot be read is a failed source, and that loser stays in.
  4. The proposed set and the list of at most 30 lines, as that section orders them.
     A search winner's line shows `search #N`.
  5. Tests on the fake stores, no network: a loser by score and age, whatever its
     number of ratings; an app with no rating is no loser; an app of 91 days is no
     loser; a loser with no written reviews is left out; the set holds the link, 10
     chart winners, the losers and the search winners in the store's order; too many
     losers leave the 10 chart winners in; a narrow genre gives a smaller set; at
     most 30 lines; `apps.json` holds the shown apps. The old tests of the marks and
     the set are rewritten to the new rules, not removed.
  6. Bring "Built 2026-10-10" of the design, its status line in "The set of 20" and
     the script's first comment up to date.
  **Done when:** the tests pass; a real
  `find https://apps.apple.com/us/app/royal-match/id1482155847 --term "match 3" --term "match 3 puzzle" --term "match 3 story"`
  prints at most 30 lines with a set of 20 apps: the link, 10 apps with a top-income
  place, at least one loser with a score under 4.0, and winners marked `search #N`.
  If the real `find` shows no loser with written reviews, do not tick: report the
  numbers and wait for the owner.

- [ ] **[phase 6]** `genre_research.py` tags the reviews with a low-cost model, counts
  them and writes the digest. Design: `docs/epics/genre-research.md`; D85 and D90 in
  `docs/epics/decision-log.md`.
  1. `run` goes on after the fetch: **Themes**, **Tags**, **Counts** and **Digest** as
     "One run", step 3, defines them. The model is `anthropic/claude-haiku-5.5` on
     `https://openrouter.ai/api/v1/chat/completions`, one constant; the key is the
     user variable `OPENROUTER_API_KEY`. One function makes the model call and
     returns the answer, the tokens and the cost.
  2. Every finished batch is saved, so a second `run` calls the model only for what
     is missing.
  3. The last lines of `run` are the ones "One run" names, with the real cost and
     `digest: N chars (~T tokens), M pictures (~P tokens)`.
  4. Tests: the remaining cases of "Testing" and "Error handling". The tests replace
     the model function; no real model, no network.
  5. The app table of the digest shows each app's number of reviews per source, from
     `facts.json` (D93).
  6. The digest holds the table "Losers against winners' low-star reviews", as "Two
     measurements in the first real run (D96)" defines it, with a test for the
     shares, the order and the `weak` mark.
  **Done when:** the tests pass, and no test reads `OPENROUTER_API_KEY`.

- [ ] **[phase 6]** The skill text, its link, and the paragraph in `/brainstorming`.
  Design: `docs/epics/genre-research.md`, "The outputs" and "The skill and its cost";
  D87 and D89 in `docs/epics/decision-log.md`.
  1. `skills/genre-research/SKILL.md`, at most 60 lines, with
     `disable-model-invocation: true`: the five steps of "One run" with the two
     commands by their full path, the 10-minute time limit for `run`, the stop for
     the list of apps, the one message that reads the digest and all pictures, the
     15 sections of "What the research answers", and the outputs for a manual run and
     for a run inside `/brainstorming`. It says: never read a raw review file, start
     no subagent.
  2. Add the paragraph of "Inside `/brainstorming`" at the end of step 1 of
     `skills/brainstorming/SKILL.md`, word for word. Nothing else in that file
     changes (`git diff`).
  3. `genre-research` joins the skills in `link.ps1`, `test_link.py` and `README.md`.
     Run `.\link.ps1`.
  4. Headless checks, 3 runs, from a new empty scratch folder: `claude -p "Reply OK"
     --output-format json` before step 3 and after it; a session that prints its
     skill list; `claude -p "/genre-research"`.
  **Done when:** `test_link.py` passes; the start tokens after the link are at most 20
  above the tokens before it; the model's skill list does not hold `genre-research`;
  `/genre-research` with no link asks for one. If the list holds the skill, do not
  tick this item: report it and wait for the owner.

- [ ] **[phase 6]** One real run, measured. Design: `docs/epics/genre-research.md`,
  "Testing"; D85 in `docs/epics/decision-log.md`. After the three items above. It
  needs the user variable `OPENROUTER_API_KEY`: without the key, do not tick this
  item, report that it waits for the key. Expected cost: about $0.16 on OpenRouter and
  about 53,000–65,000 tokens of new reading (D95).
  1. In a new scratch folder with `git init`, follow the skill for
     `https://apps.apple.com/us/app/royal-match/id1482155847` with the phrases
     "match 3", "match 3 puzzle" and "match 3 story". Take the proposed set of 20 as
     it is; this is a test.
  2. Hand check: read 50 tagged reviews of the run, 5 from each of 10 apps, with
     their tags. Count the reviews with a wrong tag.
  3. Write into the design, under a new "Measured" heading: the cost, the time of
     `run`, the `digest:` line, the failed sources, the untagged reviews and the
     result of the hand check.
  4. The two measurements of D96. In the research epic, mark each finding of "What
     attracts" and "Visuals" as `pictures only` or `also in the text`. Under
     "Measured" write: the table "Losers against winners' low-star reviews" with the
     number of reviews on each side and whether it is `weak`; the picture tokens of
     the `digest:` line; the number of findings of each kind. The final report shows
     both results to the owner in a few lines. His decision on them is not part of
     this item.
  5. `CHANGELOG.md` entry; `PLAN.md` status of phase 6.
  **Done when:** the run wrote a research epic with all 15 sections in the scratch
  folder and showed a `CLAUDE.md` block of at most 12 lines; the `digest:` line gives
  fewer than 100,000 tokens in all; both measurements of D96 are written down; at least 45 of the 50 reviews have no wrong tag.
  If a number fails, do not tick this item: report the numbers and wait for the
  owner.

## Discovered

- [phase 1] [owner] `skill_index.py` lists only folders that hold a `SKILL.md` directly, so a
  skill one level deeper is never found by a search — skill_index.py:67. In the
  library 20 `SKILL.md` files sit deeper: 10 in `game-development/`, 5 in
  `libreoffice/`, 4 in `security/`, 1 in `app-builder/`. The collection's release
  v19.1.0 holds 105 such files. Measured 2026-10-08.
- [phase 5] [owner] After a run with `failed` folders, `UPSTREAM.json` holds the new release,
  so the next run prints `up to date` and does not try those folders again before
  the collection's next release — skill_update.py, `update()`. Read from the code
  2026-10-08; not yet seen on the real library.
- [phase 1] `move_done.py` moved the last item of `## Now` and took the blank line
  before `## Discovered` with it: the heading then followed the text of the item above directly.
  Seen in this repo on 2026-10-09, in the run that moved the D82 item (commit
  33d21b1). The next run moved the last open item, and the blank line was there again.
