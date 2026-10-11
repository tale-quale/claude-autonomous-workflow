# Genre research for mobile projects

Status: confirmed by the owner 2026-10-10. Decisions:
[decision-log.md](decision-log.md), D85–D98. Steps: `TODO.md ## Now`.

## Problem

A mobile game or app is designed from the owner's idea alone. Nothing tells the
project what players of that genre love, hate and pay for. The stores hold that
knowledge in public: store pages, pictures, trailers and, above all, reviews. It is far
too much text for a Claude session to read at a fair price.

No library skill does this. The nearest, `app-store-optimization`, is about store
listing text.

## What changes

The owner types `/genre-research <store links>` with 1–3 links to App Store or Google
Play pages. One run studies about 20 apps of that genre and writes, in the project it
runs in:

- `docs/epics/genre-research.md` — the facts, with evidence;
- one block of at most 12 lines in the project's `CLAUDE.md` — who the player is and
  5–8 rules;
- one `## Discovered` entry per finding that contradicts a design the project has.

A script and a low-cost model do the heavy reading. Claude reads counts, quotes and
small pictures only (D85).

## One run

1. **Find.** `genre_research.py find <link>... [--term "<phrase>"]... [--country us]`.
   Claude adds 2–3 search phrases for the sub-genre, such as "merge story"; the store
   categories are too broad ("Puzzle" holds match-3, merge and word games). The script:
   - reads each link's app in both stores; an app found in one store only stays in;
   - collects candidates: the "similar apps" of each link's App Store page, the store
     search results for each phrase, 200 a phrase, and Apple's top-income and top-free
     charts of the link's genre;
   - marks each candidate and proposes a set of up to 20 apps, as "The set of 20"
     below defines it (D94, D97). An app with no mark is left out;
   - prints one line per app, at most 30 lines: name, score, number of ratings, chart
     place or search place, release year, mark, and whether it is in the proposed set.
     It writes `apps.json` into a new work folder and prints the folder's path.
2. **The owner confirms the list** (D86). Claude shows the lines and stops. The owner
   removes or adds apps. Nothing paid has run yet.
3. **Fetch, tag, count.** `genre_research.py run <work folder> --apps <ids>
   [--add <link>...]`, with the shell tool's time limit set to 10 minutes. The script
   keeps what it fetched and every finished batch, so a second `run` continues.
   - **Fetch**, per app: store text, price, in-app purchase names and prices, release
     and last-update dates, size, age rating, the developer and how many apps it has,
     installs (Google Play); the icon and the first 5 screenshots in the small size;
     the 4 trailer frames (D88); the reviews.
   - **Reviews**, about 250 per app: App Store 100 most recent and 50 most helpful;
     Google Play 50 most relevant and 50 newest. Each review keeps its app, store,
     stars, date and thumbs-up count (D85). A review longer than 800 characters is cut
     there before a model sees it.
   - Before any model call the script prints the number of reviews and the expected
     cost.
   - **Themes.** One call reads a sample of 300 reviews, the same number from each
     app, half with 3 stars or fewer. It returns up to 20 short theme names for this
     genre (D98; before, 30). Ten themes are always in the list: ads, prices and purchases, difficulty,
     bugs and crashes, lost progress, art and visuals, story and characters, social
     features, updates and new content, "not like the ad".
   - **Tags.** Batches of 50 reviews, one app per batch, up to 4 calls at once. For
     each review the model returns: liked themes, disliked themes, whether the player
     quit, a wish in a few words, whether the player recommends or shares, and what
     players say about themselves. A batch whose answer cannot be read is tried once
     more; after that its reviews count as untagged, and the report says how many.
   - **Counts.** Per app, per star group (1–2, 3, 4–5) and for winners against
     losers, as shares, not raw numbers. A group with fewer than 20 reviews is marked
     `weak`.
   - **Digest.** One text file, `digest.md`, of at most 40,000 characters: the app
     table; the facts of each group; the themes with the biggest gap between winners
     and losers first; each app's top 5 likes and dislikes; up to 3 quotes per leading
     theme and group, each at most 200 characters, with app and stars; up to 40
     wishes; up to 40 things players say about themselves; title, subtitle and the
     first 400 characters of each store text; the path of every picture.
   - The last lines name the digest, the real cost, the sources that failed, and the
     size of what Claude will read: `digest: N chars (~T tokens), M pictures (~P
     tokens)`.
4. **Read once.** Claude reads `digest.md` and all pictures in one message. It reads
   no raw review file.
5. **Write** the outputs (below).

## What the research answers

The sections of the research epic, in this order:

1. **Who plays** — what players say about themselves, when and where they play.
2. **What attracts** — first-impression praise; what screenshots, icons and trailers
   promise.
3. **Why players stay** — praise from long-time players.
4. **Why players leave** — quit reasons: ads, paywalls, hard levels, bugs, lost
   progress.
5. **Winners against losers** — the themes and facts with the biggest gap.
6. **Money** — the pay model, the price points, the purchases players call fair or
   greedy.
7. **Visuals** — the visual styles and approaches of the best apps: art style,
   colours, characters, captions, how much interface the screenshots show, what
   trailers show. Each finding says how many of the top-income apps show it; then
   winners against losers.
8. **Promise against reality** — "the game is not like the ad".
9. **Unmet wishes** — "I wish it had…": the gaps a new product can fill.
10. **Sharing** — what makes a player recommend the app; social features asked for.
11. **Must-haves** — what every winner has.
12. **Can a small team compete** — who makes the winners, how old they are, whether a
    young app entered the chart.
13. **Quality bar** — crashes, size, loading, battery.
14. **Store words** — words in the winners' titles and subtitles.
15. **Red flags** — e.g. two publishers hold the whole chart.

Every claim names its evidence: a share, or a quote with its app. A claim that rests
on a `weak` group says so. The epic opens with the date, the country, the app list
with marks, the sources that failed, and the limits (below). It is at most about 250
lines, in plain simple English.

## The outputs

