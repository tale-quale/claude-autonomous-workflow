"""Tests for genre_research.py: the cases of docs/epics/genre-research.md, "Testing" and
"Error handling", that need no model.

    python test_genre_research.py

Every answer comes from the saved store answers in testdata/, cut down from the test
app of the design. The network call is replaced: no test uses the network, and the
work folders are temporary.
"""

import contextlib
import datetime
import io
import json
import os
import re
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import genre_research  # noqa: E402

DATA = Path(__file__).parent / "testdata"
TODAY = datetime.date(2026, 10, 10)
LINK = "https://apps.apple.com/us/app/royal-match/id1482155847"
ROYAL = "1482155847"
PUZZLE, CASUAL = "7012", "7003"


def saved(name):
    return (DATA / name).read_bytes()


def app(name, ratings, score, released, play=True, trailer=None):
    return {"name": name, "ratings": ratings, "score": score, "released": released, "play": play, "trailer": trailer}


# The apps of the fake stores. 201-204 and 401-404 are winners, 205, 301-306 and 501 are losers.
APPS = {
    ROYAL: app("Royal Match", 3_852_357, 4.69, "2021-02-25"),
    "201": app("Toy Winner", 5_000_000, 4.7, "2015-01-01", trailer="C2FqqsxfOc4"),
    "202": app("Most Rated", 9_000_000, 4.6, "2012-11-14"),
    "203": app("Middle App", 50_000, 4.5, "2020-03-01"),
    "204": app("Search Winner", 4_000_000, 4.8, "2017-08-01"),
    "205": app("Low Score", 80_000, 3.8, "2019-05-05"),
    "301": app("Small One", 1_900, 4.6, "2022-01-01", play=False),
    "302": app("Small Two", 1_500, 4.4, "2022-01-01"),
    "303": app("Small Three", 1_200, 4.9, "2022-01-01"),
    "304": app("Small Four", 900, 4.1, "2022-01-01"),
    "305": app("Small Five", 600, 4.2, "2022-01-01"),
    "306": app("Small Six", 300, 4.3, "2022-01-01"),
    "307": app("Young App", 100, 4.0, "2026-06-01"),
    "401": app("Chart Four", 3_000_000, 4.5, "2016-01-01"),
    "402": app("Chart Five", 2_000_000, 4.5, "2016-01-01"),
    "403": app("Chart Six", 1_000_000, 4.5, "2016-01-01"),
    "404": app("Chart Seven", 900_000, 4.5, "2016-01-01"),
    "501": app("Free Loser", 500, 3.5, "2018-01-01"),
}
SIMILAR = ["201", "202", "203"]
SEARCH = ["202", "204", "205", "301", "302", "303", "304", "305", "306", "307"]
CHARTS = {(genre_research.GROSSING, PUZZLE): [ROYAL, "201", "204", "401", "402", "403", "404"],
          (genre_research.FREE, PUZZLE): ["205", "501"]}
APPLE_REVIEWS = 140  # 100 most recent and 50 most helpful, 10 of them in both.
SITE = "/api/apps/v1/catalog/"  # A part of the App Store site's review address.
PLAY_REVIEWS = 95  # 50 most relevant and 50 newest, 5 of them in both.


def bundle(app_id):
    return "com.dreamgames.royalmatch" if app_id == ROYAL else f"com.test.app{app_id}"


