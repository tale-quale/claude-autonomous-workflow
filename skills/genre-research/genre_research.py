"""Genre research: finds the apps of a genre, fetches their store data, and lets a low-cost model tag the reviews.

    python genre_research.py find <link>... [--term "<phrase>"]... [--country us] [--work <folder>]
    python genre_research.py run <work folder> --apps <id>,<id>... [--add <link>...]

`find` reads each link's app in both stores, collects candidates from the similar apps,
the store search (200 results a phrase) and Apple's genre charts, and marks winners
and losers. A loser has a score under 4.0, at least one rating and more than 91 days;
a winner is in the genre's top-income chart, or the search shows it and it is no
loser. `find` proposes a set of up to 20 apps: the links, 10 chart winners, the 3
losers with the most ratings whose App Store page shows a review, and winners from
the search in the store's order. It prints at most 30 lines, writes `apps.json` into a new work folder,
~/.claude/genre-research/<project folder>-<date>-<time>/, or into `--work`.

`run` fetches the store facts, the pictures and the reviews of the chosen apps into
the work folder, then prints the number of reviews and the expected cost. Every answer
is kept, so a second `run` fetches only what is missing.

App Store reviews come from Apple's review feed. For an order whose first feed page
failed, the App Store site's review address gives the reviews instead: one call at a
time, half a second apart.

Then `run` calls the model, `anthropic/claude-haiku-5.5` on OpenRouter with its
reasoning on, with the key of the user variable OPENROUTER_API_KEY: one call names up
to 10 themes of the genre next to the 10 fixed ones, then
batches of 50 reviews, one app per batch, get their tags. Every finished batch is
kept, so a second `run` calls the model only for what is missing. The script counts
the tags as shares per app, per star group and for winners against losers, and writes
`digest.md`, at most 40,000 characters: the one text that Claude reads. With no key
`run` stops after the fetch and says so.

Python standard library only. Design: docs/epics/genre-research.md.
"""

import argparse
import concurrent.futures
import datetime
import http.client
import json
import os
import re
import statistics
import struct
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
              "Chrome/126.0 Safari/537.36")  # Google Play answers a browser only.
TIMEOUT = 60  # Seconds without a byte from the server.
WORKERS = 4  # Apps fetched at once.

LOOKUP_URL = "https://itunes.apple.com/lookup?id={ids}&country={country}"
DEVELOPER_URL = "https://itunes.apple.com/lookup?id={id}&entity=software&country={country}&limit=200"
SEARCH_URL = "https://itunes.apple.com/search?term={term}&entity=software&country={country}&limit={limit}"
CHART_URL = "https://itunes.apple.com/{country}/rss/{chart}/limit=100/genre={genre}/json"
APPLE_REVIEWS_URL = "https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={id}/sortby={sort}/json"
SITE_REVIEWS_URL = ("https://apps.apple.com/api/apps/v1/catalog/{country}/apps/{id}/reviews"
                    "?platform=web&l=en-US&offset={offset}&limit=20&sort={sort}")
PLAY_PAGE_URL = "https://play.google.com/store/apps/details?id={package}&hl=en&gl={country}"
PLAY_REVIEWS_URL = "https://play.google.com/_/PlayStoreUi/data/batchexecute?hl=en&gl={country}"
FRAME_URL = "https://i.ytimg.com/vi/{video}/{frame}.jpg"

GAMES = "6014"  # Apple's genre of all games; a game's own genres come after it.
GROSSING, FREE = "topgrossingapplications", "topfreeapplications"
LOOKUP_BATCH = 100
SEARCH_RESULTS = 200  # Asked for each phrase.
NAME_RESULTS = 25  # Asked for the name of a Google Play link's app.
LOSER_DAYS = 91
LOSER_SCORE = 4.0
LOSERS = 3  # Losers in the proposed set: those with the most ratings whose App Store page shows a review.
LOSER_PAGES = 20  # `find` reads at most so many losers' pages to find them.
SET_SIZE = 20  # Apps in the proposed set.
CHART_WINNERS = 10  # Winners of the top-income chart in the set.
MAX_LINES = 30
MAX_NAMES = 20
REVIEW_CHARS = 800
PAGE_SIZE = 50  # Reviews on one App Store page.
APPLE_SORTS = (("mostrecent", 2), ("mosthelpful", 1))  # (order, pages)
SITE_SORTS = {"mostrecent": ("recent", 5, 100), "mosthelpful": ("helpful", 3, 50)}  # (the site's order, calls, reviews)
SITE_PAUSE = 0.5  # Seconds between two calls to the site's review address.
SITE_WAIT = 5  # Seconds before a call that got HTTP 429 is asked again.
SITE_TRIES = 3  # So many answers HTTP 429 to one call end the calls of this run.
BUSY = "HTTP 429"
PLAY_SORTS = (("mostrelevant", 1), ("newest", 2))  # (order, Google's number for it)
PLAY_REVIEWS = 50  # Per order.
SCREENSHOTS = 5
FRAMES = ("hqdefault", "hq1", "hq2", "hq3")  # The trailer's cover and 3 frames from its middle.

# For the expected cost. The prices are OpenRouter's for the tagging model, per million tokens.
PRICE_IN, PRICE_OUT = 0.10, 0.50
CHARS_PER_TOKEN = 4
BATCH_SIZE = 50
BATCH_TOKENS = 700  # The instruction and the theme list of one batch.
SAMPLE_SHARE = 0.1  # The theme call reads about a tenth of the reviews once more.
TOKENS_OUT_PER_REVIEW = 190  # With the model's reasoning; measured 2026-10-11.

MODEL = "anthropic/claude-haiku-5.5"  # The tagging model, on OpenRouter.
MODEL_URL = "https://openrouter.ai/api/v1/chat/completions"
KEY_VAR = "OPENROUTER_API_KEY"
MODEL_TIMEOUT = 300  # A batch with reasoning takes up to about a minute.
MODEL_CALLS = 4  # At once.
MODEL_TRIES = 2  # A call whose answer cannot be read is tried once more.
THEME_TOKENS, TAG_TOKENS = 8000, 24000  # The most that one answer may hold, its reasoning too.
THEME_MEANS = {  # The fixed themes, and what each one covers; the model reads both.
    "ads": "advertising shown inside the app: how many ads, how long, forced ads",
    "prices and purchases": "prices, in-app purchases, having to pay to go on",
    "difficulty": "how hard or how easy the levels are",
    "bugs and crashes": "errors, freezes, crashes, things that do not work",
    "lost progress": "saved progress, items or purchases that disappeared",
    "art and visuals": "graphics, art style, animation, how the app looks",
    "story and characters": "the story, the characters, the world of the app",
    "social features": "teams, friends, chat, playing with or against other people",
    "updates and new content": "what an update changed, new levels and events, or the lack of them",
    "not like the ad": "the app is not what its own advertisement shows",
}
FIXED_THEMES = tuple(THEME_MEANS)
MAX_THEMES = 20
REASONING = {"effort": "medium"}  # The model's own reasoning. It is paid like an answer, and the tags need it (D98).
SAMPLE = 300  # Reviews that the theme call reads.
LOW_STARS = 3  # A low-star review has so many stars or fewer.
STAR_GROUPS = (("1-2", 1, 2), ("3", 3, 3), ("4-5", 4, 5))
WEAK = 20  # A group with fewer tagged reviews is marked `weak`.
GAP_ROWS = 10  # Themes in the table "Losers against winners' low-star reviews".
DIGEST_CHARS = 40_000
STORE_TEXT_CHARS = 400
LEADING_THEMES = 10  # Themes that get quotes.
QUOTES, QUOTE_CHARS = 3, 200  # Per leading theme and group; the length of one.
TOP_THEMES = 5  # Likes and dislikes of each app.
SAID = 40  # Wishes, and things that players say about themselves.
PIXELS_PER_TOKEN = 375  # A picture costs Claude about width x height / 375 tokens.
DEFAULT_PICTURE = (392, 696)  # For a picture whose size cannot be read.

PLAY_BLOCK = re.compile(r"AF_initDataCallback\(\{key: 'ds:\d+', hash: '\d+', data:(.*?), sideChannel: \{\}\}\);</script>",
                        re.S)
APPLE_DATA = re.compile(r'<script type="application/json" id="serialized-server-data">(.*?)</script>', re.S)
UNREADABLE = (ValueError, LookupError, TypeError, AttributeError)


class ResearchError(Exception):
    """The research stopped, e.g. a link is not a store page."""


class SourceError(Exception):
    """One source failed; the run goes on without it."""


class Absent(Exception):
    """The source answered that it has no such thing (HTTP 404)."""


def wait(seconds):
    """The one place that waits between two calls to the site's review address. The tests replace it."""
    time.sleep(seconds)


