# Genre research for mobile projects

Status: confirmed by the owner 2026-10-10. Decisions:
[decision-log.md](decision-log.md), D85–D90. Steps: `TODO.md ## Now`.

## Problem

A mobile game or app is designed from the owner's idea alone. Nothing tells the
project what players of that genre love, hate and pay for. The stores hold that
knowledge in public: store pages, pictures, trailers and, above all, reviews. It is far
too much text for a Claude session to read at a fair price.

No library skill does this. The nearest, `app-store-optimization`, is about store
listing text.

## What changes

The owner types `/genre-research <store links>` with 1–3 links to App Store or Google
Play pages. One run studies about 12 apps of that genre and writes, in the project it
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
     search results for each phrase, and Apple's top-income and top-free charts of the
     link's genre;
   - marks each candidate. **Winner:** in the top-income chart of the genre, or among
     the 5 candidates with the most ratings. **Loser:** released more than 12 months
     ago, and fewer than 2,000 ratings or a score under 4.0. The rest are left out;
   - proposes a set: the links' apps, 5 winners, 5 losers;
   - prints one line per candidate, 15–20 lines: name, score, number of ratings, chart
     place, release year, mark, and whether it is in the proposed set. It writes
     `apps.json` into a new work folder and prints the folder's path.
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
     app, half with 3 stars or fewer. It returns up to 30 short theme names for this
     genre. Ten themes are always in the list: ads, prices and purchases, difficulty,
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
7. **Visuals** — art style, colours, characters, captions, how much interface the
   screenshots show, what trailers show; winners against losers.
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
- Python standard library only.
- The key is the user variable `OPENROUTER_API_KEY`, the one `judge.py` uses. With no
  key or no network the script says why and stops. Claude never reads the raw
  reviews instead (D85).
- The model is `anthropic/claude-haiku-5.5` on OpenRouter's chat endpoint, one
  constant in the script (D90).
- Work data — raw answers, reviews, tags, pictures, the digest — goes to
  `~/.claude/genre-research/<project folder>-<date>-<time>/`, outside git.

Cost, estimated 2026-10-10:

| | Tokens or money |
|---|---|
| Every session of every project | 0 |
| A `/brainstorming` session | about 45 tokens, the new paragraph |
| One run, Claude's new reading | about 43,000 tokens: 10,000 text, 22,000 screenshots, 11,000 trailer frames |
| One run, OpenRouter | about $0.10: 3,000 reviews, about 500,000 tokens in and 90,000 out |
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
- A picture costs about width × height / 750 tokens: a 392×696 screenshot about 364, a
  480×360 frame about 230.
- OpenRouter's public price list: `anthropic/claude-haiku-5.5`, $0.10 per million
  tokens in, $0.50 out. `typesafe/jev-1.13`, the model of `judge.py`, answers typed
  yes-or-no questions on its own endpoint and cannot tag text.
- This PC has `ffmpeg` and no `yt-dlp`.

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