class Net:
    """The fake network: answers every address from the saved answers and counts the calls."""

    def __init__(self):
        self.calls = []
        self.broken = []  # A part of an address; such an address answers HTTP 500.
        self.unwritten = []  # App ids whose App Store page shows no review.
        self.busy = {}  # A part of an address: how many times such an address still answers HTTP 429.
        self.site_total = {}  # App id: how many reviews the site's review address has; 200 without it.

    def record(self, app_id):
        result = json.loads(saved("lookup.json"))["results"][0]
        facts = APPS[app_id]
        result.update(trackId=int(app_id), bundleId=bundle(app_id), trackName=facts["name"],
                      userRatingCount=facts["ratings"], averageUserRating=facts["score"],
                      releaseDate=facts["released"] + "T08:00:00Z",
                      trackViewUrl=f"https://apps.apple.com/us/app/x/id{app_id}?uo=4")
        return result

    def results(self, ids):
        found = [self.record(app_id) for app_id in ids if app_id in APPS]
        return json.dumps({"resultCount": len(found), "results": found}).encode("utf-8")

    def chart(self, ids):
        entry = json.loads(saved("chart-grossing.json"))["feed"]["entry"][0]
        entries = []
        for app_id in ids:
            entries.append(json.loads(json.dumps(entry)))
            entries[-1]["id"]["attributes"]["im:id"] = app_id
        return json.dumps({"feed": {"entry": entries}}).encode("utf-8")

    def apple_reviews(self, app_id, order, page):
        entries = json.loads(saved("apple-reviews.json"))["feed"]["entry"]
        made = []
        for number in range(50):
            entry = json.loads(json.dumps(entries[number % len(entries)]))
            shared = order == "mostrecent" or number < 10  # The first 10 most helpful are among the most recent.
            entry["id"]["label"] = f"{app_id}-r{(page - 1) * 50 + number}" if shared else f"{app_id}-h{number}"
            made.append(entry)
        return json.dumps({"feed": {"entry": made}}).encode("utf-8")

    def site_reviews(self, app_id, sort, offset):
        """One answer of the site's review address: 20 reviews with the ids of the feed, and the next offset."""
        entries = json.loads(saved("web-reviews.json"))["data"]
        total = self.site_total.get(app_id, 200)
        made = []
        for number in range(offset, min(offset + 20, total)):
            entry = json.loads(json.dumps(entries[number % len(entries)]))
            entry["id"] = f"{app_id}-r{number}" if sort == "recent" or number < 10 else f"{app_id}-h{number}"
            made.append(entry)
        answer = {"data": made}
        if offset + 20 < total:
            answer["next"] = f"/v1/catalog/us/apps/{app_id}/reviews?l=en-US&offset={offset + 20}"
        return json.dumps(answer).encode("utf-8")

    def site_calls(self):
        return [url for url in self.calls if SITE in url]

    def play_page(self, package):
        app_id = next((key for key in APPS if bundle(key) == package and APPS[key]["play"]), None)
        if app_id is None:
            raise genre_research.Absent(package)
        text = saved("play-page.html").decode("utf-8")
        raw = genre_research.PLAY_BLOCK.search(text).group(1)
        block = json.loads(raw)
        record = block[1][2]
        record[77][0], record[0][0] = package, APPS[app_id]["name"]
        if APPS[app_id]["trailer"]:
            record[100] = [[[None, None, APPS[app_id]["trailer"]]]]
        return text.replace(raw, json.dumps(block)).encode("utf-8")

    def play_reviews(self, data):
        inner = json.loads(json.loads(urllib.parse.parse_qs(data.decode("ascii"))["f.req"][0])[0][0][1])
        order, count, package = inner[1][1], inner[1][2][0], inner[2][0]
        text = saved("play-reviews.txt").decode("utf-8")
        outer = json.loads(text[text.index("["):])
        reviews = json.loads(outer[0][2])[0]
        made = []
        for number in range(count):
            review = list(reviews[number % len(reviews)])
            review[0] = f"{package}-1-{number}" if order == 1 or number < 5 else f"{package}-2-{number}"
            made.append(review)
        outer[0][2] = json.dumps([made, [None, "next"]])
        return (")]}'\n\n" + json.dumps(outer)).encode("utf-8")

    def __call__(self, url, data=None):
        self.calls.append(url)
        if any(part in url for part in self.broken):
            raise genre_research.SourceError("HTTP 500")
        for part in self.busy:
            if part in url and self.busy[part]:
                self.busy[part] -= 1
                raise genre_research.SourceError("HTTP 429")
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)
        if "itunes.apple.com/lookup" in url and "entity=software" in url:
            return saved("developer.json")
        if "itunes.apple.com/lookup" in url:
            return self.results(query["id"][0].split(","))
        if "itunes.apple.com/search" in url:
            return self.results(SEARCH if query["term"][0] == "match 3" else [ROYAL])
        found = re.search(r"/rss/(top\w+)/limit=100/genre=(\d+)/json", url)
        if found:
            return self.chart(CHARTS.get(found.groups(), []))
        found = re.search(r"/rss/customerreviews/page=(\d+)/id=(\d+)/sortby=(\w+)/json", url)
        if found:
            return self.apple_reviews(found.group(2), found.group(3), int(found.group(1)))
        found = re.search(r"/api/apps/v1/catalog/us/apps/(\d+)/reviews\?platform=web&l=en-US&offset=(\d+)&limit=20"
                          r"&sort=(recent|helpful)$", url)
        if found:
            return self.site_reviews(found.group(1), found.group(3), int(found.group(2)))
        if url.startswith("https://apps.apple.com/"):
            page = saved("apple-page.html").decode("utf-8")
            raw = genre_research.APPLE_DATA.search(page).group(1)
            data = json.loads(raw)
            shelves = data["data"][0]["data"]["shelfMapping"]
            shelves["similarItems"]["items"] = [{"adamId": key} for key in SIMILAR]
            if re.search(r"/id(\d+)", url).group(1) in self.unwritten:
                del shelves["allProductReviews"]
            return page.replace(raw, json.dumps(data)).encode("utf-8")
        if url.startswith("https://play.google.com/store/apps/details"):
            return self.play_page(query["id"][0])
        if "batchexecute" in url:
            return self.play_reviews(data)
        if url.startswith("https://i.ytimg.com/vi/") or "mzstatic.com" in url or "googleusercontent.com" in url:
            return saved("trailer-frame.jpg")
        raise AssertionError(f"An address no test expects: {url}")


class LinkTest(unittest.TestCase):
    def test_both_kinds_of_link(self):
        self.assertEqual(genre_research.read_link(LINK), ("apple", ROYAL))
        self.assertEqual(genre_research.read_link(LINK + "?platform=iphone"), ("apple", ROYAL))
        self.assertEqual(genre_research.read_link(
            "https://play.google.com/store/apps/details?id=com.dreamgames.royalmatch&hl=en&gl=US"),
            ("google", "com.dreamgames.royalmatch"))

    def test_any_other_link_stops_and_is_named(self):
        for link in ("https://apps.apple.com/us/developer/dream-games/id1482155846", "royal match",
                     "https://play.google.com/store/apps/developer?id=Dream+Games", "https://example.com/app/id12"):
            with self.assertRaises(genre_research.ResearchError) as stopped:
                genre_research.read_link(link)
            self.assertIn(link, str(stopped.exception))

    def test_the_work_folder_is_named_by_project_date_and_time(self):
        folder = genre_research.default_work(datetime.datetime(2026, 10, 10, 14, 5, 9), "C:/work/MeshBowl", "C:/home")
        self.assertEqual(folder, Path("C:/home/.claude/genre-research/MeshBowl-2026-10-10-140509"))