def http_get(url, data=None):
    """The one network call: the answer's bytes. A body makes it a POST. Tried twice."""
    site = url.startswith(SITE_REVIEWS_URL.split("{")[0])  # Its HTTP 429 is asked again by `Work.site`.
    headers = {"User-Agent": USER_AGENT}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded;charset=UTF-8"
    for attempt in range(2):
        if attempt:
            time.sleep(2)
        try:
            request = urllib.request.Request(url, data=data, headers=headers)
            with urllib.request.urlopen(request, timeout=TIMEOUT) as reply:
                return reply.read()
        except urllib.error.HTTPError as error:
            if error.code == 404:
                raise Absent(url)
            problem = f"HTTP {error.code}"
            if error.code < 500 and (error.code != 429 or site):
                break
        except (OSError, http.client.HTTPException) as error:
            problem = str(error) or type(error).__name__
    raise SourceError(problem)


class Work:
    """The work folder. It keeps every answer, so nothing is fetched twice."""

    def __init__(self, folder, fetch=None):
        self.folder = Path(folder)
        self.fetch = fetch or http_get
        self.fetched = 0
        self.failed = []
        self.kinds = []  # (kind, problem, app id) of each failed source, for the report.
        self.lock = threading.Lock()
        self.site_lock = threading.Lock()  # The site's review address is asked one call at a time.
        self.site_asked = False
        self.site_closed = False  # After 3 answers HTTP 429 to one call.

    def fail(self, source, problem, held=None):
        """`source` is the source's name, or (name, kind, app id) when every app has such a source.

        With `held`, the failure goes to that list and not into the report: the caller decides.
        """
        if held is not None:
            held.append((source, problem))
            return
        name, kind, app = source if isinstance(source, tuple) else (source, source, None)
        with self.lock:
            self.failed.append(f"{name} ({problem})")
            self.kinds.append((kind, problem, app))

    def order_failed(self, ids):
        """Puts the failed sources in the order of the apps: the apps are fetched at once, so they fail in any order."""
        place = {app_id: number for number, app_id in enumerate(ids, 1)}
        pairs = sorted(zip(self.failed, self.kinds), key=lambda pair: place.get(pair[1][2], 0))
        self.failed, self.kinds = [name for name, _ in pairs], [kind for _, kind in pairs]

    def get(self, name, url, source, data=None, held=None):
        """The saved answer `name`, fetched first when it is missing. None when the source failed or has no such thing."""
        path = self.folder / name
        absent = path.with_name(path.name + ".absent")
        if path.is_file():
            return path.read_bytes()
        if absent.exists():
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.lock:
            self.fetched += 1
        try:
            answer = self.fetch(url, data)
        except Absent:
            absent.touch()
            return None
        except SourceError as error:
            self.fail(source, str(error), held)
            return None
        temp = path.with_name(path.name + ".tmp")
        temp.write_bytes(answer)
        os.replace(temp, path)
        return answer

    def read(self, name, url, source, reader, data=None, held=None):
        """The answer as `reader` reads it. An answer that cannot be read is a failed source, set aside as `.bad`."""
        answer = self.get(name, url, source, data, held)
        if answer is None:
            return None
        try:
            return reader(answer)
        except SourceError as error:
            problem = str(error)
        except UNREADABLE:
            problem = "the answer cannot be read"
        os.replace(self.folder / name, self.folder / (name + ".bad"))
        self.fail(source, problem, held)
        return None

    def site(self, name, url, source, reader, held):
        """`read` for the App Store site's review address; a failure goes to `held`.

        The calls go one at a time, half a second apart. A call that gets HTTP 429 is
        asked again after 5 seconds. After 3 such answers to one call the address is
        asked no more in this run, and every answer that is still missing has failed.
        """
        with self.site_lock:
            for attempt in range(SITE_TRIES):
                failed = []
                if not (self.folder / name).is_file():
                    if self.site_closed:
                        failed.append((source, BUSY))
                        break
                    if attempt or self.site_asked:
                        wait(SITE_WAIT if attempt else SITE_PAUSE)
                    self.site_asked = True
                found = self.read(name, url, source, reader, held=failed)
                if not failed or failed[0][1] != BUSY:
                    break
            else:
                self.site_closed = True
        held.extend(failed)
        return None if failed else found

    def write_json(self, name, value):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_name(path.name + ".tmp")
        temp.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        os.replace(temp, path)


def default_work(now, project=None, home=None):
    """~/.claude/genre-research/<project folder>-<date>-<time>."""
    project = Path(project or Path.cwd()).name or "project"
    return Path(home or Path.home()) / ".claude" / "genre-research" / f"{project}-{now:%Y-%m-%d-%H%M%S}"


def read_link(link):
    """("apple", id) or ("google", package) of a store link. Any other text stops the research."""
    parts = urllib.parse.urlsplit(link.strip())
    host = (parts.hostname or "").lower()
    if host in ("apps.apple.com", "itunes.apple.com") and "/app/" in parts.path:
        found = re.search(r"/id(\d+)$", parts.path.rstrip("/"))
        if found:
            return "apple", found.group(1)
    if host == "play.google.com" and parts.path.rstrip("/") == "/store/apps/details":
        package = urllib.parse.parse_qs(parts.query).get("id", [""])[0]
        if re.fullmatch(r"[\w.]+", package):
            return "google", package
    raise ResearchError(f"Not an App Store or Google Play app page: {link}")


def at(value, *path):
    """value[a][b]... or None when a step is not there."""
    for step in path:
        try:
            value = value[step]
        except (LookupError, TypeError):
            return None
    return value


def day(seconds):
    """YYYY-MM-DD of a Unix time; None for no time."""
    if not isinstance(seconds, (int, float)):
        return None
    return datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).date().isoformat()


def plain(text):
    """Store text without its HTML tags."""
    text = re.sub(r"<br\s*/?>", "\n", text or "")
    return re.sub(r"<[^>]+>", "", text)


def cut(text):
    """A review of at most 800 characters."""
    return text.strip()[:REVIEW_CHARS]


# --- Reading each source's answer ---

def read_lookup(answer):
    """The apps of an iTunes lookup or search answer, as Apple gives them."""
    return [result for result in json.loads(answer)["results"] if result.get("kind") == "software"]


def read_developer(answer):
    """How many apps the developer has in the App Store."""
    return sum(1 for result in json.loads(answer)["results"] if result.get("wrapperType") == "software")


def genres_of(result):
    """[[genre id, name]] whose charts fit the app: a game's own genres, else the first genre."""
    pairs = [[str(number), name] for number, name in zip(result.get("genreIds", []), result.get("genres", []))]
    if str(result.get("primaryGenreId")) == GAMES:
        return [pair for pair in pairs if pair[0] != GAMES] or pairs[:1]
    return pairs[:1]


def apple_app(result):
    """A candidate from Apple's record of an app."""
    return {"id": str(result["trackId"]), "apple": str(result["trackId"]), "package": None,
            "bundle": result.get("bundleId"), "name": result.get("trackName", ""),
            "developer": result.get("artistName", ""), "score": round(result.get("averageUserRating") or 0, 2),
            "ratings": result.get("userRatingCount") or 0, "released": (result.get("releaseDate") or "")[:10],
            "genres": genres_of(result), "page": (result.get("trackViewUrl") or "").split("?")[0]}


def read_chart(answer):
    """The app ids of a chart, first place first."""
    entries = json.loads(answer)["feed"].get("entry", [])
    entries = [entries] if isinstance(entries, dict) else entries
    return [entry["id"]["attributes"]["im:id"] for entry in entries]


def read_apple_page(answer):
    """The similar apps, the in-app purchases, the subtitle and the number of shown reviews of an App Store page."""
    page = json.loads(APPLE_DATA.search(answer.decode("utf-8", errors="replace")).group(1))["data"][0]["data"]
    shelves = page.get("shelfMapping") or {}
    purchases = []
    for item in at(shelves, "information", "items") or []:
        pairs = [pair for pair in item.get("items") or [] if pair.get("$kind") == "textPair"]
        if pairs and all(re.search(r"\d", pair.get("trailingText") or "") for pair in pairs):
            purchases = [[pair.get("leadingText", ""), pair["trailingText"]] for pair in pairs]
    return {"similar": [str(item["adamId"]) for item in at(shelves, "similarItems", "items") or []],
            "purchases": purchases, "subtitle": at(page, "lockup", "subtitle") or "",
            "reviews": len(at(shelves, "allProductReviews", "items") or [])}