- **`docs/epics/genre-research.md`** of the project. A new run replaces it.
- **`CLAUDE.md` of the project:** one block under `## Genre rules`, at most 12 lines:
  the player in 1–2 lines, 5–8 rules, a pointer to the epic. A new run replaces the
  block. Every session of the project loads it, about 200–250 tokens.
- **`TODO.md ## Discovered`:** a finding that contradicts a design in the project's
  `docs/epics/` or `PLAN.md` is appended as a fact, with its phase. It is never
  written as a rule, and nothing is changed for it.

### A manual run (D87)

The skill writes the epic, then shows the `CLAUDE.md` block and stops. On the owner's
yes, or with his changes, it writes the block and commits the epic, `CLAUDE.md` and
`TODO.md` in one commit, without push.

### Inside `/brainstorming`

One new paragraph at the end of step 1 of `skills/brainstorming/SKILL.md`:

```markdown
For a new mobile game or app whose `docs/epics/` holds no `genre-research.md`: before any other question, ask once for 1–3 App Store or Google Play links. On links, read `~/.claude/skills/genre-research/SKILL.md` and follow it. On no, go on.
```

There the skill writes the epic at once: it is a record of facts. It does not stop
for the `CLAUDE.md` block and does not commit. The block joins the step 3 message, and
step 4 writes and commits it with the rest. The findings shape the other epics of
that session.

## The skill and its cost

- `skills/genre-research/` in this repo: `SKILL.md`, `genre_research.py`, its tests
  and their saved store answers. `link.ps1` links it like the other three (D89).
- The frontmatter holds `disable-model-invocation: true`: the model's skill list does
  not show the skill, and `/genre-research` still works. Brainstorming reaches it by
  reading its file.
- Python standard library only (D93).
- The key is the user variable `OPENROUTER_API_KEY`, the one `judge.py` uses. With no
  key or no network the script says why and stops. Claude never reads the raw
  reviews instead (D85).
- The model is `anthropic/claude-haiku-5.5` on OpenRouter's chat endpoint, one
  constant in the script (D90). Its reasoning is on, at medium effort (D98).
- Work data — raw answers, reviews, tags, pictures, the digest — goes to
  `~/.claude/genre-research/<project folder>-<date>-<time>/`, outside git.

Cost, estimated 2026-10-10:

| | Tokens or money |
|---|---|
| Every session of every project | 0 |
| A `/brainstorming` session | about 45 tokens, the new paragraph |
| One run, Claude's new reading | measured 2026-10-11: 65,156 tokens for the digest and 140 pictures of 20 apps; the limit is 100,000 (D95). The estimate was 53,000–65,000 |
| One run, OpenRouter | measured 2026-10-11: $0.39 for 3,312 reviews, 444,017 tokens in and 686,387 out with reasoning (D98); about $0.60 for 5,000 reviews. The estimate without reasoning was $0.16 |
| Every session of the researched project | 200–250 tokens, the `CLAUDE.md` block |

## Facts measured 2026-10-10

One test app, Royal Match: App Store id `1482155847`, Google Play
`com.dreamgames.royalmatch`. Plain HTTPS requests, no key, no browser.

- `https://itunes.apple.com/lookup?id=<id>&country=us` — 9 KB of JSON: the store text,
  5 screenshot addresses with the size in the address (`392x696bb.jpg`), the score and
  the number of ratings, genres, price, release date.
- `https://itunes.apple.com/us/rss/customerreviews/page=<1–10>/id=<id>/sortby=<mostrecent|mosthelpful>/json`
  — 50 reviews a page, 10 pages; page 11 answers HTTP 400. A most-recent review is 141
  characters on average, a most-helpful one 1,481.
- `https://apps.apple.com/us/app/<name>/id<id>` — 730 KB of HTML: 12 similar apps and
  the in-app purchase prices. This app had no preview video on the page.
- `https://itunes.apple.com/search?term=<words>&entity=software&country=us&limit=25` —
  23 apps for "match 3 puzzle", small ones among them.
- `https://itunes.apple.com/us/rss/topgrossingapplications/limit=100/genre=<genre id>/json`,
  and `topfreeapplications` — 100 apps each.
- `https://play.google.com/store/apps/details?id=<package>&hl=en&gl=US` with a
  browser's `User-Agent` — 1.2 MB of HTML: installs (`100,000,000+`), screenshots, the
  trailer's YouTube id.
- Google Play reviews: a POST to
  `https://play.google.com/_/PlayStoreUi/data/batchexecute?hl=en&gl=us`, call
  `oCPfdb` — 100 reviews a call, 427 characters on average, each with stars and
  thumbs-up count, and a mark for the next page. Not an official interface.
- `https://i.ytimg.com/vi/<id>/hqdefault.jpg`, `hq1.jpg`, `hq2.jpg`, `hq3.jpg` — the
  trailer's cover and 3 frames from its middle, 480×360 each.
- A picture costs about width × height / 375 tokens, measured 2026-10-11: a 392×696
  screenshot about 728, a 480×360 frame about 461.
- OpenRouter's public price list: `anthropic/claude-haiku-5.5`, $0.10 per million
  tokens in, $0.50 out. `typesafe/jev-1.13`, the model of `judge.py`, answers typed
  yes-or-no questions on its own endpoint and cannot tag text.
- This PC has `ffmpeg` and no `yt-dlp`.

## Built 2026-10-10 — `find` and the fetch

`skills/genre-research/genre_research.py` holds `find` and the fetch part of `run`.
What the code settles where the design left it open:

- **The link's genre.** A game has up to two genres under "Games" (Royal Match:
  Casual and Puzzle). `find` reads the charts of each of them; the line shows the
  app's best top-income place, or `free #N` for a top-free place.