class SourceTest(unittest.TestCase):
    """Each source's saved answer is read."""

    def test_lookup(self):
        results = genre_research.read_lookup(saved("lookup.json"))
        found = genre_research.apple_app(results[0])
        self.assertEqual((found["id"], found["name"], found["bundle"]), (ROYAL, "Royal Match", "com.dreamgames.royalmatch"))
        self.assertEqual((found["score"], found["ratings"], found["released"]), (4.69, 3852357, "2021-02-25"))
        self.assertEqual(found["genres"], [[CASUAL, "Casual"], [PUZZLE, "Puzzle"]])  # Not "Games": too broad.
        self.assertEqual(found["page"], "https://apps.apple.com/us/app/royal-match/id1482155847")

    def test_search(self):
        results = genre_research.read_lookup(saved("search.json"))
        self.assertEqual(len(results), 4)
        self.assertTrue(all(genre_research.apple_app(result)["name"] for result in results))

    def test_developer(self):
        self.assertEqual(genre_research.read_developer(saved("developer.json")), 2)

    def test_charts(self):
        self.assertEqual(genre_research.read_chart(saved("chart-grossing.json"))[0], ROYAL)
        self.assertEqual(len(genre_research.read_chart(saved("chart-free.json"))), 4)

    def test_app_store_page(self):
        page = genre_research.read_apple_page(saved("apple-page.html"))
        self.assertEqual(page["similar"], ["890378044", "1176027022", "6753709689"])
        self.assertEqual(page["purchases"][0], ["Mini Coin Package", "$1.99"])
        self.assertEqual(len(page["purchases"]), 3)  # The age rating's lines are not purchases.
        self.assertEqual(page["subtitle"], "King Robert\u2019s Match 3 Puzzles")
        self.assertEqual(page["reviews"], 2)  # The page shows a few reviews when the app has written ones.

    def test_google_play_page(self):
        page = genre_research.read_play_page(saved("play-page.html"))
        self.assertEqual((page["package"], page["name"]), ("com.dreamgames.royalmatch", "Royal Match"))
        self.assertEqual((page["installs"], page["score"], page["ratings"]), ("100,000,000+", 4.63, 10877124))
        self.assertEqual((page["purchases"], page["price"], page["age"]), ("$0.99 - $99.99 per item", 0, "Everyone"))
        self.assertEqual((page["released"], page["updated"], page["genre"]), ("2021-02-25", "2026-09-25", "Puzzle"))
        self.assertEqual(len(page["screenshots"]), 6)
        self.assertTrue(page["text"].startswith("Welcome to Royal Match"))
        self.assertIsNone(page["video"])  # The test app has no trailer.

    def test_a_page_without_an_app_cannot_be_read(self):
        with self.assertRaises(ValueError):
            genre_research.read_play_page(b"<html><body>Sign in</body></html>")

    def test_app_store_reviews_and_the_cut(self):
        reviews = genre_research.read_apple_reviews(saved("apple-reviews.json"))
        self.assertEqual(len(reviews), 6)
        self.assertEqual([len(review["text"]) for review in reviews[:3]], [800, 800, 800])
        self.assertTrue(all(len(review["text"]) < 800 for review in reviews[3:]))
        last = reviews[3]
        self.assertEqual((last["id"], last["stars"], last["date"], last["thumbs"]), ("14647224512", 1, "2026-10-09", 0))
        self.assertTrue(last["text"].startswith("Gameplay\nGame is a joke"))

    def test_the_site_s_reviews_and_the_cut(self):
        reviews, more = genre_research.read_site_reviews(saved("web-reviews.json"))
        self.assertEqual(more, 20)  # The answer names the next page.
        self.assertEqual([len(review["text"]) for review in reviews], [800, 800, 28])
        self.assertEqual(reviews[0], {"id": "13232085094", "stars": 5, "date": "2025-10-06", "thumbs": None,
                                      "text": reviews[0]["text"]})  # No thumbs-up count, no author.
        self.assertTrue(reviews[0]["text"].startswith("Great Game!\n"))
        self.assertEqual(reviews[2]["text"], "Review\nVery fun game to play")
        self.assertNotIn(b"userName", saved("web-reviews.json"))
        self.assertEqual(genre_research.read_site_reviews(b'{"data": []}'), ([], None))  # The last page.
        with self.assertRaises(genre_research.SourceError):
            genre_research.read_first_site_reviews(b'{"data": []}')

    def test_google_play_reviews(self):
        reviews = genre_research.read_play_reviews(saved("play-reviews.txt"))
        self.assertEqual(len(reviews), 4)
        first = reviews[0]
        self.assertEqual((first["id"], first["stars"], first["thumbs"], first["date"]),
                         ("737923bf-bacb-40d1-954a-a91a15969ae4", 1, 53, "2026-05-27"))
        self.assertTrue(first["text"].startswith("Sure, it's free to play"))

    def test_the_review_call_names_the_app_the_order_and_the_number(self):
        body = urllib.parse.parse_qs(genre_research.play_reviews_body("com.a.b", 2).decode("ascii"))["f.req"][0]
        call = json.loads(body)[0][0]
        self.assertEqual(call[0], "oCPfdb")
        self.assertEqual(json.loads(call[1]), [None, [2, 2, [50, None, None], None, [None, None]], ["com.a.b", 7]])