def read_play_page(answer):
    """The facts of a Google Play app page."""
    for raw in PLAY_BLOCK.findall(answer.decode("utf-8", errors="replace")):
        try:
            record = at(json.loads(raw), 1, 2)
        except ValueError:
            continue
        if isinstance(record, list) and isinstance(at(record, 77, 0), str):
            price = at(record, 57, 0, 0, 0, 0, 1, 0, 0)
            return {"package": record[77][0], "name": at(record, 0, 0) or "", "developer": at(record, 68, 0) or "",
                    "summary": plain(at(record, 73, 0, 1)), "text": plain(at(record, 72, 0, 1)),
                    "installs": at(record, 13, 0), "score": round(at(record, 51, 0, 1) or 0, 2),
                    "ratings": at(record, 51, 2, 1) or 0, "purchases": at(record, 19, 0),
                    "price": price / 1_000_000 if isinstance(price, (int, float)) else None,
                    "age": at(record, 9, 0), "released": day(at(record, 10, 1, 0)),
                    "updated": day(at(record, 145, 0, 1, 0)), "genre": at(record, 79, 0, 0, 0),
                    "icon": at(record, 95, 0, 3, 2),
                    "screenshots": [at(shot, 3, 2) for shot in at(record, 78, 0) or [] if at(shot, 3, 2)],
                    "video": at(record, 100, 0, 0, 2)}
    raise ValueError("no app record")


def read_apple_reviews(answer):
    """The reviews of one App Store page."""
    entries = json.loads(answer)["feed"].get("entry", [])
    entries = [entries] if isinstance(entries, dict) else entries
    return [{"id": entry["id"]["label"], "stars": int(entry["im:rating"]["label"]),
             "date": entry["updated"]["label"][:10], "thumbs": int(at(entry, "im:voteSum", "label") or 0),
             "text": cut(f"{entry['title']['label']}\n{entry['content']['label']}")}
            for entry in entries if "im:rating" in entry]


def read_first_apple_reviews(answer):
    """The first page of an app that has written reviews. Apple's feed sometimes answers with no reviews at all."""
    reviews = read_apple_reviews(answer)
    if not reviews:
        raise SourceError("the answer holds no reviews")
    return reviews


def read_site_reviews(answer):
    """(the reviews, the next answer's offset or None) of one answer of the App Store site's review address."""
    page = json.loads(answer)
    reviews = [{"id": entry["id"], "stars": int(entry["attributes"]["rating"]), "date": entry["attributes"]["date"][:10],
                "thumbs": None,  # The address gives no thumbs-up count.
                "text": cut(f"{entry['attributes'].get('title') or ''}\n{entry['attributes']['review']}")}
               for entry in page["data"]]
    more = re.search(r"[?&]offset=(\d+)", page.get("next") or "")
    return reviews, int(more.group(1)) if more else None


def read_first_site_reviews(answer):
    """The first answer for an app that has written reviews."""
    reviews, more = read_site_reviews(answer)
    if not reviews:
        raise SourceError("the answer holds no reviews")
    return reviews, more


def play_reviews_body(package, order, count=PLAY_REVIEWS):
    """The body of Google Play's review call."""
    inner = json.dumps([None, [2, order, [count, None, None], None, [None, None]], [package, 7]], separators=(",", ":"))
    outer = json.dumps([[["oCPfdb", inner, None, "generic"]]], separators=(",", ":"))
    return urllib.parse.urlencode({"f.req": outer}).encode("ascii")


def read_play_reviews(answer):
    """The reviews of one Google Play answer."""
    text = answer.decode("utf-8", errors="replace")
    outer = json.JSONDecoder().raw_decode(text[text.index("["):])[0]
    payload = json.loads(outer[0][2]) if outer[0][2] else []
    return [{"id": review[0], "stars": review[2], "date": day(at(review, 5, 0)), "thumbs": review[6] or 0,
             "text": cut(review[4] or "")} for review in at(payload, 0) or []]


def mix(app, groups):
    """One list of an app's reviews from (store, order, reviews, limit) groups; a review seen before is left out."""
    seen, mixed = set(), []
    for store, order, reviews, limit in groups:
        for review in reviews[:limit]:
            if review["text"] and (store, review["id"]) not in seen:
                seen.add((store, review["id"]))
                mixed.append({"app": app, "store": store, "order": order, **review})
    return mixed


def by_source(reviews):
    """How many of an app's reviews came from Apple's feed, from the App Store web page and from Google Play."""
    count = {"feed": 0, "web": 0, "Google Play": 0}
    for review in reviews:
        web = review["order"].startswith("web-")
        count["Google Play" if review["store"] == "Google Play" else "web" if web else "feed"] += 1
    return count


# --- find ---

def link_app(work, link, country):
    """The app of a link, read in both stores. An app found in one store only stays in."""
    store, key = read_link(link)
    if store == "apple":
        results = work.read(f"raw/{key}/lookup.json", LOOKUP_URL.format(ids=key, country=country),
                            f"App Store lookup of {key}", read_lookup)
        if not results:
            raise ResearchError(f"The App Store gave no app for {link}")
        app = apple_app(results[0])
        play = app["bundle"] and work.read(f"raw/{key}/play-page.html",
                                           PLAY_PAGE_URL.format(package=app["bundle"], country=country.upper()),
                                           f"Google Play page of {app['name']}", read_play_page)
        if play:
            app["package"] = play["package"]
        return app
    play = work.read(f"raw/link-{key}.html", PLAY_PAGE_URL.format(package=key, country=country.upper()),
                     f"Google Play page of {key}", read_play_page)
    if not play:
        raise ResearchError(f"Google Play gave no app for {link}")
    term = urllib.parse.quote_plus(play["name"])
    results = work.read(f"raw/link-{key}-search.json",
                        SEARCH_URL.format(term=term, country=country, limit=NAME_RESULTS),
                        f"App Store search for {play['name']}", read_lookup) or []

    def same(result):
        return (result.get("bundleId") or "").lower() == key.lower() or \
            (result.get("trackName") or "").casefold() == play["name"].casefold()
    twin = next((result for result in results if same(result)), None)
    if twin:
        return {**apple_app(twin), "package": key}
    return {"id": key, "apple": None, "package": key, "bundle": None, "name": play["name"],
            "developer": play["developer"], "score": play["score"], "ratings": play["ratings"],
            "released": play["released"] or "", "genres": [], "page": ""}


def mark_of(app, grossing, today):
    """`winner`, `loser` or nothing.

    A winner is in the genre's top-income chart. A loser has a score under 4.0, at
    least one rating, and was released more than 91 days ago. Any other app that the
    search shows for a phrase is a winner too.
    """
    if app["id"] in grossing:
        return "winner"
    try:
        age = (today - datetime.date.fromisoformat(app["released"])).days
    except ValueError:
        age = 0
    if age > LOSER_DAYS and app["ratings"] > 0 and app["score"] < LOSER_SCORE:
        return "loser"
    return "winner" if any(source.startswith("search: ") for source in app["found_by"]) else ""


def propose(links, candidates):
    """The lines to show, at most 30: the proposed set of up to 20 apps, then spare winners.

    The set: the links' apps; 10 winners of the top-income chart, first those that a
    phrase or the similar apps found, by chart place, since a chart holds the whole
    store genre; the 3 losers with the most ratings; then winners from the search in
    the store's order. The spare winners come from the chart and from the search in turn.
    """
    def chart_only(app):
        return all(source == "chart" for source in app["found_by"])
    winners = [app for app in candidates if app["mark"] == "winner"]
    chart = sorted((app for app in winners if app.get("chart")), key=lambda app: (chart_only(app), app["chart"][0]))
    search = sorted((app for app in winners if app.get("search")), key=lambda app: app["search"])
    losers = sorted((app for app in candidates if app["mark"] == "loser"), key=lambda app: -app["ratings"])
    shown, taken = [], set()

    def take(app, proposed, by_search=False):
        if app["id"] not in taken:
            taken.add(app["id"])
            shown.append(dict(app, proposed=proposed, by_search=by_search))
    for app in links + chart[:CHART_WINNERS] + losers[:LOSERS]:
        if len(shown) < SET_SIZE:
            take(app, True)
    for app in search:
        if len(shown) < SET_SIZE:
            take(app, True, True)
    spare_chart = [app for app in chart if app["id"] not in taken]
    spare_search = [app for app in search if app["id"] not in taken]
    for number in range(max(len(spare_chart), len(spare_search))):
        for spare, by_search in ((spare_chart, False), (spare_search, True)):
            if number < len(spare) and len(shown) < MAX_LINES:
                take(spare[number], False, by_search)
    return shown


def place_of(app):
    """The app's place in the top-income chart, in the search, or in the top-free chart."""
    return f"#{app['chart'][0]} {app['chart'][1]}" if app.get("chart") and not app.get("by_search") else \
        f"search #{app['search']}" if app.get("search") else \
        f"free #{app['free'][0]} {app['free'][1]}" if app.get("free") else "-"