- **The marks and the set** are the ones of "The set of 20" below, built 2026-10-11
  (D94, D97). What the code settles:
  - An app in the top-income chart is a winner whatever its score.
  - An app with no release date is no loser: nothing says it is old.
  - `find` reads the losers' pages one after the other, the most rated first, and
    stops at 3 losers that stay, or after 20 pages. The saved page is the one `run`
    uses, so `run` does not ask it again.
  - The second line names what was left out:
    `3 losers (left out: 2 with no written review, 6 beyond the 3 with the most ratings)`.
  - A line shows `#N <genre>` for a place in the top-income chart. An app that the
    list took from the search shows `search #N`, its best place in any phrase, also
    when it has a chart place. A loser shows its search place, or `free #N <genre>`.
  - The search for the name of a Google Play link's app still asks 25 results.
  - `apps.json` holds the shown apps only, each with `search` and `by_search`;
    `--add <link>` names any other app.
- **An app's id** is its App Store id, or its Google Play package when the App Store
  does not have it. Each line starts with it, for `--apps`.
- **The Google Play page of an App Store app** is looked for under the app's App
  Store bundle id. No other pairing is built (D91).
- **Work folder:** `apps.json`, `facts.json` (one record per app, the failed
  sources), `reviews/<id>.json`, `pictures/<id>/`, and `raw/` with every answer as it
  came. An answer that cannot be read is renamed to `.bad` and fetched again by the
  next `run`. HTTP 404 is kept as "not there" and is not asked again.
- **An empty review feed** is a failed source when the app's saved App Store page
  shows reviews, and the next `run` asks again. When the page shows none, the app has
  no written reviews: no failed source. Without the page, an app with ratings counts
  as one with written reviews.
- **The report line for failed sources** names sources of one kind and one reason of
  several apps once: `App Store reviews of 7 apps (the answer holds no reviews)`. A
  kind that failed for one app only keeps its full name. The failed sources stand in
  the order of the apps; before, the order changed from run to run, and one test
  failed in about 1 run of 17. `facts.json` keeps every failed source, and
  `reviews_by_source` of each app: `feed`, `web`, `Google Play`.
- **The site's review address**, built 2026-10-11 (D93). What the code settles:
  - The answers are saved as `raw/<id>/web-reviews-<feed order>-<call>.json`. The
    first saved answer of an order is the sign that the order has `web` reviews: then
    neither the feed nor the site is asked for it again.
  - Each call takes its offset from the `next` of the answer before it.
  - A `web` review has `thumbs: null`.
  - "Up to 3 times" is 3 answers HTTP 429 to one call: the first try and 2 more, 5
    seconds apart. Then the address is closed for that run. `http_get` does not try
    such a call a second time by itself.
  - A missing order names both failures: the feed's first page and the site's call,
    `App Store web reviews of <app>, <order> call <N>`. An order that the site gave
    in full is no failed source, whatever the feed answered.
  - An order that the site gave in part is finished by the next `run`: the saved
    calls stay, the feed is not asked.
  - The first call for an app with written reviews fails with "the answer holds no
    reviews" when it holds none, like the feed's first page.
- A developer's number of apps comes from
  `https://itunes.apple.com/lookup?id=<developer id>&entity=software&country=us&limit=200`.
- A review's text is its title, a line break and its body, cut at 800 characters.
  The author's name is not kept.

Measured 2026-10-10 on the test app:

- `find` with the one phrase "match 3": 33 seconds, 243 candidates, 139 winners and
  **1 loser**. With three phrases ("match 3", "match 3 puzzle", "match 3 story"): 272
  candidates and 9 losers. Losers come from the search only; charts and similar apps
  hold none.
- `run` on 7 apps: 99 requests in 22 seconds; a second `run` made 0 requests.
- 3 of the 7 apps were not found on Google Play under their bundle id: Candy Crush
  Saga (`com.midasplayer.apps.candycrushsaga`, on Google Play
  `com.king.candycrushsaga`), Gardenscapes and Homescapes. They got no Google Play
  reviews and no trailer frames.
- Apple's review feed answered with 50 reviews a page at 20:01 and with no reviews at
  all from 21:22 on, for every app and country tried, with HTTP 200. The `run` named
  it as a failed source and went on with the Google Play reviews: 400 from 4 apps.
- Royal Match has no trailer on Google Play today; Toon Blast has one.

Measured 2026-10-11, the real `find` with the three phrases:

- With the rule of D94, every loser: 16 seconds, 594 candidates, 491 winners, 9
  losers with 6 to 285 ratings. The pages of all 9 show reviews, 2 to 8 each. The set
  was the link, 10 chart winners and 9 losers, with no search winner. The owner then
  set the limit of 3 losers (D97).
- With D97: 12 seconds, no failed source, 30 lines. The set of 20 is the link, 10
  chart winners (places 3 to 29 of Casual), 3 losers with 285, 108 and 94 ratings
  and scores of 3.4 to 3.8, and 6 search winners at places 1 to 3 of their phrases.
  6 losers were left out.
- 8 of the 9 losers came from the search, one from the top-free chart.

Measured 2026-10-11, the same 7 apps in the work folder of the first real run:

- Apple's feed answers again. One `run`: 20 requests in 6 seconds, no failed source,
  `reviews: 1,405 from 7 apps: feed 1,005, web 0, Google Play 400`. The 6 big apps
  have 149–150 App Store reviews each, the small one 107. A second `run` made 0
  requests.
- The check on a copy of that folder: the two first feed pages of Candy Crush Saga
  were replaced by an answer with no reviews. One `run`: 9 requests in 13 seconds, no
  failed source, `feed 855, web 150, Google Play 400`. Candy Crush Saga got 100 most
  recent and 50 most helpful reviews from the site, each with 1–5 stars, a date and
  text. The 9 requests are 8 calls and one that was asked again. A second `run` made
  0 requests.
- One of 6 single calls to the address that morning got HTTP 429, with a second or
  more between two calls.

## Built 2026-10-11 — themes, tags, counts and the digest

`run` goes on after the fetch. The tests use a fake model; the first real run stands
under "Measured 2026-10-11" below. What the code settles where the design left it
open:

- **Two functions.** `gather` is the fetch, as before. `run` is `gather`, then the
  model part. The key is read in one place, `read_key`, and only for `run`.