class MarkTest(unittest.TestCase):
    def mark(self, ratings, score, released, grossing=(), most_rated=()):
        found = {"id": "1", "ratings": ratings, "score": score, "released": released}
        return genre_research.mark_of(found, dict.fromkeys(grossing), set(most_rated), TODAY)

    def test_winners(self):
        self.assertEqual(self.mark(100, 3.0, "2010-01-01", grossing=["1"]), "winner")  # The chart wins over the loser rule.
        self.assertEqual(self.mark(9_000_000, 4.6, "2012-01-01", most_rated=["1"]), "winner")

    def test_losers(self):
        self.assertEqual(self.mark(1_999, 4.9, "2025-10-09"), "loser")  # Few ratings, a year and a day old.
        self.assertEqual(self.mark(80_000, 3.99, "2019-01-01"), "loser")  # A low score.

    def test_the_rest(self):
        self.assertEqual(self.mark(1_999, 3.0, "2025-10-10"), "")  # 12 months old today: not older.
        self.assertEqual(self.mark(2_000, 4.0, "2019-01-01"), "")
        self.assertEqual(self.mark(0, 0, ""), "")  # No release date.

    def test_at_most_20_lines_and_5_of_each_in_the_set(self):
        def many(mark, first):
            return [{"id": str(first + number), "mark": mark, "ratings": 1000 - number, "found_by": ["search: x"],
                     "chart": None} for number in range(30)]
        shown = genre_research.propose([{"id": "1", "mark": "winner"}], many("winner", 100) + many("loser", 200))
        self.assertEqual(len(shown), 20)
        chosen = [found for found in shown if found["proposed"]]
        self.assertEqual([found["mark"] for found in chosen], ["winner"] * 6 + ["loser"] * 5)
        self.assertEqual([found["mark"] for found in shown[11:]], ["winner", "loser"] * 4 + ["winner"])


class WorkTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name) / "work"
        self.net = Net()
        no_network = mock.patch.object(genre_research, "http_get", side_effect=AssertionError("the real network"))
        no_network.start()
        self.addCleanup(no_network.stop)
        self.waits = []  # No test waits: the seconds are only written down.
        no_waiting = mock.patch.object(genre_research, "wait", side_effect=self.waits.append)
        no_waiting.start()
        self.addCleanup(no_waiting.stop)

    def find(self, links=(LINK,), terms=("match 3",)):
        lines = []
        genre_research.find(list(links), list(terms), "us", self.work, TODAY, lines.append, self.net)
        return lines

    def run_apps(self, ids, links=()):
        lines = []
        genre_research.run(self.work, ids, links, lines.append, self.net, TODAY)
        return lines

    def plan(self):
        return json.loads((self.work / "apps.json").read_text(encoding="utf-8"))

    def reviews(self, app_id):
        return json.loads((self.work / "reviews" / f"{app_id}.json").read_text(encoding="utf-8"))

    def facts(self):
        facts = json.loads((self.work / "facts.json").read_text(encoding="utf-8"))
        return {found["id"]: found for found in facts["apps"]}


class FindTest(WorkTest):
    def test_the_lines_and_the_proposed_set(self):
        lines = self.find()
        self.assertEqual(lines[0], f"work folder: {self.work}")
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 17, 7 winners, 8 losers; set: link, yes or no")
        self.assertEqual(lines[-1], "failed sources: none")
        rows = [line.split()[0] for line in lines[2:-1]]
        # The link, then winners and losers that the similar apps or the search found, then the chart's own.
        self.assertEqual(rows, [ROYAL, "201", "204", "202", "401", "402", "205", "301", "302", "303", "304",
                                "403", "305", "404", "306", "501"])
        self.assertTrue(15 <= len(rows) <= 20)
        self.assertRegex(lines[2], r"^1482155847 +Royal Match +4\.7 +3,852,357 +#1 Puzzle +2021 +winner +link$")
        self.assertRegex(lines[5], r"^202 +Most Rated +4\.6 +9,000,000 +- +2012 +winner +yes$")
        self.assertRegex(lines[8], r"^205 +Low Score +3\.8 +80,000 +free #1 Puzzle +2019 +loser +yes$")
        self.assertRegex(lines[13], r"^403 .* winner +no$")

    def test_apps_json_holds_the_shown_apps(self):
        self.find()
        plan = self.plan()
        self.assertEqual((plan["country"], plan["date"], plan["terms"]), ("us", "2026-10-10", ["match 3"]))
        apps = {found["id"]: found for found in plan["apps"]}
        self.assertEqual(len(apps), 16)
        self.assertNotIn("203", apps)  # Neither a winner nor a loser.
        self.assertNotIn("307", apps)  # Too young for a loser.
        self.assertEqual([key for key, found in apps.items() if found["proposed"]],
                         [ROYAL, "201", "204", "202", "401", "402", "205", "301", "302", "303", "304"])
        royal = apps[ROYAL]
        self.assertEqual((royal["link"], royal["package"], royal["mark"]), (True, "com.dreamgames.royalmatch", "winner"))
        self.assertEqual(apps["201"]["found_by"], ["similar", "chart"])
        self.assertEqual(apps["202"]["found_by"], ["similar", "search: match 3"])
        self.assertEqual(apps["401"]["chart"], [4, "Puzzle"])

    def test_a_google_play_link_finds_the_app_in_the_app_store(self):
        self.find(links=("https://play.google.com/store/apps/details?id=com.dreamgames.royalmatch",))
        royal = self.plan()["apps"][0]
        self.assertEqual((royal["id"], royal["apple"], royal["package"]), (ROYAL, ROYAL, "com.dreamgames.royalmatch"))

    def test_an_app_in_one_store_only_stays_in(self):
        with mock.patch.dict(APPS, {"901": app("Play Only", 700, 4.2, "2021-02-25")}), \
                mock.patch.object(Net, "results", lambda net, ids: b'{"resultCount": 0, "results": []}'):
            lines = self.find(links=("https://play.google.com/store/apps/details?id=com.test.app901",), terms=())
        self.assertRegex(lines[2], r"^com\.test\.app901 +Play Only +4\.6 +10,877,124 +- +2021 +- +link$")
        only = self.plan()["apps"][0]
        self.assertEqual((only["apple"], only["package"]), (None, "com.test.app901"))

    def test_a_failed_source_does_not_stop_find(self):
        self.net.broken = ["topfreeapplications/limit=100/genre=7012"]
        lines = self.find()
        self.assertEqual(lines[-1], "failed sources: 1: App Store top-free chart of Puzzle (HTTP 500)")
        self.assertEqual(self.plan()["failed"], ["App Store top-free chart of Puzzle (HTTP 500)"])
        rows = [line.split()[0] for line in lines[2:-1]]
        self.assertIn("205", rows)  # The search found it too.
        self.assertNotIn("501", rows)  # Only the failed chart knew it.

    def test_a_wrong_link_stops_find_before_any_fetch(self):
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            code = genre_research.main(["genre_research.py", "find", LINK, "https://example.com/royal-match",
                                        "--work", str(self.work)], fetch=self.net)
        self.assertEqual(code, 1)
        self.assertEqual(errors.getvalue(),
                         "The research stopped: Not an App Store or Google Play app page: https://example.com/royal-match\n")
        self.assertEqual(self.net.calls, [])
        self.assertFalse(self.work.exists())