def line_of(app):
    """One candidate line: id, name, score, ratings, chart place or search place, release year, mark, set."""
    chart = place_of(app)
    part = "link" if app.get("link") else "yes" if app.get("proposed") else "no"
    return (f"{app['id']:<12} {app['name'][:32]:<32} {app['score']:>4.1f} {app['ratings']:>10,}  {chart:<18} "
            f"{app['released'][:4] or '-':<4}  {app['mark'] or '-':<6}  {part}")


def failed_line(work):
    """The failed sources. Sources of one kind and one reason of several apps are named once, with the number of apps."""
    if not work.failed:
        return "failed sources: none"
    apps = {}
    for kind, problem, app in work.kinds:
        apps.setdefault((kind, problem), set()).add(app)
    parts = []
    for name, (kind, problem, _) in zip(work.failed, work.kinds):
        count = len(apps[kind, problem])
        part = name if count < 2 else f"{kind} of {count} apps ({problem})"
        if part not in parts:
            parts.append(part)
    more = f"; and {len(parts) - MAX_NAMES} more" if len(parts) > MAX_NAMES else ""
    return f"failed sources: {len(work.failed)}: " + "; ".join(parts[:MAX_NAMES]) + more


def find(links, terms, country, folder, today, out=print, fetch=None):
    """Finds the candidates of the links' genre, writes apps.json into the work folder and prints the lines."""
    for link in links:
        read_link(link)  # A wrong link stops the research before anything is fetched.
    work = Work(folder, fetch)
    link_apps = [dict(link_app(work, link, country), link=True) for link in links]
    found, sources, wanted, searched = {}, {}, [], {}

    def note(app_id, source):
        if source not in sources.setdefault(app_id, []):
            sources[app_id].append(source)

    for app in link_apps:
        page = app["page"] and work.read(f"raw/{app['id']}/apple-page.html", app["page"],
                                         f"App Store page of {app['name']}", read_apple_page)
        for similar in (page or {}).get("similar", []):
            note(similar, "similar")
            wanted.append(similar)
    for number, term in enumerate(terms, 1):
        url = SEARCH_URL.format(term=urllib.parse.quote_plus(term), country=country, limit=SEARCH_RESULTS)
        results = work.read(f"raw/search-{number}.json", url, f'App Store search for "{term}"', read_lookup) or []
        for place, result in enumerate(results, 1):
            app_id = str(result["trackId"])
            found.setdefault(app_id, apple_app(result))
            note(app_id, f"search: {term}")
            searched[app_id] = min(place, searched.get(app_id, place))  # The best place in any phrase.
    genres = []
    for app in link_apps:
        genres += [genre for genre in app["genres"] if genre not in genres]
    grossing, free = {}, {}
    for genre, name in genres:
        for chart, places, label in ((GROSSING, grossing, "top-income"), (FREE, free, "top-free")):
            ids = work.read(f"raw/chart-{chart}-{genre}.json", CHART_URL.format(country=country, chart=chart, genre=genre),
                            f"App Store {label} chart of {name}", read_chart) or []
            for place, app_id in enumerate(ids, 1):
                if app_id not in places or place < places[app_id][0]:
                    places[app_id] = [place, name]
                note(app_id, "chart")
                wanted.append(app_id)
    missing = [app_id for app_id in dict.fromkeys(wanted) if app_id not in found]
    for number, start in enumerate(range(0, len(missing), LOOKUP_BATCH), 1):
        ids = ",".join(missing[start:start + LOOKUP_BATCH])
        for result in work.read(f"raw/lookup-{number}.json", LOOKUP_URL.format(ids=ids, country=country),
                                f"App Store lookup, part {number}", read_lookup) or []:
            found.setdefault(str(result["trackId"]), apple_app(result))

    taken = {app["id"] for app in link_apps}
    candidates = [app for app_id, app in found.items() if app_id not in taken]
    for app in link_apps + candidates:
        app["found_by"] = sources.get(app["id"], [])
        app["chart"], app["free"], app["search"] = grossing.get(app["id"]), free.get(app["id"]), searched.get(app["id"])
        app["mark"] = mark_of(app, grossing, today)

    # The 3 losers with the most ratings stay. One whose App Store page shows no review has nothing to read:
    # it is left out, and the next one takes its place.
    losers = sorted((app for app in candidates if app["mark"] == "loser"), key=lambda app: -app["ratings"])
    kept, silent = set(), set()
    for app in losers[:LOSER_PAGES]:
        if len(kept) == LOSERS:
            break
        page = app["page"] and work.read(f"raw/{app['id']}/apple-page.html", app["page"],
                                         f"App Store page of {app['name']}", read_apple_page)
        # A page that cannot be read: the loser stays in.
        (silent if page and not page["reviews"] else kept).add(app["id"])
    beyond = {app["id"] for app in losers} - kept - silent
    candidates = [app for app in candidates if app["id"] not in silent | beyond]
    shown = propose(link_apps, candidates)
    work.write_json("apps.json", {"country": country, "date": today.isoformat(), "links": list(links),
                                  "terms": list(terms), "genres": genres, "grossing": grossing,
                                  "failed": work.failed, "apps": shown})
    out(f"work folder: {work.folder}")
    count = {mark: sum(1 for app in candidates if app["mark"] == mark) for mark in ("winner", "loser")}
    left = [f"{len(silent)} with no written review"] if silent else []
    left += [f"{len(beyond)} beyond the {LOSERS} with the most ratings"] if beyond else []
    out(f"genres: {', '.join(name for _, name in genres) or 'none'}; candidates: {len(candidates)}, "
        f"{count['winner']} winners, {count['loser']} losers" + (f" (left out: {', '.join(left)})" if left else "")
        + "; set: link, yes or no")
    for app in shown:
        out(line_of(app))
    out(failed_line(work))


# --- run ---

def picture(work, name, url, source):
    """The picture's path inside the work folder, or None."""
    return name if work.get(name, url, source) is not None else None


def site_reviews(work, key, country, order, written, source):
    """(the reviews, the failures, whether every answer came) of one order from the App Store site's review address."""
    sort, calls, _ = SITE_SORTS[order]
    reviews, failed, offset = [], [], 0
    for number in range(1, calls + 1):
        url = SITE_REVIEWS_URL.format(country=country, id=key, offset=offset, sort=sort)
        reader = read_first_site_reviews if written and number == 1 else read_site_reviews
        found = work.site(f"raw/{key}/web-reviews-{order}-{number}.json", url,
                          source("App Store web reviews", f", {order} call {number}"), reader, failed)
        if found is None:
            return reviews, failed, False
        reviews += found[0]
        offset = found[1]
        if offset is None:
            break
    return reviews, failed, True