- **The model call** is `ask_model`: the answer's text, the tokens in and out, the
  cost. The model reasons at medium effort (D98). The cost is the one OpenRouter
  names in its answer; without it, the price list. Each answer may hold at most
  8,000 tokens for the themes and 24,000 for a batch, the reasoning too.
- **The theme sample** takes the first reviews of each app in their saved order:
  half with 3 stars or fewer, and the other half fills up when one is short. An app
  with no reviews takes no share. The fixed 10 themes stand first; a theme the model
  names twice, or one of the fixed ones, is dropped. Saved as `tags/themes.json`.
- **What the model reads.** One line per review: `#<number> | <stars> stars |
  <text>`. The batch names its app and lists the themes by number. The answer is one
  JSON list with `n`, `like`, `dislike`, `quit`, `wish`, `share` and `self`.
- **Tags are saved per review**, in `tags/<app id>.json`, under the store and the
  review's id. So a second `run` asks the model only for reviews with no tags, also
  when a failed source gave its reviews later.
- **Untagged.** A call that fails counts like an answer that cannot be read: it is
  tried once more. A review that a readable answer leaves out stays untagged. The
  next `run` asks again for every untagged review.
- **The stops.** No key: `run` stops after the fetch. The theme call failed twice:
  `run` stops and sends no batch. Every batch failed: `run` stops. Each time it says
  why, ends with exit code 1, and the fetched data stays.
- **The cost of all runs** of a work folder is kept in `tags/usage.json`. The
  shares are kept in `counts.json`.
- **The digest**, in this order: the app table, with the place, the lowest and
  highest purchase price, and the reviews per source; the groups; the themes, the
  biggest gap first; "Losers against winners' low-star reviews"; each app's top 5
  likes and dislikes; the quotes; the wishes; players about themselves; the store
  texts; the pictures. A theme that nobody names is left out of the theme table.
- **The quotes take the room that is left** under 40,000 characters. The leading
  themes are the 10 most named ones. Each theme gets its first quote before any gets
  a second; the review with the most thumbs-up comes first. A digest that is still
  too long gets store texts of 200, 100 and then 0 characters, and is cut as the last
  resort. Measured on made-up apps: 20 apps leave about 17,000 characters for quotes,
  30 apps about 9,000, 40 apps none.
- **The picture tokens** come from the real size of each saved picture: PNG, JPEG
  or WebP; 392×696 when the size cannot be read.
- **The lines of `run` after the fetch:** `themes: N`; `tagged: A of B reviews, C
  model calls now; untagged: D (the reason)`; `cost: $X in all, … tokens in and … out;
  this run $Y`; `digest file: <path>`; `digest: N chars (~T tokens), M pictures (~P
  tokens)`. The failed sources stand 5 lines above, before the reviews.

## Built 2026-10-11 — the skill and its link

- `skills/genre-research/SKILL.md`, 58 lines, with `disable-model-invocation: true`.
  Both commands name the script as
  `"$HOME/.claude/skills/genre-research/genre_research.py"`, since `/brainstorming`
  reads the skill as a file and has no base directory for it.
- The paragraph stands at the end of step 1 of `skills/brainstorming/SKILL.md`;
  nothing else in that file changed.
- `link.ps1`, `test_link.py` and `README.md` name the skill; `.\link.ps1` made the
  link, and `test_link.py` passes.

Measured 2026-10-11, 5 headless runs from a new empty folder:

- A session starts with 22,305 tokens before the link and 22,305 after it: 0 more.
- The model's skill list holds `autonomous-development`, `brainstorming`,
  `find-skill` and four built-in ones; not `genre-research`.
- `/genre-research` with no link asks for 1–3 links and stops. That session read
  23,761 tokens: the skill text is about 1,450 tokens, only when it is used.
- One run did not count: Git Bash turned `/genre-research` into a file path before
  `claude` got it. The same run from PowerShell passed.

## Measured 2026-10-11 — the first real run: not passed

The second run, with the setting of D98, passed: see the next section.

The test genre of the design: the Royal Match link, the phrases "match 3", "match 3
puzzle" and "match 3 story", the proposed set of 20 as it was: the link, 10 chart
winners, 3 losers, 6 search winners. The script part ran in full. The hand check did
not pass, and the reading step was not measured. The `TODO.md` item is not ticked.

**The script**

- `find`: 15 seconds, 588 candidates, no failed source.
- The fetch: 288 requests in about 45 seconds, no failed source. 120 pictures and 20
  trailer frames; 5 apps have a trailer. 12 of the 20 apps are in the App Store
  only.
- 3,312 reviews: feed 2,527, web 0, Google Play 785. The estimate was 5,000. The 12
  apps with no Google Play page have 150 at most; the 3 losers have 110, 111 and
  131; two search winners have 29 and 4 App Store reviews.
- **The first `run` stopped at the theme call.** The model reasons by itself: it
  spent all 600 tokens of its answer on reasoning and gave no text, twice. Fixed in
  the model call: reasoning is switched off. The same call then gave 32 themes in
  244 tokens.
- The tagging: 2 minutes 35 seconds, 73 model calls, 30 themes. 3,193 reviews were
  tagged and 119 were not, in 3 batches: the model's answer could not be read, in
  both tries. A second `run` took 17 seconds and 4 calls and tagged all 3,312. A
  single call for one of those batches gave a readable answer, so the fault comes
  and goes.
- **Cost: $0.12** for 79 calls, 534,316 tokens in and 142,283 out. That is 161
  tokens in and 43 out per review. The line before the model calls expected $0.08:
  it counts 30 tokens out per review, and the model writes every field, the empty
  ones too. About $0.01 more went to 5 calls that looked for the faults; they are
  not in the count.
- `digest: 39,987 chars (~9,997 tokens), 140 pictures (~27,739 tokens)`: about
  37,700 tokens, under the limit of 100,000.
- An error that OpenRouter names inside an answer with HTTP 200 is now reported by
  its message, and an answer with no text by the reason the model stopped for.