class RunTest(WorkTest):
    def test_the_fetch_and_the_review_mix(self):
        self.find()
        lines = self.run_apps([ROYAL, "201", "301"])
        self.assertEqual(lines[0], "apps: 3, both stores 2, App Store only 1: Small One")
        self.assertEqual(lines[1], "pictures: 18, trailer frames: 4")
        self.assertEqual(lines[3], "failed sources: none")
        total = 2 * (APPLE_REVIEWS + PLAY_REVIEWS) + APPLE_REVIEWS
        self.assertRegex(lines[-1], rf"^reviews: {total} from 3 apps: feed {3 * APPLE_REVIEWS}, web 0, "
                                    rf"Google Play {2 * PLAY_REVIEWS}; expected cost: about \$0\.0[1-9]$")
        self.assertEqual(self.net.site_calls(), [])  # The feed answered: the site's review address is not asked.

        reviews = self.reviews("201")
        mixed = {}
        for review in reviews:
            mixed[review["store"], review["order"]] = mixed.get((review["store"], review["order"]), 0) + 1
            self.assertEqual(review["app"], "201")  # Every review stays bound to its app.
            self.assertLessEqual(len(review["text"]), 800)
            self.assertEqual(set(review), {"app", "store", "order", "id", "stars", "date", "thumbs", "text"})
        self.assertEqual(mixed, {("App Store", "mostrecent"): 100, ("App Store", "mosthelpful"): 40,
                                 ("Google Play", "mostrelevant"): 50, ("Google Play", "newest"): 45})
        self.assertEqual(len({(review["store"], review["id"]) for review in reviews}), len(reviews))
        self.assertIn(800, {len(review["text"]) for review in reviews})
        self.assertEqual(len(self.reviews("301")), APPLE_REVIEWS)
        facts = self.facts()
        self.assertEqual(facts["201"]["reviews_by_source"], {"feed": APPLE_REVIEWS, "web": 0, "Google Play": PLAY_REVIEWS})
        self.assertEqual(facts["301"]["reviews_by_source"], {"feed": APPLE_REVIEWS, "web": 0, "Google Play": 0})

    def test_the_facts_of_an_app(self):
        self.find()
        self.run_apps([ROYAL, "201", "301"])
        facts = self.facts()
        royal = facts[ROYAL]
        self.assertEqual((royal["stores"], royal["mark"], royal["link"]), (["App Store", "Google Play"], "winner", True))
        apple, google = royal["apple"], royal["google"]
        self.assertEqual((apple["title"], apple["subtitle"]), ("Royal Match", "King Robert\u2019s Match 3 Puzzles"))
        self.assertEqual((apple["developer"], apple["developer_apps"], apple["price"]), ("Dream Games", 2, "Free"))
        self.assertEqual((apple["released"], apple["updated"], apple["size_mb"], apple["age"]),
                         ("2021-02-25", "2026-09-28", 334, "12+"))
        self.assertEqual(apple["purchases"][0], ["Mini Coin Package", "$1.99"])
        self.assertTrue(apple["text"].startswith("King Robert needs your help"))
        self.assertEqual((google["installs"], google["purchases"]), ("100,000,000+", "$0.99 - $99.99 per item"))
        self.assertEqual(royal["pictures"], [f"pictures/{ROYAL}/icon.jpg"]  # Each picture keeps its own type.
                         + [f"pictures/{ROYAL}/screenshot-{number}.jpg" for number in range(1, 5)]
                         + [f"pictures/{ROYAL}/screenshot-5.png"])
        self.assertEqual(royal["trailer"], [])  # No trailer on Google Play: no frames.
        self.assertEqual(facts["201"]["trailer"], [f"pictures/201/trailer-{number}.jpg" for number in range(4)])
        self.assertEqual((self.work / "pictures" / "201" / "trailer-3.jpg").read_bytes(), saved("trailer-frame.jpg"))
        self.assertEqual(sum("i.ytimg.com/vi/C2FqqsxfOc4/" in url for url in self.net.calls), 4)
        self.assertEqual((facts["301"]["stores"], facts["301"]["google"]), (["App Store"], None))

    def test_a_second_run_fetches_nothing_again(self):
        self.find()
        first = self.run_apps([ROYAL, "201", "301"])
        calls = len(self.net.calls)
        self.assertRegex(first[2], r"^fetched now: \d\d+ requests$")
        second = self.run_apps([ROYAL, "201", "301"])
        self.assertEqual(len(self.net.calls), calls)
        self.assertEqual(second[2], "fetched now: 0 requests")
        self.assertEqual((second[0], second[1], second[-1]), (first[0], first[1], first[-1]))

    def test_a_failed_source_does_not_stop_the_run_and_is_fetched_next_time(self):
        self.find()
        self.net.broken = ["id=201/sortby=mosthelpful", SITE, "store/apps/details?id=com.test.app302"]
        lines = self.run_apps([ROYAL, "201", "302"])
        self.assertEqual(lines[0], "apps: 3, both stores 2, App Store only 1: Small Two")
        self.assertEqual(lines[3], "failed sources: 3: App Store reviews of Toy Winner, mosthelpful page 1 (HTTP 500); "
                                   "App Store web reviews of Toy Winner, mosthelpful call 1 (HTTP 500); "
                                   "Google Play page of Small Two (HTTP 500)")
        self.assertEqual(len(self.reviews("201")), 100 + PLAY_REVIEWS)
        self.assertEqual(len(self.reviews(ROYAL)), APPLE_REVIEWS + PLAY_REVIEWS)
        self.assertEqual(json.loads((self.work / "facts.json").read_text(encoding="utf-8"))["failed"],
                         ["App Store reviews of Toy Winner, mosthelpful page 1 (HTTP 500)",
                          "App Store web reviews of Toy Winner, mosthelpful call 1 (HTTP 500)",
                          "Google Play page of Small Two (HTTP 500)"])

        self.net.broken = []
        calls = len(self.net.calls)
        lines = self.run_apps([ROYAL, "201", "302"])
        # The review page, the Google Play page, and what hangs on that page: 2 review calls.
        self.assertEqual(len(self.net.calls) - calls, 4)
        self.assertEqual(lines[0], "apps: 3, both stores 3")
        self.assertEqual(lines[3], "failed sources: none")
        self.assertEqual(len(self.reviews("201")), APPLE_REVIEWS + PLAY_REVIEWS)

    def test_an_answer_that_cannot_be_read_is_a_failed_source(self):
        self.find()
        answer = self.net.__call__

        def fetch(url, data=None):
            return b"<html>Sign in</html>" if "details?id=com.test.app201" in url else answer(url, data)
        lines = []
        genre_research.run(self.work, ["201"], (), lines.append, fetch, TODAY)
        self.assertEqual(lines[0], "apps: 1, both stores 0, App Store only 1: Toy Winner")
        self.assertEqual(lines[3], "failed sources: 1: Google Play page of Toy Winner (the answer cannot be read)")
        self.assertEqual(len(self.reviews("201")), APPLE_REVIEWS)

    def run_with_an_empty_feed(self, ids, order=""):
        """A run in which Apple's review feed answers with no reviews at all, or one order of it."""
        answer = self.net.__call__
        empty = b'{"feed": {"title": {"label": "iTunes Store: Customer Reviews"}}}'

        def fetch(url, data=None):
            if "/rss/customerreviews/" in url and order in url:
                self.net.calls.append(url)
                return empty
            return answer(url, data)
        lines = []
        genre_research.run(self.work, ids, (), lines.append, fetch, TODAY)
        return lines

    def failed(self):
        return json.loads((self.work / "facts.json").read_text(encoding="utf-8"))["failed"]

    def test_an_empty_review_feed_is_a_failed_source_when_the_store_page_shows_reviews(self):
        self.find()
        self.net.unwritten = ["301"]  # Ratings, and no written review: no reviews are expected.
        self.net.broken = [SITE]  # The site's review address fails too.
        lines = self.run_with_an_empty_feed(["201", "301"])
        self.assertEqual(lines[3], "failed sources: 4: "
                         "App Store reviews of Toy Winner, mostrecent page 1 (the answer holds no reviews); "
                         "App Store web reviews of Toy Winner, mostrecent call 1 (HTTP 500); "
                         "App Store reviews of Toy Winner, mosthelpful page 1 (the answer holds no reviews); "
                         "App Store web reviews of Toy Winner, mosthelpful call 1 (HTTP 500)")
        self.assertEqual(len(self.net.site_calls()), 2)  # Nothing for the app with no written reviews.
        self.assertEqual(len(self.reviews("201")), PLAY_REVIEWS)
        self.assertEqual(self.facts()["201"]["reviews_by_source"], {"feed": 0, "web": 0, "Google Play": PLAY_REVIEWS})
        self.assertEqual(self.reviews("301"), [])
        calls = len(self.net.calls)
        lines = self.run_apps(["201", "301"])  # The feed answers again: only the 3 pages of the failed feed are fetched.
        self.assertEqual(len(self.net.calls) - calls, 3)
        self.assertEqual(len(self.net.site_calls()), 2)
        self.assertEqual(lines[3], "failed sources: none")
        self.assertEqual(len(self.reviews("201")), APPLE_REVIEWS + PLAY_REVIEWS)
        self.assertEqual(self.reviews("301"), [])

    def test_without_the_store_page_the_ratings_decide(self):
        self.find()
        self.net.broken = ["/id302", "/id303", SITE]
        with mock.patch.dict(APPS["303"], ratings=0):
            lines = self.run_with_an_empty_feed(["302", "303"])
        self.assertEqual(lines[3], "failed sources: 6: App Store page of 2 apps (HTTP 500); "
                         "App Store reviews of Small Two, mostrecent page 1 (the answer holds no reviews); "
                         "App Store web reviews of Small Two, mostrecent call 1 (HTTP 500); "
                         "App Store reviews of Small Two, mosthelpful page 1 (the answer holds no reviews); "
                         "App Store web reviews of Small Two, mosthelpful call 1 (HTTP 500)")
        self.assertEqual(len(self.net.site_calls()), 2)  # No ratings and no page: nothing is asked for Small Three.

    def test_failed_sources_of_one_kind_and_one_reason_are_printed_once(self):
        self.find()
        self.net.broken = ["store/apps/details?id=com.test.app302", SITE]
        lines = self.run_with_an_empty_feed(["201", "302", "303"])
        self.assertEqual(lines[3], "failed sources: 13: App Store reviews of 3 apps (the answer holds no reviews); "
                                   "App Store web reviews of 3 apps (HTTP 500); "
                                   "Google Play page of Small Two (HTTP 500)")
        failed = self.failed()  # facts.json keeps every one, in the order of the apps.
        self.assertEqual(len(failed), 13)
        self.assertEqual(failed[6], "App Store reviews of Small Two, mosthelpful page 1 (the answer holds no reviews)")
        self.assertEqual(failed[7], "App Store web reviews of Small Two, mosthelpful call 1 (HTTP 500)")
        self.assertEqual(failed[8], "Google Play page of Small Two (HTTP 500)")
        self.assertEqual(failed[11], "App Store reviews of Small Three, mosthelpful page 1 (the answer holds no reviews)")

    def orders(self, app_id):
        """How many reviews of the app each (store, order) gave."""
        mixed = {}
        for review in self.reviews(app_id):
            mixed[review["store"], review["order"]] = mixed.get((review["store"], review["order"]), 0) + 1
        return mixed

    def test_the_site_gives_the_reviews_when_the_feed_gives_none(self):
        self.find()
        self.net.unwritten = ["301"]
        first = self.run_with_an_empty_feed(["201", "301"])
        self.assertEqual(first[3], "failed sources: none")  # No order is missing.
        self.assertRegex(first[-1], rf"^reviews: {APPLE_REVIEWS + PLAY_REVIEWS} from 1 apps: feed 0, web {APPLE_REVIEWS}, "
                                    rf"Google Play {PLAY_REVIEWS}; expected cost: about \$0\.0[1-9]$")
        # 100 most recent in 5 calls, then 3 calls for the 50 most helpful; 10 of those are among the most recent.
        self.assertEqual([url.split("&offset=")[1] for url in self.net.site_calls()],
                         [f"{offset}&limit=20&sort=recent" for offset in (0, 20, 40, 60, 80)]
                         + [f"{offset}&limit=20&sort=helpful" for offset in (0, 20, 40)])
        self.assertTrue(all("/apps/201/reviews" in url for url in self.net.site_calls()))  # Not for the unwritten app.
        self.assertEqual(self.waits, [0.5] * 7)  # Half a second between two calls.
        self.assertEqual(self.orders("201"), {("App Store", "web-mostrecent"): 100, ("App Store", "web-mosthelpful"): 40,
                                              ("Google Play", "mostrelevant"): 50, ("Google Play", "newest"): 45})
        web = [review for review in self.reviews("201") if review["order"].startswith("web-")]
        self.assertEqual(len({review["id"] for review in web}), APPLE_REVIEWS)
        self.assertTrue(all(review["thumbs"] is None and len(review["text"]) <= 800 for review in web))
        self.assertEqual(self.facts()["201"]["reviews_by_source"],
                         {"feed": 0, "web": APPLE_REVIEWS, "Google Play": PLAY_REVIEWS})
        self.assertEqual(self.reviews("301"), [])
        self.assertEqual(self.failed(), [])

        calls = len(self.net.calls)
        second = self.run_apps(["201", "301"])  # The feed would answer now: neither it nor the site is asked again.
        self.assertEqual(len(self.net.calls), calls)
        self.assertEqual(second[2], "fetched now: 0 requests")
        self.assertEqual((second[3], second[-1]), (first[3], first[-1]))

    def test_the_site_is_asked_only_for_the_feed_order_that_failed(self):
        self.find()
        lines = self.run_with_an_empty_feed(["201"], order="sortby=mosthelpful")
        self.assertEqual([url.split("&offset=")[1] for url in self.net.site_calls()],
                         [f"{offset}&limit=20&sort=helpful" for offset in (0, 20, 40)])
        # The 10 reviews that the feed and the site both give are counted once.
        self.assertEqual(self.orders("201"), {("App Store", "mostrecent"): 100, ("App Store", "web-mosthelpful"): 40,
                                              ("Google Play", "mostrelevant"): 50, ("Google Play", "newest"): 45})
        self.assertEqual(self.facts()["201"]["reviews_by_source"], {"feed": 100, "web": 40, "Google Play": PLAY_REVIEWS})
        self.assertEqual(lines[3], "failed sources: none")
        self.assertRegex(lines[-1], r"^reviews: 235 from 1 apps: feed 100, web 40, Google Play 95; ")

    def test_the_site_stops_when_an_answer_names_no_next_page(self):
        self.find()
        self.net.site_total = {"303": 30}
        lines = self.run_with_an_empty_feed(["303"])
        self.assertEqual([url.split("&offset=")[1] for url in self.net.site_calls()],
                         ["0&limit=20&sort=recent", "20&limit=20&sort=recent",
                          "0&limit=20&sort=helpful", "20&limit=20&sort=helpful"])
        self.assertEqual(self.facts()["303"]["reviews_by_source"]["web"], 50)  # 30, and 20 that only "helpful" names.
        self.assertEqual(lines[3], "failed sources: none")

    def test_capacity_exceeded_is_asked_again_and_then_read(self):
        self.find()
        self.net.busy = {"offset=20&limit=20&sort=recent": 2}
        lines = self.run_with_an_empty_feed(["201"])
        self.assertEqual(len(self.net.site_calls()), 8 + 2)
        self.assertEqual(self.waits, [0.5, 5, 5] + [0.5] * 6)  # 5 seconds before each new try.
        self.assertEqual(lines[3], "failed sources: none")
        self.assertEqual(self.facts()["201"]["reviews_by_source"]["web"], APPLE_REVIEWS)

    def test_after_3_answers_capacity_exceeded_the_site_is_asked_no_more_in_that_run(self):
        self.find()
        self.net.busy = {"apps/302/reviews?platform=web&l=en-US&offset=40&limit=20&sort=recent": 3}
        with mock.patch.object(genre_research, "WORKERS", 1):  # One app after the other: the third call of the second app.
            lines = self.run_with_an_empty_feed(["201", "302", "303"])
        self.assertEqual(len(self.net.site_calls()), 8 + 2 + 3)  # No call after the third such answer.
        self.assertEqual(self.waits.count(5), 2)
        self.assertEqual(lines[3], "failed sources: 8: App Store reviews of 2 apps (the answer holds no reviews); "
                                   "App Store web reviews of 2 apps (HTTP 429)")
        failed = self.failed()
        self.assertEqual(failed[:4], [
            "App Store reviews of Small Two, mostrecent page 1 (the answer holds no reviews)",
            "App Store web reviews of Small Two, mostrecent call 3 (HTTP 429)",
            "App Store reviews of Small Two, mosthelpful page 1 (the answer holds no reviews)",
            "App Store web reviews of Small Two, mosthelpful call 1 (HTTP 429)"])
        by_source = {key: facts["reviews_by_source"]["web"] for key, facts in self.facts().items()}
        self.assertEqual(by_source, {"201": APPLE_REVIEWS, "302": 40, "303": 0})  # What was read is kept.
        self.assertRegex(lines[-1], r"^reviews: 465 from 3 apps: feed 0, web 180, Google Play 285; ")

        calls, site = len(self.net.calls), len(self.net.site_calls())
        lines = self.run_with_an_empty_feed(["201", "302", "303"])  # The next run goes on with the missing orders.
        # Small Two: 3 calls more for the most recent, no feed page for them; a feed page and 3 calls for the most
        # helpful. Small Three: 2 feed pages and 8 calls.
        self.assertEqual((len(self.net.calls) - calls, len(self.net.site_calls()) - site), (3 + 1 + 3 + 2 + 8, 3 + 3 + 8))
        self.assertEqual(lines[3], "failed sources: none")
        by_source = {key: facts["reviews_by_source"]["web"] for key, facts in self.facts().items()}
        self.assertEqual(by_source, {"201": APPLE_REVIEWS, "302": APPLE_REVIEWS, "303": APPLE_REVIEWS})

    def test_add_names_an_app_by_its_link(self):
        self.find()
        lines = self.run_apps([ROYAL], ["https://apps.apple.com/us/app/middle-app/id203"])
        self.assertEqual(lines[0], "apps: 2, both stores 2")
        added = self.plan()["apps"][-1]
        self.assertEqual((added["id"], added["added"], added["mark"]), ("203", True, ""))
        self.assertEqual(len(self.reviews("203")), APPLE_REVIEWS + PLAY_REVIEWS)

    def test_an_unknown_id_and_a_missing_plan_stop_the_run(self):
        with self.assertRaisesRegex(genre_research.ResearchError, "holds no apps.json"):
            self.run_apps([ROYAL])
        self.find()
        calls = len(self.net.calls)
        with self.assertRaisesRegex(genre_research.ResearchError, "no app with the id 203, 999"):
            self.run_apps([ROYAL, "203", "999"])
        self.assertEqual(len(self.net.calls), calls)


if __name__ == "__main__":
    unittest.main()