def fetch_app(work, app, country):
    """Fetches one app: its facts in both stores, its pictures and its reviews. Returns (facts, reviews)."""
    key, name = app["id"], app["name"]
    facts = {"id": key, "name": name, "mark": app.get("mark", ""), "link": bool(app.get("link")), "stores": [],
             "apple": None, "google": None, "pictures": [], "trailer": []}
    groups, package, icon, shots, written = [], app.get("package"), None, [], False

    def source(kind, detail=""):
        """The source's name for the report, its kind and its app."""
        return f"{kind} of {name}{detail}", kind, key
    if app.get("apple"):
        results = work.read(f"raw/{key}/lookup.json", LOOKUP_URL.format(ids=key, country=country),
                            source("App Store lookup"), read_lookup)
        if results:
            result = results[0]
            page = work.read(f"raw/{key}/apple-page.html", (result.get("trackViewUrl") or "").split("?")[0],
                             source("App Store page"), read_apple_page) or {}
            developer = result.get("artistId") and work.read(
                f"raw/{key}/developer.json", DEVELOPER_URL.format(id=result["artistId"], country=country),
                source("App Store developer"), read_developer)
            size = result.get("fileSizeBytes")
            facts["apple"] = {
                "title": result.get("trackName", ""), "subtitle": page.get("subtitle", ""),
                "text": result.get("description", ""), "developer": result.get("artistName", ""),
                "developer_apps": developer or None, "price": result.get("formattedPrice"),
                "purchases": page.get("purchases", []), "released": (result.get("releaseDate") or "")[:10],
                "updated": (result.get("currentVersionReleaseDate") or "")[:10],
                "size_mb": round(int(size) / 1_000_000) if size else None,
                "age": result.get("contentAdvisoryRating"), "score": round(result.get("averageUserRating") or 0, 2),
                "ratings": result.get("userRatingCount") or 0, "genres": result.get("genres", [])}
            facts["stores"].append("App Store")
            package = package or result.get("bundleId")
            icon, shots = result.get("artworkUrl100"), result.get("screenshotUrls") or []
            # The page shows a few reviews when the app has written ones. Without the page the ratings decide.
            written = bool(page["reviews"]) if page else bool(result.get("userRatingCount"))
        for order, pages in APPLE_SORTS:
            reviews, held = [], []  # `held`: the failure of the order's first feed page.
            # An order that has reviews from the site is not asked again, neither the feed nor the site.
            if not (work.folder / f"raw/{key}/web-reviews-{order}-1.json").is_file():
                for number in range(1, pages + 1):
                    url = APPLE_REVIEWS_URL.format(country=country, page=number, id=key, sort=order)
                    reader = read_first_apple_reviews if written and number == 1 else read_apple_reviews
                    found = work.read(f"raw/{key}/apple-reviews-{order}-{number}.json", url,
                                      source("App Store reviews", f", {order} page {number}"), reader,
                                      held=held if number == 1 else None) or []
                    reviews += found
                    if len(found) < PAGE_SIZE:
                        break
                if not held:
                    groups.append(("App Store", order, reviews, pages * PAGE_SIZE))
                    continue
            # The order's first feed page failed, now or in an earlier run: the site gives the order.
            reviews, failed, whole = site_reviews(work, key, country, order, written, source)
            for failure in ([] if whole else held + failed):
                work.fail(*failure)
            groups.append(("App Store", "web-" + order, reviews, SITE_SORTS[order][2]))
    play = package and work.read(f"raw/{key}/play-page.html",
                                 PLAY_PAGE_URL.format(package=package, country=country.upper()),
                                 source("Google Play page"), read_play_page)
    if play:
        facts["google"] = {field: play[field] for field in (
            "package", "name", "summary", "text", "developer", "installs", "price", "purchases", "released",
            "updated", "age", "score", "ratings", "genre")}
        facts["stores"].append("Google Play")
        if not facts["apple"]:
            icon = play["icon"] and play["icon"] + "=s100-rj"
            shots = [shot + "=h392-rj" for shot in play["screenshots"]]
        for number, frame in enumerate(FRAMES if play["video"] else ()):
            facts["trailer"].append(picture(work, f"pictures/{key}/trailer-{number}.jpg",
                                            FRAME_URL.format(video=play["video"], frame=frame),
                                            (f"trailer frame {number} of {name}", "trailer frame", key)))
        for order, number in PLAY_SORTS:
            reviews = work.read(f"raw/{key}/play-reviews-{order}.txt", PLAY_REVIEWS_URL.format(country=country),
                                source("Google Play reviews", f", {order}"), read_play_reviews,
                                play_reviews_body(play["package"], number)) or []
            groups.append(("Google Play", order, reviews, PLAY_REVIEWS))
    for number, url in enumerate([icon] + shots[:SCREENSHOTS]):
        if url:
            suffix = Path(urllib.parse.urlsplit(url).path).suffix.lower()
            suffix = suffix if suffix in (".jpg", ".jpeg", ".png", ".webp") else ".jpg"
            label = "icon" if number == 0 else f"screenshot-{number}"
            facts["pictures"].append(picture(work, f"pictures/{key}/{label}{suffix}", url,
                                             (f"{label} of {name}", "screenshot" if number else "icon", key)))
    facts["pictures"] = [path for path in facts["pictures"] if path]
    facts["trailer"] = [path for path in facts["trailer"] if path]
    reviews = mix(key, groups)
    facts["reviews"], facts["reviews_by_source"] = len(reviews), by_source(reviews)
    return facts, reviews