**The hand check: not passed.** 50 tagged reviews, 5 from each of 10 apps, spread
evenly over each app's reviews: 5 chart winners, the 3 losers, 2 search winners.
Reviews with no wrong tag: **23 of 50** when every tag that the text does not
support counts, **29 of 50** when a doubtful tag passes. Needed: 45.

- Short praise gets a theme it does not name: "Having fun" and "Great game to pass
  time" are tagged as liking `difficulty`; "Like it. Cannot get passed level 27" as
  liking `ads`; 5 reviews of that kind in the 50.
- The model adds themes of its own list that the text does not hold: `moves limit`,
  `lost lives`, `currency and gold`, `reward reduction`, `card collection`, `not
  like the ad`, `lost progress`. About 15 reviews of the 50.
- `quit` is set for "I am going to delete it" and for "I stop spending": 3 reviews.
- The 7 reviews with no content got no tags, which is right. Long reviews with a
  clear complaint are mostly right.
- The 30 themes overlap: 6 are about ads (`ads`, `ad length`, `ad freezes crashes`,
  `fraudulent ads`, `misleading ads`, `ad frequency`, next to `not like the ad`), 5
  about difficulty, 2 about lives.
- Not tried: reasoning switched on, a stricter instruction, fewer themes, smaller
  batches, another model. Each is a design choice.

**The reading step: not measured.** A new headless session in the scratch folder
followed the skill from step 4. It read the skill and the digest, then sent 141
reads in one message; all 140 pictures came back with no tool error. Then the
account's session limit ended it, before the model answered. By the project rule
this run counts as failed, not as a result. So there is no research epic, no
`CLAUDE.md` block and no count of `pictures only` findings. Not known: whether one
request may hold 140 pictures. The session held 34,393 tokens before the pictures,
with 22,531 at its start. It was not started again: its epic would rest on the tags
above.

**The first measurement of D96**, from that digest; it rests on the same tags:

| Theme | Losers' low-star reviews that dislike it | Winners' | Gap |
|---|---|---|---|
| bugs and crashes | 34% | 18% | +16 |
| lost progress | 19% | 4% | +15 |
| pay to win | 4% | 30% | -26 |
| prices and purchases | 14% | 28% | -14 |
| ads | 8% | 16% | -8 |
| unfair difficulty changes | 2% | 9% | -8 |
| reward reduction | 0% | 8% | -8 |
| difficulty | 4% | 11% | -7 |
| moves limit | 7% | 13% | -6 |
| updates and new content | 7% | 13% | -6 |

Reviews with 3 stars or fewer: losers 134, winners 1,532; not `weak`. The second
measurement, the pictures: 27,739 tokens for 140 pictures; the findings were not
counted.

## Measured 2026-10-11 — the second real run: passed

The same 20 apps and the same fetched data, with the setting of D98: reasoning on,
strict instructions, at most 20 themes. The tags of the first run were set aside.

**Three steps on the 50 reviews of the hand check**, before the full run:

| Step | Reviews with no wrong tag, of 50 | Cost for 3,312 reviews |
|---|---|---|
| The first run: no reasoning, 30 themes | 23 strict, 29 lenient | $0.12 |
| 1. Strict instructions, 20 themes, no reasoning | 39 | about $0.10 |
| 2. The same with reasoning at medium effort | 50 | about $0.35 |
| 3. A stronger model | not tried: step 2 passed | 20 times the price per token |

**The full run**

- 14 minutes 20 seconds, 71 model calls, 19 themes, all 3,312 reviews tagged, no
  failed source. The 9 themes of the model: lives and moves limits, music and sound,
  customer support, boosters and power-ups, card collection, board layout, relaxing
  gameplay, timers, streaks.
- **Cost: $0.39**: 444,017 tokens in and 686,387 out, 207 out per review with the
  reasoning. The line before the model calls expected $0.35.
- `digest: 39,922 chars (~9,980 tokens), 140 pictures (~27,739 tokens)`.
- **The hand check passed**: of the same 50 reviews, 48 have no wrong tag by a
  strict count and 50 by a lenient one; 45 are needed. The two doubtful ones: `quit`
  for "Time to delete this app", and a liked `boosters and power-ups` that the review
  only mentions.
- The run is longer than the 10 minutes that the skill gives it. The skill then
  starts it again, and the second start goes on.

**The reading step**, a new headless session in the scratch folder, from step 4:

- It read the skill, then the digest and all 140 pictures in one message. The model
  accepted the 140 pictures in one request.
- The session held 28,525 tokens before that message and 93,681 after it: **65,156
  tokens for the digest and the pictures**. The `digest:` line said about 37,700. So
  a picture costs about twice what width × height / 750 gives. It is under the limit
  of 100,000 (D95). The whole session ended at 122,613 tokens, with 22,531 at its
  start; it took 7 minutes and $1.95 of the account's usage.
- It wrote `docs/epics/genre-research.md` in the scratch folder: 244 lines, the app
  list, the limits and all 15 sections. It showed a `CLAUDE.md` block of 11 lines and
  stopped. It found no design to contradict, so no `## Discovered` entry.
- One more turn added the marks of D96; that turn cost about 263,000 tokens of
  cached reading. The first message had lost its second half: PowerShell cut it at a
  double quote.

**The first measurement of D96: do losers' reviews add something?**

| Theme | Losers' low-star reviews that dislike it | Winners' | Gap |
|---|---|---|---|
| bugs and crashes | 35% | 18% | +17 |
| story and characters | 7% | 1% | +5 |
| lost progress | 11% | 6% | +5 |
| prices and purchases | 16% | 38% | -22 |
| not like the ad | 2% | 10% | -9 |
| ads | 5% | 13% | -8 |
| difficulty | 21% | 28% | -7 |
| updates and new content | 3% | 10% | -6 |
| boosters and power-ups | 2% | 6% | -5 |
| art and visuals | 0% | 3% | -3 |

Reviews with 3 stars or fewer: losers 134, winners 1,532; not `weak`. The losers are
3 small apps. They fail on bugs; the winners' unhappy players write about money.

