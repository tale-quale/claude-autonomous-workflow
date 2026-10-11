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

- [ ] **[phase 6]** Chrome reads the App Store reviews when the feed gives none.
  Design: `docs/epics/genre-research.md`, "One store is enough; Chrome reads the
  reviews when the feed gives none"; D91 and D92 in `docs/epics/decision-log.md`.
  Before the tagging item. The test set is the 7 apps of the first real run:
  `1482155847,553834731,1176027022,6449094229,1105855019,1195621598,1546690510`.
  1. The `run` report prints failed sources of one kind and one reason once, with the
     number of apps. `facts.json` keeps every one, and holds each app's number of
     reviews per source: feed, web, Google Play.
  2. "A failed feed, or no written reviews" as the design defines it: the saved App
     Store page decides.
  3. **Measure before step 4.** `pip install selenium`. With a script that is not
     committed, open the "all reviews" page of each of the 7 apps in Chrome, without
     a window and with a new empty profile, and scroll. Write under a new "Measured"
     heading of that section, per app: the number of reviews, the seconds, and
     whether every review has 1–5 stars, a date that reads as a date, and text.
     **It passes** when each of the 6 apps with more than 100,000 ratings gives at
     least 100 such reviews in at most 60 seconds. If it does not pass: build
     nothing of steps 4–6, do not tick, report the numbers and wait for the owner —
     D91 and D92 open again.
  4. The fallback in `run`, steps 2–7 of "The browser fallback for App Store
     reviews". One function runs the browser and returns the page; one function
     reads the reviews from a page.
  5. `skills/genre-research/testdata/`: one page saved in the measurement, cut down
     to a few reviews, without author names.
  6. Tests, no Chrome and no network: the reading of the saved page; the fallback
     starts only for a failed feed; an app with no written reviews starts nothing
     and is no failed source; no Selenium is a failed source with the install
     command, and the run goes on; the limit per app keeps what was read; the limit
     per run leaves the other apps as failed sources; a second `run` asks neither
     the feed nor Chrome again; failed sources of one kind are printed once.
  7. Bring "Built 2026-10-10" of the design and the script's first comment up to
     date: standard library only, and Selenium for the fallback alone.
  **Done when:** the tests pass; one real `run` on the test set gives App Store
  reviews for every app that has written reviews, from the feed or from Chrome, and
  the report says from which; a second `run` makes 0 requests and starts no Chrome.
  If the feed answers again by then, check the fallback once on a new work folder
  where one app's two first feed pages are replaced by an answer with no reviews.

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
     `facts.json` (D92).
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
  item, report that it waits for the key. Expected cost: about $0.10 on OpenRouter and
  about 43,000 tokens of new reading.
  1. In a new scratch folder with `git init`, follow the skill for
     `https://apps.apple.com/us/app/royal-match/id1482155847` with the phrase
     "match 3". Take the proposed set as it is; this is a test.
  2. Hand check: read 50 tagged reviews of the run, 5 from each of 10 apps, with
     their tags. Count the reviews with a wrong tag.
  3. Write into the design, under a new "Measured" heading: the cost, the time of
     `run`, the `digest:` line, the failed sources, the untagged reviews and the
     result of the hand check.
  4. `CHANGELOG.md` entry; `PLAN.md` status of phase 6.
  **Done when:** the run wrote a research epic with all 15 sections in the scratch
  folder and showed a `CLAUDE.md` block of at most 12 lines; the `digest:` line gives
  fewer than 50,000 tokens in all; at least 45 of the 50 reviews have no wrong tag.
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