def expected_cost(reviews):
    """Dollars for tagging the reviews: an estimate from their length, before any model call."""
    count = sum(len(batch) for batch in reviews)
    chars = sum(len(review["text"]) for batch in reviews for review in batch)
    batches = sum(-(-len(batch) // BATCH_SIZE) for batch in reviews)
    tokens_in = chars / CHARS_PER_TOKEN * (1 + SAMPLE_SHARE) + batches * BATCH_TOKENS
    return (tokens_in * PRICE_IN + count * TOKENS_OUT_PER_REVIEW * PRICE_OUT) / 1_000_000


def gather(folder, ids, links=(), out=print, fetch=None, today=None):
    """Fetches the chosen apps into the work folder and prints the number of reviews and the expected cost.

    Returns (the work folder, the plan of apps.json, [(facts, reviews)] of the chosen apps).
    """
    work = Work(folder, fetch)
    try:
        plan = json.loads((work.folder / "apps.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ResearchError(f"{work.folder} holds no apps.json. Run `find` first.")
    known = {app["id"]: app for app in plan["apps"]}
    unknown = [app_id for app_id in ids if app_id not in known]
    if unknown:
        raise ResearchError(f"apps.json holds no app with the id {', '.join(unknown)}. Name another app with --add <link>.")
    for link in links:
        read_link(link)
    chosen = [known[app_id] for app_id in dict.fromkeys(ids)]
    country = plan["country"]
    for link in links:
        app = link_app(work, link, country)
        if app["id"] not in known:
            app["found_by"], app["added"], app["chart"] = ["added"], True, plan["grossing"].get(app["id"])
            app["mark"] = mark_of(app, plan["grossing"], today or datetime.date.today())
            known[app["id"]] = app
            plan["apps"].append(app)
            work.write_json("apps.json", plan)
        if known[app["id"]] not in chosen:
            chosen.append(known[app["id"]])
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        fetched = list(pool.map(lambda app: fetch_app(work, app, country), chosen))
    work.order_failed([app["id"] for app in chosen])
    for facts, reviews in fetched:
        work.write_json(f"reviews/{facts['id']}.json", reviews)
    work.write_json("facts.json", {"country": country, "failed": work.failed, "apps": [facts for facts, _ in fetched]})

    def names(store):
        only = [facts["name"] for facts, _ in fetched if facts["stores"] == [store]]
        return f", {store} only {len(only)}: {', '.join(only[:MAX_NAMES])}" if only else ""
    both = sum(1 for facts, _ in fetched if len(facts["stores"]) == 2)
    none = [facts["name"] for facts, _ in fetched if not facts["stores"]]
    out(f"apps: {len(fetched)}, both stores {both}{names('App Store')}{names('Google Play')}"
        + (f", no store answered {len(none)}: {', '.join(none[:MAX_NAMES])}" if none else ""))
    out(f"pictures: {sum(len(facts['pictures']) for facts, _ in fetched)}, "
        f"trailer frames: {sum(len(facts['trailer']) for facts, _ in fetched)}")
    out(f"fetched now: {work.fetched} requests")
    out(failed_line(work))
    total = sum(len(reviews) for _, reviews in fetched)
    count = {name: sum(facts["reviews_by_source"][name] for facts, _ in fetched) for name in ("feed", "web", "Google Play")}
    out(f"reviews: {total:,} from {sum(1 for _, reviews in fetched if reviews)} apps: feed {count['feed']:,}, "
        f"web {count['web']:,}, Google Play {count['Google Play']:,}; "
        f"expected cost: about ${expected_cost([reviews for _, reviews in fetched]):.2f}")
    return work, plan, fetched


# --- The model: themes and tags ---

def read_key():
    """The OpenRouter key of the user, or None."""
    return os.environ.get(KEY_VAR) or None


def ask_model(key, prompt, max_tokens):
    """The one model call: (the answer's text, the tokens in, the tokens out, the cost in dollars).

    The model reasons before it answers (`REASONING`): without it about half of the
    reviews got a wrong tag. Its reasoning is paid like an answer and counts in
    `max_tokens`, so the limits are wide: with 600 tokens the theme call gave no text.
    """
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
                       "temperature": 0, "usage": {"include": True}, "reasoning": REASONING}).encode("utf-8")
    request = urllib.request.Request(MODEL_URL, data=body, headers={"Authorization": f"Bearer {key}",
                                                                    "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=MODEL_TIMEOUT) as reply:
            answer = json.loads(reply.read())
        if answer.get("error"):  # OpenRouter can name an error in an answer with HTTP 200.
            raise SourceError(f"the model answers an error: {one_line(str(at(answer, 'error', 'message')))[:100]}")
        usage = answer.get("usage") or {}
        tokens_in, tokens_out = usage.get("prompt_tokens") or 0, usage.get("completion_tokens") or 0
        cost = usage.get("cost")
        if not isinstance(cost, (int, float)):  # The price list, when the answer names no cost.
            cost = (tokens_in * PRICE_IN + tokens_out * PRICE_OUT) / 1_000_000
        text = answer["choices"][0]["message"]["content"]
        if not isinstance(text, str) or not text.strip():
            raise SourceError(f"the model gave no text (it stopped for: {answer['choices'][0].get('finish_reason')})")
        return text, tokens_in, tokens_out, cost
    except urllib.error.HTTPError as error:
        raise SourceError(f"the model answers HTTP {error.code}")
    except (OSError, http.client.HTTPException) as error:
        raise SourceError(f"the model does not answer: {str(error) or type(error).__name__}")
    except UNREADABLE:
        raise SourceError("the model's answer cannot be read")


class Usage:
    """What the model calls of this work folder cost, in all and in this run. Kept in tags/usage.json."""

    def __init__(self, work):
        self.work, self.now = work, {"calls": 0, "tokens_in": 0, "tokens_out": 0, "cost": 0.0}
        try:
            self.all = json.loads((work.folder / "tags" / "usage.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.all = dict(self.now)

    def add(self, tokens_in, tokens_out, cost):
        with self.work.lock:
            for total in (self.now, self.all):
                total["calls"] += 1
                total["tokens_in"] += tokens_in
                total["tokens_out"] += tokens_out
                total["cost"] += cost
            self.work.write_json("tags/usage.json", self.all)


def one_line(text):
    return " / ".join(part.strip() for part in text.splitlines() if part.strip())


def review_lines(reviews):
    """The reviews as the model reads them: one numbered line each."""
    return "\n".join(f"#{number} | {review['stars']} stars | {one_line(review['text'])}"
                     for number, review in enumerate(reviews, 1))


def read_list(answer):
    """The JSON list of a model's answer, whatever stands around it."""
    return json.JSONDecoder().raw_decode(answer[answer.index("["):])[0]


def sample(fetched):
    """About 300 reviews for the theme call: the same number from each app, half with 3 stars or fewer."""
    with_reviews = [reviews for _, reviews in fetched if reviews]
    quota = max(2, SAMPLE // max(1, len(with_reviews)))
    chosen = []
    for reviews in with_reviews:
        low = [review for review in reviews if review["stars"] <= LOW_STARS]
        high = [review for review in reviews if review["stars"] > LOW_STARS]
        part = low[:quota // 2] + high[:quota - quota // 2]
        rest = low[quota // 2:] + high[quota - quota // 2:]  # When one half is short, the other fills it.
        chosen += part + rest[:quota - len(part)]
    return chosen


def themes_prompt(reviews):
    known = "\n".join(f"- {theme}: {THEME_MEANS[theme]}" for theme in FIXED_THEMES)
    return (f"Below are {len(reviews)} store reviews of mobile apps of one genre. Name the themes that the players "
            f"write about: what they like, dislike, ask for, or leave the app for.\n"
            f"These themes are known already:\n{known}\n"
            f"Give at most {MAX_THEMES - len(FIXED_THEMES)} more themes of this genre, the ones that the most reviews "
            f"name. Each is 1 to 4 words, lower case, and clear without an explanation. Each must be clearly apart from "
            f"the known themes and from the other new ones: never a part or a kind of another theme, such as "
            f'"ad length" next to "ads". Fewer themes are better than themes that overlap. '
            f"Answer with one JSON array of strings and nothing else.\n\n{review_lines(reviews)}")


def read_themes(answer):
    """The fixed themes, then the model's own, at most 30 in all."""
    themes = list(FIXED_THEMES)
    for name in read_list(answer):
        name = one_line(name).strip().lower()[:40] if isinstance(name, str) else ""
        if name and name not in themes and len(themes) < MAX_THEMES:
            themes.append(name)
    return themes


def find_themes(work, fetched, key, model, usage):
    """The themes of this genre: one model call, tried once more when its answer cannot be read. Saved."""
    try:
        return json.loads((work.folder / "tags" / "themes.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    prompt = themes_prompt(sample(fetched))
    for _ in range(MODEL_TRIES):
        try:
            answer, tokens_in, tokens_out, cost = model(key, prompt, THEME_TOKENS)
            usage.add(tokens_in, tokens_out, cost)
            themes = read_themes(answer)
        except SourceError as error:
            problem = str(error)
            continue
        except UNREADABLE:
            problem = "the model's answer cannot be read"
            continue
        work.write_json("tags/themes.json", themes)
        return themes
    raise ResearchError(f"the theme call failed: {problem}. Nothing is tagged; the fetched data stays for the next `run`.")


def tags_prompt(name, reviews, themes):
    numbered = "\n".join(f"{number} {theme}" + (f": {THEME_MEANS[theme]}" if theme in THEME_MEANS else "")
                         for number, theme in enumerate(themes, 1))
    return (f'Tag each of the {len(reviews)} store reviews of the app "{name}" below. The themes, by number:\n{numbered}\n\n'
            'For each review give one JSON object: {"n": the review\'s number, "like": [theme numbers], '
            '"dislike": [theme numbers], "quit": true, "wish": "...", "share": true, "self": "..."}.\n'
            "The rules:\n"
            '- "like" holds a theme only when the review praises it in its own words; "dislike" only when the review '
            "complains about it in its own words. Never guess, and never add a theme because it is likely.\n"
            '- Praise or blame with no reason, such as "great game", "having fun" or "I hate it", names no theme: '
            "both lists stay empty. Many short reviews get empty lists.\n"
            "- A theme that the review only mentions, with no praise and no complaint, goes into neither list.\n"
            "- For one complaint take the one theme that fits best, not every theme near it.\n"
            '- "quit": true only when the review says that the player has stopped playing or has deleted the app. '
            "A plan or a threat to leave is not enough.\n"
            '- "wish": only when the review asks the makers for something; what it asks for, at most 8 words.\n'
            '- "share": true only when the review says that the player recommends the app or plays it with other people.\n'
            '- "self": only what the player says about themself, such as age, job, family, how long or when and where '
            "they play; at most 8 words.\n"
            '- Leave out "quit", "wish", "share" and "self" when the review does not say it.\n'
            f"Answer with one JSON array of {len(reviews)} objects and nothing else.\n\n{review_lines(reviews)}")


def read_tags(answer, count, themes):
    """{review number: its tags} of a batch's answer. An answer with no tag at all cannot be read."""
    def names(numbers):
        found = [themes[number - 1] for number in numbers or []
                 if isinstance(number, int) and not isinstance(number, bool) and 1 <= number <= len(themes)]
        return list(dict.fromkeys(found))

    def words(value):
        return one_line(value)[:80] if isinstance(value, str) else ""
    tags = {}
    for entry in read_list(answer):
        number = entry.get("n")
        if isinstance(number, int) and 1 <= number <= count:
            tags[number] = {"like": names(entry.get("like")), "dislike": names(entry.get("dislike")),
                            "quit": entry.get("quit") is True, "wish": words(entry.get("wish")),
                            "share": entry.get("share") is True, "self": words(entry.get("self"))}
    if not tags:
        raise ValueError("no tags")
    return tags


def review_key(review):
    return f"{review['store']}|{review['id']}"


def tag_reviews(work, fetched, themes, key, model, usage):
    """Tags every review that has no saved tags: batches of 50, one app per batch, up to 4 calls at once.

    A batch whose answer cannot be read is tried once more. Every finished batch is saved
    in tags/<app id>.json. Each review gets `tags`, or None when it stays untagged.
    Returns the problems of the batches that failed.
    """
    saved, jobs = {}, []
    for facts, reviews in fetched:
        try:
            saved[facts["id"]] = json.loads((work.folder / "tags" / f"{facts['id']}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            saved[facts["id"]] = {}
        missing = [review for review in reviews if review_key(review) not in saved[facts["id"]]]
        jobs += [(facts, missing[start:start + BATCH_SIZE]) for start in range(0, len(missing), BATCH_SIZE)]

    def tag(job):
        facts, batch = job
        prompt = tags_prompt(facts["name"], batch, themes)
        for _ in range(MODEL_TRIES):
            try:
                answer, tokens_in, tokens_out, cost = model(key, prompt, TAG_TOKENS)
                usage.add(tokens_in, tokens_out, cost)
                tags = read_tags(answer, len(batch), themes)
            except SourceError as error:
                problem = str(error)
                continue
            except UNREADABLE:
                problem = "the model's answer cannot be read"
                continue
            with work.lock:
                saved[facts["id"]].update({review_key(batch[number - 1]): found for number, found in tags.items()})
                work.write_json(f"tags/{facts['id']}.json", saved[facts["id"]])
            return None
        return problem
    with concurrent.futures.ThreadPoolExecutor(MODEL_CALLS) as pool:
        problems = [problem for problem in pool.map(tag, jobs) if problem]
    if jobs and len(problems) == len(jobs):
        raise ResearchError(f"every model call failed: {problems[0]}. The fetched data stays for the next `run`.")
    for facts, reviews in fetched:
        for review in reviews:
            review["tags"] = saved[facts["id"]].get(review_key(review))
    return problems


# --- Counts ---

def shares(reviews, themes):
    """The shares of one group of reviews, of its tagged reviews. Fewer than 20 of them: `weak`."""
    tagged = [review["tags"] for review in reviews if review.get("tags")]

    def share(test):
        return round(sum(1 for tags in tagged if test(tags)) / len(tagged), 3) if tagged else 0.0
    return {"reviews": len(tagged), "weak": len(tagged) < WEAK,
            "like": {theme: share(lambda tags: theme in tags["like"]) for theme in themes},
            "dislike": {theme: share(lambda tags: theme in tags["dislike"]) for theme in themes},
            "quit": share(lambda tags: tags["quit"]), "share": share(lambda tags: tags["share"])}


def count_groups(fetched, themes):
    """The shares per app, per star group, for winners against losers, and for both among the low-star reviews."""
    def of(test):
        return shares([review for facts, reviews in fetched for review in reviews if test(facts, review)], themes)
    return {"apps": {facts["id"]: shares(reviews, themes) for facts, reviews in fetched},
            "stars": {name: of(lambda facts, review: low <= review["stars"] <= high) for name, low, high in STAR_GROUPS},
            "marks": {mark: of(lambda facts, review: facts["mark"] == mark) for mark in ("winner", "loser")},
            "low": {mark: of(lambda facts, review: facts["mark"] == mark and review["stars"] <= LOW_STARS)
                    for mark in ("winner", "loser")}}


def low_star_gaps(groups, themes):
    """The table "Losers against winners' low-star reviews": (theme, losers' share, winners' share, gap) of the 10
    themes with the biggest gap in the share of dislikes, those where the losers are higher first."""
    losers, winners = groups["low"]["loser"]["dislike"], groups["low"]["winner"]["dislike"]
    rows = [(theme, losers[theme], winners[theme], round(losers[theme] - winners[theme], 3)) for theme in themes]
    rows = sorted(rows, key=lambda row: -abs(row[3]))[:GAP_ROWS]
    return sorted(rows, key=lambda row: (row[3] <= 0, -abs(row[3])))


# --- The digest ---

def picture_size(data):
    """(width, height) of a PNG, JPEG or WebP picture, or None."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return struct.unpack(">II", data[16:24])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        if data[12:16] == b"VP8X":
            return 1 + int.from_bytes(data[24:27], "little"), 1 + int.from_bytes(data[27:30], "little")
        if data[12:16] == b"VP8 ":
            width, height = struct.unpack("<HH", data[26:30])
            return width & 0x3FFF, height & 0x3FFF
        if data[12:16] == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if data[:2] == b"\xff\xd8":
        place = 2
        while place + 9 <= len(data) and data[place] == 0xFF:
            marker = data[place + 1]
            if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):  # A frame header: it holds the size.
                height, width = struct.unpack(">HH", data[place + 5:place + 9])
                return width, height
            if marker == 0xFF:  # A fill byte.
                place += 1
            elif marker in (0x01, 0xD8) or 0xD0 <= marker <= 0xD7:  # A marker with no length.
                place += 2
            else:
                place += 2 + struct.unpack(">H", data[place + 2:place + 4])[0]
    return None


def picture_tokens(work, fetched):
    """(the number of pictures, about how many tokens they cost Claude): width x height / 375 each."""
    count, tokens = 0, 0
    for facts, _ in fetched:
        for name in facts["pictures"] + facts["trailer"]:
            try:
                size = picture_size((work.folder / name).read_bytes()[:65536])
            except OSError:
                continue
            width, height = size or DEFAULT_PICTURE
            count, tokens = count + 1, tokens + width * height / PIXELS_PER_TOKEN
    return count, round(tokens)


def cell(value):
    return str("-" if value in (None, "") else value).replace("|", "/").replace("\n", " ")


def table(head, rows):
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    return "\n".join(lines + ["| " + " | ".join(cell(value) for value in row) + " |" for row in rows])


def percent(share):
    return f"{share:.0%}"


def purchases_of(facts):
    """The in-app purchases in a few characters: the lowest and the highest price, and how many the store names."""
    apple, google = facts["apple"] or {}, facts["google"] or {}
    prices = []
    for _, price in apple.get("purchases") or []:
        found = re.search(r"\d+(?:\.\d+)?", price.replace(",", ""))
        if found:
            prices.append((float(found.group(0)), price))
    if prices:
        return f"{min(prices)[1]} to {max(prices)[1]} ({len(prices)})"
    return google.get("purchases")


def app_row(facts, reviews, place):
    apple, google = facts["apple"] or {}, facts["google"] or {}
    side, by = apple or google, facts["reviews_by_source"]
    price = side.get("price")
    developer = side.get("developer") or ""
    return [facts["name"], facts["mark"], " + ".join(facts["stores"]), side.get("score"), f"{side.get('ratings') or 0:,}",
            place, (side.get("released") or "")[:4], (side.get("updated") or "")[:7],
            "Free" if price == 0 else price, purchases_of(facts), apple.get("size_mb"), google.get("installs"),
            f"{developer} ({apple['developer_apps']})" if apple.get("developer_apps") else developer,
            f"{by['feed']} / {by['web']} / {by['Google Play']}", sum(1 for review in reviews if review.get("tags"))]


def median_of(values):
    values = [value for value in values if isinstance(value, (int, float)) and value]
    return round(statistics.median(values), 1) if values else None


def group_rows(fetched, groups):
    rows = []
    for mark in ("winner", "loser"):
        sides = [facts["apple"] or facts["google"] or {} for facts, _ in fetched if facts["mark"] == mark]
        group = groups["marks"][mark]
        year = median_of([int(side["released"][:4]) for side in sides if (side.get("released") or "")[:4].isdigit()])
        rows.append([mark + "s", len(sides), f"{group['reviews']}{' weak' if group['weak'] else ''}",
                     median_of([side.get("score") for side in sides]),
                     format(round(median_of([side.get("ratings") for side in sides]) or 0), ","),
                     round(year) if year else None, median_of([side.get("size_mb") for side in sides]),
                     median_of([side.get("developer_apps") for side in sides]),
                     percent(group["quit"]), percent(group["share"])])
    for name, _, _ in STAR_GROUPS:
        group = groups["stars"][name]
        rows.append([f"{name} stars", None, f"{group['reviews']}{' weak' if group['weak'] else ''}", None, None, None,
                     None, None, percent(group["quit"]), percent(group["share"])])
    return rows


def theme_rows(groups, themes):
    """The themes, those with the biggest gap between winners and losers first. A theme that nobody names is left out."""
    winners, losers, stars = groups["marks"]["winner"], groups["marks"]["loser"], groups["stars"]

    def gap(theme):
        return max(abs(winners[kind][theme] - losers[kind][theme]) for kind in ("like", "dislike"))

    def named(theme):
        return any(group[kind][theme] for group in (winners, losers, *stars.values()) for kind in ("like", "dislike"))
    return [[theme, percent(winners["like"][theme]), percent(losers["like"][theme]), percent(winners["dislike"][theme]),
             percent(losers["dislike"][theme]), percent(stars["1-2"]["dislike"][theme]),
             percent(stars["3"]["dislike"][theme]), percent(stars["4-5"]["like"][theme])]
            for theme in sorted(filter(named, themes), key=lambda theme: -gap(theme))]


def top_line(facts, group):
    """One app's top 5 likes and dislikes."""
    def top(kind):
        best = sorted(((share, theme) for theme, share in group[kind].items() if share), key=lambda pair: -pair[0])
        return ", ".join(f"{theme} {percent(share)}" for share, theme in best[:TOP_THEMES]) or "-"
    return (f"- {facts['name']} ({group['reviews']} reviews{', weak' if group['weak'] else ''}; quit "
            f"{percent(group['quit'])}, recommend {percent(group['share'])}): likes {top('like')}; dislikes {top('dislike')}")


def quote_lines(fetched, groups, themes, room):
    """Up to 3 quotes per leading theme and group, at most 200 characters each, as many as `room` characters hold.

    The leading themes are the most named ones. Every theme gets its first quote before any gets a second.
    """
    def named(theme):
        return sum(group[kind][theme] * group["reviews"] for group in groups["marks"].values() for kind in ("like", "dislike"))
    leading = sorted(themes, key=lambda theme: -named(theme))[:LEADING_THEMES]
    found, used = {}, set()
    for kind, word in (("dislike", "disliked"), ("like", "liked")):
        for theme in leading:
            for mark in ("loser", "winner"):
                having = [(review, facts) for facts, reviews in fetched if facts["mark"] == mark for review in reviews
                          if review.get("tags") and theme in review["tags"][kind]]
                having.sort(key=lambda pair: -(pair[0]["thumbs"] or 0))
                found[theme, word, mark] = having
    lines, size = {}, 0
    for rank in range(QUOTES):
        for (theme, word, mark), having in found.items():
            pick = next(((review, facts) for review, facts in having if review_key(review) not in used), None)
            if pick is None:
                continue
            review, facts = pick
            text = one_line(review["text"])
            text = text if len(text) <= QUOTE_CHARS else text[:QUOTE_CHARS - 1] + "…"
            line = f'- {mark}: "{text}" ({facts["name"]}, {review["stars"]} stars)'
            head = f"**{theme}, {word}**"
            cost = len(line) + 1 + (0 if (theme, word) in lines else len(head) + 1)
            if size + cost > room:
                continue
            used.add(review_key(review))
            lines.setdefault((theme, word), []).append(line)
            size += cost
    return [text for (theme, word), quotes in lines.items() for text in [f"**{theme}, {word}**"] + quotes]


def said_lines(fetched, field):
    """Up to 40 different things of one kind that the players say, from each app in turn."""
    per_app = []
    for facts, reviews in fetched:
        per_app.append([(review["tags"][field], facts["name"]) for review in reviews
                        if review.get("tags") and review["tags"][field]])
    lines, seen = [], set()
    for number in range(max((len(said) for said in per_app), default=0)):
        for said in per_app:
            if number < len(said) and said[number][0].casefold() not in seen and len(lines) < SAID:
                seen.add(said[number][0].casefold())
                lines.append(f"- {said[number][0]} ({said[number][1]})")
    return lines


def build_digest(plan, fetched, themes, groups, failed, text_chars=STORE_TEXT_CHARS):
    """The digest: what Claude reads instead of the reviews. At most 40,000 characters."""
    places = {app["id"]: place_of(app) for app in plan["apps"]}
    total = sum(len(reviews) for _, reviews in fetched)
    tagged = sum(1 for _, reviews in fetched for review in reviews if review.get("tags"))
    low = groups["low"]
    parts = [
        f"# Genre research digest\n\nDate {plan['date']}, country {plan['country']}, {len(fetched)} apps, {total:,} reviews, "
        f"{tagged:,} tagged, {total - tagged:,} untagged. Every share is a share of the tagged reviews of its group. "
        f"`weak`: fewer than {WEAK} reviews.\n\nFailed sources: {'; '.join(failed) or 'none'}",
        "## Apps\n\n" + table(
            ["App", "Mark", "Stores", "Score", "Ratings", "Place", "Released", "Updated", "Price", "Purchases", "Size MB",
             "Installs", "Developer (apps)", "Reviews: feed / web / Google Play", "Tagged"],
            [app_row(facts, reviews, places.get(facts["id"], "-")) for facts, reviews in fetched]),
        "## Groups\n\n" + table(
            ["Group", "Apps", "Tagged reviews", "Median score", "Median ratings", "Median release year", "Median size MB",
             "Median apps of the developer", "Quit", "Recommend"], group_rows(fetched, groups)),
        "## Themes, the biggest gap between winners and losers first\n\n" + table(
            ["Theme", "Winners like", "Losers like", "Winners dislike", "Losers dislike", "1-2 stars dislike",
             "3 stars dislike", "4-5 stars like"], theme_rows(groups, themes)),
        f"## Losers against winners' low-star reviews{' (weak)' if low['loser']['weak'] else ''}\n\n"
        f"Reviews with {LOW_STARS} stars or fewer: losers {low['loser']['reviews']}, winners {low['winner']['reviews']}. "
        f"The share of them that dislikes the theme.\n\n" + table(
            ["Theme", "Losers", "Winners", "Gap"],
            [[theme, percent(losers), percent(winners), f"{gap * 100:+.0f}"] for theme, losers, winners, gap
             in low_star_gaps(groups, themes)]),
        "## Each app's top likes and dislikes\n\n" + "\n".join(
            top_line(facts, groups["apps"][facts["id"]]) for facts, _ in fetched),
    ]
    tail = [
        "## Wishes\n\n" + ("\n".join(said_lines(fetched, "wish")) or "none"),
        "## Players about themselves\n\n" + ("\n".join(said_lines(fetched, "self")) or "none"),
        "## Store texts\n\n" + "\n".join(store_text(facts, text_chars) for facts, _ in fetched),
        "## Pictures\n\n" + "\n".join(
            f"- {facts['name']} ({facts['mark'] or '-'}): {', '.join(facts['pictures'] + facts['trailer']) or 'none'}"
            for facts, _ in fetched),
    ]
    head = "## Quotes\n\n"
    room = DIGEST_CHARS - sum(len(part) + 2 for part in parts + tail) - len(head) - 2
    quotes = quote_lines(fetched, groups, themes, room)
    return "\n\n".join(parts + ([head + "\n".join(quotes)] if quotes else []) + tail) + "\n"


def store_text(facts, chars):
    """Title, subtitle and the first characters of an app's store text."""
    apple, google = facts["apple"] or {}, facts["google"] or {}
    title = apple.get("title") or google.get("name") or facts["name"]
    subtitle = apple.get("subtitle") or google.get("summary") or ""
    text = " ".join((apple.get("text") or google.get("text") or "").split())[:chars]
    return f"- **{one_line(title)}** — {one_line(subtitle) or '-'}" + (f": {text}" if text else "")


def write_digest(work, plan, fetched, themes, groups):
    """Writes digest.md; a digest that is too long gets shorter store texts, and is cut as the last resort."""
    for chars in (STORE_TEXT_CHARS, 200, 100, 0):
        digest = build_digest(plan, fetched, themes, groups, work.failed, chars)
        if len(digest) <= DIGEST_CHARS:
            break
    else:
        note = f"\n\n(cut at {DIGEST_CHARS:,} characters)\n"
        digest = digest[:DIGEST_CHARS - len(note)] + note
    path = work.folder / "digest.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(digest, encoding="utf-8", newline="\n")
    return path, len(digest)


def run(folder, ids, links=(), out=print, fetch=None, today=None, key=None, model=None):
    """Fetches the chosen apps, tags their reviews with the model, counts them and writes the digest."""
    work, plan, fetched = gather(folder, ids, links, out, fetch, today)
    if not key:
        raise ResearchError(f"no model call: the user variable {KEY_VAR} is not set. "
                            f"The fetched data stays for the next `run`.")
    if not any(reviews for _, reviews in fetched):
        raise ResearchError("no model call: no review was fetched.")
    model, usage = model or ask_model, Usage(work)
    themes = find_themes(work, fetched, key, model, usage)
    problems = tag_reviews(work, fetched, themes, key, model, usage)
    groups = count_groups(fetched, themes)
    work.write_json("counts.json", {"themes": themes, **groups})
    path, size = write_digest(work, plan, fetched, themes, groups)
    total = sum(len(reviews) for _, reviews in fetched)
    untagged = sum(1 for _, reviews in fetched for review in reviews if not review["tags"])
    reasons = f" ({'; '.join(dict.fromkeys(problems))})" if problems else ""
    out(f"themes: {len(themes)}")
    out(f"tagged: {total - untagged:,} of {total:,} reviews, {usage.now['calls']} model calls now; "
        f"untagged: {untagged:,}{reasons}")
    out(f"cost: ${usage.all['cost']:.2f} in all, {usage.all['tokens_in']:,} tokens in and {usage.all['tokens_out']:,} out; "
        f"this run ${usage.now['cost']:.2f}")
    out(f"digest file: {path}")
    pictures, tokens = picture_tokens(work, fetched)
    out(f"digest: {size:,} chars (~{round(size / CHARS_PER_TOKEN):,} tokens), {pictures} pictures (~{tokens:,} tokens)")


def main(argv, fetch=None):
    parser = argparse.ArgumentParser(description="Genre research: find the apps of a genre, fetch and tag their reviews.")
    commands = parser.add_subparsers(dest="command", required=True)
    finder = commands.add_parser("find", help="propose the apps to study")
    finder.add_argument("links", nargs="+", metavar="link")
    finder.add_argument("--term", action="append", default=[], metavar="phrase")
    finder.add_argument("--country", default="us")
    finder.add_argument("--work", metavar="folder")
    runner = commands.add_parser("run", help="fetch the chosen apps, tag their reviews and write the digest")
    runner.add_argument("work", metavar="folder")
    runner.add_argument("--apps", required=True, nargs="+", metavar="id")
    runner.add_argument("--add", action="extend", nargs="+", default=[], metavar="link")
    args = parser.parse_args(argv[1:])
    sys.stdout.reconfigure(encoding="utf-8")

    def out(line):
        print(line, flush=True)
    try:
        if args.command == "find":
            now = datetime.datetime.now()
            find(args.links, args.term, args.country.lower(), args.work or default_work(now), now.date(), out, fetch)
        else:
            ids = [app_id for part in args.apps for app_id in part.split(",") if app_id]
            run(args.work, ids, args.add, out, fetch, key=read_key())
    except (ResearchError, OSError) as error:
        print(f"The research stopped: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