**The second measurement of D96: what do the pictures give?**

| Section of the epic | Findings `pictures only` | `also in the text` |
|---|---|---|
| 2. What attracts | 4 | 4 |
| 7. Visuals | 20 | 1 |

24 of the 29 findings of these two sections come from the pictures alone. The
pictures were 140, and about 55,000 of the 65,156 tokens that the session read.

The owner's decision on both measurements is open: top-income apps alone or with
losers; 5 screenshots per app, fewer, or none.

## One store is enough; the site's review address when the feed gives none

Status: confirmed by the owner 2026-10-11. Decisions: D91 and D93; D93 replaces D92.
Built 2026-10-11, all of it; the facts stand under "Built 2026-10-10" above.

### Why

- The goal, in the owner's words: understand what users like and dislike in a genre,
  and why they play and pay, through reviews. The same app in both stores is not
  needed for that.
- 3 of 7 apps of the test run have another name on Google Play than their App Store
  bundle id (measured above).
- Apple's review feed gave no reviews from 21:22 on 2026-10-10, to plain requests and
  to the owner's Chrome alike. Without it a run has Google Play reviews only, about
  100 per paired app.
- Chrome was the first answer (D92). Its measurement did not pass: 10 reviews per
  app. The same hour showed that the App Store site has its own review address.

### Pairing stays as built (D91)

- The script looks for an App Store app's Google Play page under the app's bundle id
  only. An app that is not there is studied in the App Store alone, and the `run`
  report names it, as today.
- What such an app does not get: about 100 Google Play reviews, the number of
  installs, and the 4 trailer frames (D88 takes trailers from Google Play only). In
  the test run these were Candy Crush Saga, Gardenscapes and Homescapes, three of the
  five proposed winners.
- Ruled out: **a Google Play search by the app's name**
  (`https://play.google.com/store/search?q=<name>&c=apps&hl=en&gl=US`, 1.2 MB of
  HTML). Measured: it names the right package first for the three apps above, and
  other apps for an app that is not on Google Play. It is one more unofficial source
  and can pair an app with a wrong one; the goal does not need the pair.
- This holds only while App Store reviews arrive. The Chrome measurement failed on
  2026-10-10, and D91 opened again. On 2026-10-11 the owner confirmed it: with the
  site's review address the reviews arrive.

### A failed feed, or no written reviews

An app can have ratings and no written review. Its App Store page, which `run`
fetches anyway, shows a few reviews when any exist (8 for the test app).

- The feed gives no reviews and the page shows none: the app has no written reviews.
  No failed source, and the site's review address is not asked.
- The feed gives no reviews and the page shows some, or the page could not be read
  and the app has ratings: the feed is a failed source, and the site's review address
  is asked.

### The site's review address (D93)

The address, with its facts, stands under "Measured 2026-10-10" below:
`https://apps.apple.com/api/apps/v1/catalog/<country>/apps/<id>/reviews?platform=web&l=en-US&offset=<n>&limit=20&sort=<recent|helpful>`.

1. `run` asks Apple's review feed first, as built. A run in which the feed answers
   does not change: 3 calls per app, and every review has its thumbs-up count.
2. The feed has two orders, most recent and most helpful. An order **failed** when
   its first page failed in any way: no reviews while the app has written ones, an
   error, or an answer that cannot be read. For each failed order the script asks
   the site's address for that order.
3. It takes the same mix as the feed: 100 most recent, 5 calls with `sort=recent`,
   and 50 most helpful, 3 calls with `sort=helpful`, the first 50 kept. It stops
   earlier when an answer names no next page.
4. Each review keeps its id, stars, date, title and text. The text is the title, a
   line break and the review, cut at 800 characters. The author's name is not kept.
   The address gives no thumbs-up count; such a review has none. Claude reads none
   of it (D85).
5. The reviews are saved as App Store reviews with the orders `web-mostrecent` and
   `web-mosthelpful`. `reviews_by_source` counts them as `web`. The feed and the site
   use the same review ids, so a review that both give is counted once.
6. The calls to the address go one at a time, also across the apps that are fetched
   at once, with half a second between two calls.
7. HTTP 429, "API capacity exceeded": the script waits 5 seconds and asks again, up
   to 3 times for one call. When that fails, it asks the address no more in this
   `run`. What it read is kept. Every order that is still missing is a failed
   source, and the next `run` goes on with it.
8. Every answer is saved in `raw/` like the others. An order that has `web` reviews
   is not asked again in that work folder, neither the feed nor the site. So a
   second `run` makes no request.
9. The `run` line of reviews names the sources:
   `reviews: N from M apps: feed A, web B, Google Play C; expected cost: about $X`.

- The rule "Python standard library only" is whole again. Selenium, installed on
  2026-10-10 for the measurement, is uninstalled with the 12 packages that came with
  it; all 13 were new that day.
  - Done 2026-10-11 for Selenium and 9 packages. Three of the 13 were not new:
    `certifi`, `urllib3` and `typing_extensions` were on this PC before, and the
    Selenium install made them newer. `requests` needs the first two; Twisted and
    `aiosqlite` need the third. The owner keeps them. `pip check` finds nothing
    broken. The folder `~/.cache/selenium` is deleted.
- Google Play needs no second path: its plain review call answers.
- The address keeps `l=en-US`, as measured; the country is the run's country.
- `facts.json` holds each app's number of reviews per source: the feed, the web, Google
  Play. The app table of the digest shows them, so a gap between winners and losers
  can be checked against a gap between sources.
- No new measurement comes before the build. The one of 2026-10-10 passed the rule
  that was set for Chrome: 159–160 reviews for each of the 6 big apps, 7–10 seconds
  per app.
- Tests: one saved answer of the address, cut down to a few reviews and without
  author names, tests the reading. The waiting is one function that the tests
  replace. No test uses the network.

Token cost: 0 new tokens of Claude's reading per run and per session. The `run` line
of reviews grows by about 10 tokens.

Options the owner did not take on 2026-10-11:

- **The site's address first, the feed only when the site gives none.** Every app
  gets one source in a normal run. Every run then makes about 96 calls for 12 apps to
  an address measured for one hour, and no review has a thumbs-up count.
- **The site's address alone; the feed code goes.** The simplest code. When the
  address fails, a run has no App Store reviews at all.
- **Keep it as built**: name the failed feed and go on with Google Play. In the test
  set 3 of 7 apps then have no reviews at all.
- **Wait for the feed.** 13 of 14 first pages were still empty on 2026-10-10 at
  22:50.

### Chrome was tried first (D92): not built

D92 chose Chrome without a window, driven through Selenium: open the app's "all
reviews" page, scroll to 150 reviews, 60 seconds per app. A measurement on the 7 test
apps had to pass before the build. It did not, so nothing of it is built. Ruled out
on token cost before that: **Claude drives the browser** — about 260,000 tokens of
raw reviews for 12 apps (estimate), sent again at each of about 100 scroll steps, and
against D85.

### Measured 2026-10-10 — Chrome reads 10 reviews per app: not passed

Chrome 154 without a window, Selenium 4.51.0, a new empty profile, one Chrome for all
7 apps, a window of 1200×800. The script scrolled to the end of the page every half
second. It stopped at 150 reviews, at 60 seconds, or after 8 seconds with no new
review. The script is not committed.

| App | Reviews | Seconds | 1–5 stars, a date, text |
|---|---|---|---|
| Royal Match | 10 | 18.4 | all 10 |
| Candy Crush Saga | 10 | 19.8 | all 10 |
| Toon Blast | 10 | 9.0 | all 10 |
| Match Factory! | 10 | 9.5 | all 10; an 11th list entry held no review |
| Gardenscapes | 10 | 9.4 | all 10 |
| Homescapes | 10 | 10.3 | all 10 |
| NoomiClone, the small app | 10 | 11.4 | all 10 |

- **Not passed.** Each of the 6 big apps had to give at least 100 reviews; each gave
  10. By the rule above, steps 4–6 of the `TODO.md` item are not built.
- The page loads no more reviews. Chrome's network log shows no request for reviews
  after the scroll reached the end. The page's own data names no next page for the
  review list. One app with a visible window gave 10 as well.
- The statement of D92, "the rest load by the page's own script", did not
  hold on this day.
- The first start of Chrome failed: Selenium could not download the list of drivers
  (5 MB; 16 seconds with `curl`). The second try passed and took 38 seconds. Every
  later start took about 1.5 seconds.
- Selenium was installed on this PC for this (`pip install selenium`); it was
  uninstalled on 2026-10-11.

Facts found in the same hour; no decision is taken on them:

- **The App Store site has its own review address**, and it answers a plain request,
  with no key and no browser:
  `https://apps.apple.com/api/apps/v1/catalog/<country>/apps/<id>/reviews?platform=web&l=en-US&offset=<n>&limit=20&sort=<recent|helpful>`.
  One call gives 20 reviews as JSON (5–35 KB): id, `rating`, `date`, `title`,
  `review`, the author's name, and `next` with the next offset. It has no thumbs-up
  count. `limit=50` answers HTTP 400. Not an official interface.
- Measured on the 7 apps with 5 calls `recent` and 3 calls `helpful` per app, half a
  second between calls: 159–160 different reviews for each of the 6 big apps and 111
  for the small one, 7–10 seconds per app, 55 seconds in all. Every review had 1–5
  stars, a date and text. Reviews with 3 stars or fewer: from 27 of 111 to 100 of
  160.
- Of 7 calls with no pause, one got HTTP 429, "API capacity exceeded". None of the 56
  calls with the pause did.
- Apple's feed at 22:50: a second `run` on the work folder of the first real run
  asked the 14 first pages again; 13 held no reviews, and one, of Match Factory!,
  held 50.
- A plain request of the "all reviews" page holds 10 reviews; the app's own page
  holds 8.

### Risks

- The address is not official. Apple can change it or limit it without notice. Then
  the script names it as a failed source and goes on with Google Play.
- It was measured for one hour, with one call after another. The design keeps that
  pace: one call at a time, half a second apart.
- In a feed fault some apps can have feed reviews and others web reviews. The numbers
  per source in `facts.json` and in the digest show it.

## The set of 20: top-income apps, every loser the store shows, the search for the rest

Status: confirmed by the owner 2026-10-11. Decisions: D94, D95, D96 and D97; D94
replaces the marks and the size of the set of D86, and D97 limits the losers to 3.
Steps: `TODO.md ## Now`. The marks, the set and the list are built, 2026-10-11; the
facts stand under "Built 2026-10-10" above. The two measurements of D96 wait for
the first real run.

### Why

- The owner's goal: enough information to say for sure what works in a genre and what
  does not, to use it later in development. "The results of the script's work are
  the most important part."
- He does not want the number of ratings to decide which apps are studied.
- His question: do losers' reviews say something about the genre that winners'
  reviews do not? Nobody knows yet; it must be measured.
- The pictures exist to show the visual styles and approaches of the best apps. How
  much they give must be measured too.

### Measured 2026-10-11

- Of the 244 candidates of the first real `find` (one phrase, 25 search results),
  none has a score under 4.0; 226 have 4.5 or more.
- The App Store search with 200 results a phrase, for "match 3", "match 3 puzzle" and
  "match 3 story": 196, 193 and 184 apps, 383 different ones, all but one games. 8
  have a score under 4.0, and all 8 are older than 3 months: 0, 3 and 6 per phrase.
- Those 8 have 6 to 285 ratings; 5 have 20 or more. They stand at places 50 to 174 of
  the results, so 25 results a phrase show none of them.
- Winners' reviews hold much criticism: of the 160 reviews of each big test app, 66
  to 100 have 3 stars or fewer (2026-10-10).
- So a set of half winners and half losers cannot be filled in this genre.

### The marks and the set (D94)

- **Loser:** a score under 4.0, with at least one rating, and released more than 91
  days ago. The number of ratings plays no other role in the mark. `find` reads the
  App Store page of each loser, at most 20 of them, those with the most ratings
  first. A loser whose page shows no review is left out: there is nothing to read.
- **Winner:** an app in the top-income chart of the genre; or an app that the search
  shows for a phrase, when it is no loser. The rule "among the 5 candidates with the
  most ratings" goes.
- **The set**, up to 20 apps, in this order:
  1. the links' apps;
  2. 10 chart winners. Those that a phrase or the similar apps found come first, by
     chart place, since a chart holds the whole store genre; then the rest of the
     chart;
  3. at most 3 losers, those with the most ratings (D97, the owner on 2026-10-11).
     Before, D94: every loser, as long as places are free. The first real `find`
     then gave 9 losers and no search winner;
  4. winners from the search, in the store's order: by an app's best place in any
     phrase. A search result that also has a chart place is taken like any other.
- A narrow genre gives a smaller set.
- **The list** has at most 30 lines: the set, then spare winners, from the chart and
  from the search in turn. A chart winner's line shows `#N <genre>`, a search
  winner's line `search #N`. The owner confirms or changes the list, as before (D86).
- `run` studies every app of the set in full: reviews, icon, 5 screenshots, 4
  trailer frames.
- In the counts, winners of both kinds are one group.

### The limit of Claude's reading (D95)

20 apps with pictures are about 53,000–65,000 tokens of Claude's reading in one run
(estimate: 10,000 text; 100 screenshots, 36,000; trailer frames, 8,000 when 3 of 7
apps have a trailer as in the first run, 18,000 when all have one). The limit of
phase 6 was 50,000. The owner moved it to 100,000 on 2026-10-11, after he saw these
numbers: the results matter most to him.

### Two measurements in the first real run (D96)

1. **Do losers' reviews add something?** The digest gets one more table, "Losers
   against winners' low-star reviews". Per theme: the share of losers' reviews with 3
   stars or fewer that dislike it, next to the same share among winners' reviews
   with 3 stars or fewer. It shows the 10 themes with the biggest gap, the ones where
   losers are higher first, and the number of reviews on each side. With fewer than
   20 such reviews of losers the table is marked `weak`. About 500 tokens.
2. **What do the pictures give?** In the research epic of that run, each finding of
   "What attracts" and "Visuals" is marked `pictures only` or `also in the text`.
   The run's record names the picture tokens, from the `digest:` line, and the
   number of findings of each kind. No extra reading: Claude reads the pictures in
   that run anyway.

The owner reads both results and then decides: top-income apps alone, or with
losers; and 5 screenshots per app, fewer, or none. Until then the set is as above.

### Options the owner did not take

- **Only the top-income apps.** It leaves his question about losers unmeasured.
- **Half winners, half losers.** The store does not show enough losers (measured
  above).
- **The first 20 search results in the store's order, whatever their mark.** Almost
  all have 4.5 or more, so it adds few weak apps.
- **The reviews of 50 apps, pictures of 12.** About $0.40 a run and 2 or 3 starts of
  `run`.
- **50 apps in full** — refused on token cost: about 147,000 tokens of Claude's
  reading in a run (estimate).
- **A look at some saved screenshots now**, to judge the pictures before the build:
  4,000–13,000 tokens for what the first real run shows at no extra cost.

### Risks

- Losers are few and small: 8 in the test genre, the biggest with 285 ratings. The
  table can stay `weak`, and the owner's question open. The run says so.
- The top-income chart mixes kinds of games. The owner is the check when he confirms
  the list.
- A search answer with 200 apps is about 2 MB. Only the script reads it.
- "`pictures only` or `also in the text`" is Claude's own judgement of its findings.
  It is a count for the owner, not a proof.

## Error handling

- A source that fails — a store, a chart, a review page — is named in the report and
  in the epic; the run goes on with the rest. A run with one store only says so.
- An app with no trailer on Google Play gets no trailer frames.
- No key, no network, or every model call failed: the script stops after the fetch
  and says why. The fetched data stays for the next `run`.
- A link that is neither an App Store nor a Google Play app page: `find` stops and
  names it.

## Testing

- Unit tests on saved store answers in `skills/genre-research/testdata/`, cut down to
  a few apps and reviews. Never the network, never a real model: the model call is
  one function that the tests replace.
- Covered: reading both kinds of link; reading each source's answer; the winner and
  loser marks; the proposed set; the review mix and the 800-character cut; one app
  per batch; the retry and the untagged count; shares and the `weak` mark; the
  digest's limit of 40,000 characters; a second `run` that continues; a failed source
  that does not stop the run; the stop with no key.
- One real run on the test app with the phrase "match 3": the cost, the time, the
  size of the digest and the failed sources are written into this file under
  "Measured".
- A hand check of 50 tagged reviews of that run: it passes when at least 45 have no
  wrong tag.
- Headless checks, 3 runs: the start tokens of a session before and after the link;
  the model's skill list without `genre-research`; `/genre-research` with no link
  asks for one.

## Limits and what is ruled out

- No real income numbers: paid data services are not used. The chart place stands in.
- One country per run; the default is the US store and English reviews.
- No ad research outside the stores.
- No tracking over time. A new run replaces the old result.
- The skill decides nothing about the product. Rules need the owner's yes.
- It never starts by itself.
- **Claude reads a cut sample of reviews** — refused on token cost (D85).
- **A Claude helper reads the sample** (D85).
- **Real frames cut from every video** — about 35,000–45,000 tokens more per run, a
  new tool, and downloads that break easily (D88). To add when a run shows that the
  first seconds of a trailer matter.

## Risks

- **The sources are not official.** Google's review call and Apple's old chart feed
  can change without notice. The script names what failed; all answered on
  2026-10-10 for the test app.
- **Reviews are a biased sample.** Losers have few reviews, and angry players write
  more. Hence shares per star group and the `weak` mark.
- **The tagging model may tag badly.** The hand check of 50 reviews guards the first
  run; the price is known from the price list, the real cost from the first run.
- **The cost numbers are estimates** until that run.
