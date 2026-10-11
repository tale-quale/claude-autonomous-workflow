"""Tests for genre_research.py: the cases of docs/epics/genre-research.md, "Testing" and
"Error handling". A fake model stands in for the real one, and no test reads the key.

    python test_genre_research.py

Every answer comes from the saved store answers in testdata/, cut down from the test
app of the design. The network call and the model call are replaced: no test uses
the network or a real model, and the work folders are temporary.
"""

import contextlib
import datetime
import io
import itertools
import json
import os
import re
import sys
import tempfile
import threading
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


# The apps of the fake stores. 201, 204 and 401-404 are winners of the top-income chart; 205 and 501 are
# losers; the search shows 202 and 301-307, which are no losers: winners too. 203 has no mark.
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
    def mark(self, ratings, score, released, grossing=(), found_by=("search: match 3",)):
        found = {"id": "1", "ratings": ratings, "score": score, "released": released, "found_by": list(found_by)}
        return genre_research.mark_of(found, dict.fromkeys(grossing), TODAY)

    def test_winners(self):
        self.assertEqual(self.mark(100, 3.0, "2010-01-01", grossing=["1"]), "winner")  # The chart wins over the loser rule.
        self.assertEqual(self.mark(50_000, 4.5, "2020-03-01", grossing=["1"], found_by=["chart"]), "winner")
        self.assertEqual(self.mark(1_999, 4.9, "2025-10-09"), "winner")  # The search shows it, and it is no loser.
        self.assertEqual(self.mark(9_000_000, 4.6, "2012-01-01", found_by=["similar", "search: match 3"]), "winner")

    def test_a_loser_by_score_and_age_whatever_its_number_of_ratings(self):
        for ratings in (1, 285, 80_000, 9_000_000):
            self.assertEqual(self.mark(ratings, 3.99, "2019-01-01"), "loser")
            self.assertEqual(self.mark(ratings, 3.99, "2019-01-01", found_by=["similar"]), "loser")
        self.assertEqual(self.mark(6, 1.0, "2026-07-10"), "loser")  # 92 days old.

    def test_no_losers(self):
        self.assertEqual(self.mark(0, 0, "2019-01-01"), "winner")  # An app with no rating is no loser.
        self.assertEqual(self.mark(500, 3.0, "2026-07-11"), "winner")  # 91 days old: not older.
        self.assertEqual(self.mark(2_000, 4.0, "2019-01-01"), "winner")  # 4.0 is not under 4.0.
        self.assertEqual(self.mark(100, 3.0, ""), "winner")  # No release date: nothing says it is old.

    def test_the_rest(self):
        # Neither the top-income chart nor the search shows it, and it is no loser: no mark.
        self.assertEqual(self.mark(50_000, 4.5, "2020-03-01", found_by=["similar"]), "")
        self.assertEqual(self.mark(9_000_000, 4.6, "2012-01-01", found_by=["chart"]), "")  # The top-free chart only.
        self.assertEqual(self.mark(0, 0, "", found_by=["added"]), "")


def chart_winner(place, found_by=("chart",), search=None):
    return {"id": f"c{place}", "mark": "winner", "ratings": 10, "found_by": list(found_by), "chart": [place, "Puzzle"],
            "search": search}


def search_winner(place):
    return {"id": f"s{place}", "mark": "winner", "ratings": 10, "found_by": ["search: x"], "chart": None, "search": place}


def loser(ratings):
    return {"id": f"l{ratings}", "mark": "loser", "ratings": ratings, "found_by": ["search: x"], "chart": None,
            "search": 100 + ratings}


class SetTest(unittest.TestCase):
    """The proposed set and the list, on apps that are marked already."""

    LINK = {"id": "1", "mark": "winner", "link": True}

    def shown(self, candidates):
        shown = genre_research.propose([self.LINK], candidates)
        ids = [found["id"] for found in shown]
        self.assertEqual(len(ids), len(set(ids)))  # No app twice.
        chosen = [found["id"] for found in shown if found["proposed"]]
        self.assertEqual(chosen, ids[:len(chosen)])  # The set stands first.
        return chosen, ids[len(chosen):], {found["id"]: found for found in shown}

    def test_the_set_of_20_and_at_most_30_lines(self):
        charts = [chart_winner(place, ["similar", "chart"] if place in (12, 15) else ["chart"]) for place in range(1, 31)]
        candidates = [search_winner(place) for place in range(30, 0, -1)] + charts[::-1] \
            + [loser(ratings) for ratings in (2, 4, 1, 3)]
        chosen, spare, apps = self.shown(candidates)
        self.assertEqual(chosen, ["1",  # The link.
                                  # 10 chart winners: first those that the similar apps or a phrase found.
                                  "c12", "c15", "c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8",
                                  "l4", "l3", "l2",  # The 3 losers with the most ratings.
                                  "s1", "s2", "s3", "s4", "s5", "s6"])  # Winners from the search, in the store's order.
        self.assertEqual(spare, ["c9", "s7", "c10", "s8", "c11", "s9", "c13", "s10", "c14", "s11"])  # In turn.
        self.assertEqual(len(chosen) + len(spare), 30)
        self.assertEqual([key for key, found in apps.items() if found["by_search"]],
                         [f"s{place}" for place in range(1, 12)])

    def test_too_many_losers_leave_the_chart_winners_and_the_search_winners_in(self):
        candidates = [loser(ratings) for ratings in range(1, 16)] + [search_winner(place) for place in range(1, 6)] \
            + [chart_winner(place) for place in range(1, 13)]
        chosen, spare, _ = self.shown(candidates)
        self.assertEqual(chosen, ["1"] + [f"c{place}" for place in range(1, 11)]
                         + ["l15", "l14", "l13"]  # Of 15 losers the 3 with the most ratings stay.
                         + [f"s{place}" for place in range(1, 6)])
        self.assertEqual(spare, ["c11", "c12"])  # Spare winners only.

    def test_a_search_result_with_a_chart_place_is_taken_like_any_other(self):
        places = {11: 1, 12: 3}  # Chart place: search place.
        candidates = [chart_winner(place, ["search: x", "chart"], places.get(place, 10 + place)) for place in range(1, 13)]
        candidates += [search_winner(2), search_winner(4)]
        chosen, spare, apps = self.shown(candidates)
        self.assertEqual(chosen, ["1"] + [f"c{place}" for place in range(1, 11)] + ["c11", "s2", "c12", "s4"])
        self.assertEqual(spare, [])
        self.assertRegex(genre_research.line_of(dict(apps["c11"], name="A", score=4.5, released="2020-01-01")),
                         r" search #1 +2020 +winner +yes$")
        self.assertRegex(genre_research.line_of(dict(apps["c1"], name="B", score=4.5, released="2020-01-01")),
                         r" #1 Puzzle +2020 +winner +yes$")

    def test_a_narrow_genre_gives_a_smaller_set(self):
        chosen, spare, _ = self.shown([chart_winner(1), chart_winner(2), loser(5), search_winner(1)])
        self.assertEqual((chosen, spare), (["1", "c1", "c2", "l5", "s1"], []))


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
        for name, what in (("ask_model", "the real model"), ("read_key", "the user's key")):
            guard = mock.patch.object(genre_research, name, side_effect=AssertionError(what))
            guard.start()
            self.addCleanup(guard.stop)

    def find(self, links=(LINK,), terms=("match 3",)):
        lines = []
        genre_research.find(list(links), list(terms), "us", self.work, TODAY, lines.append, self.net)
        return lines

    def run_apps(self, ids, links=()):
        lines = []
        genre_research.gather(self.work, ids, links, lines.append, self.net, TODAY)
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
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 17, 14 winners, 2 losers; set: link, yes or no")
        self.assertEqual(lines[-1], "failed sources: none")
        rows = [line.split()[0] for line in lines[2:-1]]
        # The link; the chart winners, first those that the similar apps or the search found; the losers; then the
        # winners from the search in the store's order. A narrow genre: the set is smaller than 20.
        self.assertEqual(rows, [ROYAL, "201", "204", "401", "402", "403", "404", "205", "501",
                                "202", "301", "302", "303", "304", "305", "306", "307"])
        self.assertRegex(lines[2], r"^1482155847 +Royal Match +4\.7 +3,852,357 +#1 Puzzle +2021 +winner +link$")
        self.assertRegex(lines[3], r"^201 +Toy Winner +4\.7 +5,000,000 +#2 Puzzle +2015 +winner +yes$")
        self.assertRegex(lines[4], r"^204 +Search Winner +4\.8 +4,000,000 +#3 Puzzle +2017 +winner +yes$")
        self.assertRegex(lines[9], r"^205 +Low Score +3\.8 +80,000 +search #3 +2019 +loser +yes$")
        self.assertRegex(lines[10], r"^501 +Free Loser +3\.5 +500 +free #2 Puzzle +2018 +loser +yes$")
        self.assertRegex(lines[11], r"^202 +Most Rated +4\.6 +9,000,000 +search #1 +2012 +winner +yes$")
        self.assertRegex(lines[18], r"^307 +Young App +4\.0 +100 +search #10 +2026 +winner +yes$")
        searches = [url for url in self.net.calls if "itunes.apple.com/search" in url]
        self.assertEqual(searches, ["https://itunes.apple.com/search?term=match+3&entity=software&country=us&limit=200"])
        pages = [url for url in self.net.calls if url.startswith("https://apps.apple.com/us/app/")]
        self.assertEqual(sorted(pages), [f"https://apps.apple.com/us/app/x/id{key}" for key in (ROYAL, "205", "501")])

    def test_apps_json_holds_the_shown_apps(self):
        self.find()
        plan = self.plan()
        self.assertEqual((plan["country"], plan["date"], plan["terms"]), ("us", "2026-10-10", ["match 3"]))
        apps = {found["id"]: found for found in plan["apps"]}
        self.assertEqual(len(apps), 17)
        self.assertNotIn("203", apps)  # Neither a winner nor a loser.
        self.assertEqual(apps["307"]["mark"], "winner")  # Young, so no loser; the search shows it.
        self.assertEqual([key for key, found in apps.items() if found["proposed"]], list(apps))
        royal = apps[ROYAL]
        self.assertEqual((royal["link"], royal["package"], royal["mark"]), (True, "com.dreamgames.royalmatch", "winner"))
        self.assertEqual(apps["201"]["found_by"], ["similar", "chart"])
        self.assertEqual(apps["202"]["found_by"], ["similar", "search: match 3"])
        self.assertEqual(apps["401"]["chart"], [4, "Puzzle"])
        self.assertEqual((apps["202"]["search"], apps["202"]["by_search"]), (1, True))
        self.assertEqual((apps["204"]["search"], apps["204"]["by_search"]), (2, False))  # A chart winner of the set.
        self.assertEqual((apps["205"]["mark"], apps["501"]["mark"]), ("loser", "loser"))

    def test_a_loser_with_no_written_reviews_is_left_out(self):
        self.net.unwritten = ["501"]
        lines = self.find()
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 16, 14 winners, 1 losers "
                                   "(left out: 1 with no written review); set: link, yes or no")
        rows = [line.split()[0] for line in lines[2:-1]]
        self.assertIn("205", rows)
        self.assertNotIn("501", rows)
        self.assertNotIn("501", [found["id"] for found in self.plan()["apps"]])
        self.assertEqual(lines[-1], "failed sources: none")

    def test_a_loser_whose_page_cannot_be_read_stays_in(self):
        self.net.broken = ["/id501"]
        lines = self.find()
        self.assertEqual(lines[-1], "failed sources: 1: App Store page of Free Loser (HTTP 500)")
        self.assertIn("501", [line.split()[0] for line in lines[2:-1]])

    def test_the_losers_with_the_most_ratings_stay(self):
        with mock.patch.object(genre_research, "LOSERS", 1):
            lines = self.find()
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 16, 14 winners, 1 losers "
                                   "(left out: 1 beyond the 1 with the most ratings); set: link, yes or no")
        pages = [url for url in self.net.calls if url.startswith("https://apps.apple.com/us/app/")]
        self.assertEqual(sorted(pages), [f"https://apps.apple.com/us/app/x/id{key}" for key in (ROYAL, "205")])
        self.assertNotIn("501", [line.split()[0] for line in lines[2:-1]])

    def test_the_next_loser_takes_the_place_of_one_with_no_written_reviews(self):
        self.net.unwritten = ["205"]
        with mock.patch.object(genre_research, "LOSERS", 1):
            lines = self.find()
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 16, 14 winners, 1 losers "
                                   "(left out: 1 with no written review); set: link, yes or no")
        rows = [line.split()[0] for line in lines[2:-1]]
        self.assertIn("501", rows)
        self.assertNotIn("205", rows)

    def test_at_most_20_pages_of_losers_are_read(self):
        self.net.unwritten = ["205"]
        with mock.patch.object(genre_research, "LOSER_PAGES", 1):
            lines = self.find()
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 15, 14 winners, 0 losers "
                                   "(left out: 1 with no written review, 1 beyond the 3 with the most ratings); "
                                   "set: link, yes or no")
        pages = [url for url in self.net.calls if url.startswith("https://apps.apple.com/us/app/")]
        self.assertEqual(sorted(pages), [f"https://apps.apple.com/us/app/x/id{key}" for key in (ROYAL, "205")])

    def test_a_wide_genre_gives_a_set_of_20_and_30_lines(self):
        more = {str(key): app(f"Chart {key}", 1_000_000, 4.5, "2016-01-01") for key in range(601, 616)}
        more.update({str(key): app(f"Search {key}", 10, 4.2, "2023-01-01") for key in range(701, 726)})
        more.update({"801": app("Loser A", 300, 3.0, "2020-01-01"), "802": app("Loser B", 6, 2.1, "2026-07-10"),
                     "803": app("No Rating", 0, 0, "2020-01-01"), "804": app("Just 91 Days", 40, 3.0, "2026-07-11")})
        chart = CHARTS[genre_research.GROSSING, PUZZLE] + [str(key) for key in range(601, 616)]
        search = SEARCH + [str(key) for key in range(701, 726)] + ["801", "802", "803", "804"]
        with mock.patch.dict(APPS, more), mock.patch.dict(CHARTS, {(genre_research.GROSSING, PUZZLE): chart}), \
                mock.patch.object(sys.modules[__name__], "SEARCH", search):
            lines = self.find()
        self.assertEqual(lines[1], "genres: Casual, Puzzle; candidates: 60, 56 winners, 3 losers "
                                   "(left out: 1 beyond the 3 with the most ratings); set: link, yes or no")
        rows = [line.split() for line in lines[2:-1]]
        self.assertEqual(len(rows), 30)
        self.assertEqual([row[0] for row in rows if row[-1] != "no"],
                         [ROYAL, "201", "204", "401", "402", "403", "404", "601", "602", "603", "604",  # 10 of the chart.
                          "205", "501", "801",  # The 3 losers with the most ratings, of 4.
                          "202", "301", "302", "303", "304", "305"])  # From the search, in the store's order.
        self.assertEqual([row[0] for row in rows[20:]],
                         ["605", "306", "606", "307", "607", "701", "608", "702", "609", "703"])
        self.assertTrue(all(row[-1] == "no" for row in rows[20:]))
        apps = self.plan()["apps"]
        self.assertEqual([found["id"] for found in apps], [row[0] for row in rows])
        self.assertEqual(sum(1 for found in apps if found["proposed"]), 20)
        self.assertRegex(lines[2 + 28], r"^609 +Chart 609 .* #16 Puzzle +2016 +winner +no$")
        self.assertRegex(lines[2 + 29], r"^703 +Search 703 .* search #13 +2023 +winner +no$")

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
        genre_research.gather(self.work, ["201"], (), lines.append, fetch, TODAY)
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
        genre_research.gather(self.work, ids, (), lines.append, fetch, TODAY)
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


class Model:
    """The fake model: names three themes, and tags each review from its stars. It keeps every prompt."""

    def __init__(self):
        self.prompts = []
        self.lock = threading.Lock()
        self.fails = None  # A problem: every call fails with it.
        self.tags_fail = None  # A problem: every tag call fails with it.
        self.unreadable = []  # A part of a prompt; such a call gets an answer that cannot be read.
        self.once = []  # A part of a prompt; the first such call gets an answer that cannot be read.

    def tag_prompts(self):
        return [prompt for prompt in self.prompts if prompt.startswith("Tag each")]

    def __call__(self, key, prompt, max_tokens):
        if key != "test-key":
            raise AssertionError("the model is called with another key")
        with self.lock:
            self.prompts.append(prompt)
            first = [part for part in self.once if part in prompt]
            self.once = [part for part in self.once if part not in first]
        theme_call = prompt.startswith("Below are")
        if self.fails or self.tags_fail and not theme_call:
            raise genre_research.SourceError(self.fails or self.tags_fail)
        if first or any(part in prompt for part in self.unreadable):
            return "I am sorry, I cannot tag these reviews.", 100, 10, 0.01
        if theme_call:
            return 'Here are the themes:\n["boosters", "Ads", "levels"]', 5000, 20, 0.02
        tags = []
        for number, stars in re.findall(r"^#(\d+) \| (\d) stars \| ", prompt, re.M):
            # 4 and 5 stars like the art (theme 6), the rest dislike the ads (theme 1); 1 star quits, 5 stars share.
            tags.append({"n": int(number), "like": [6]} if int(stars) >= 4 else {"n": int(number), "dislike": [1]})
            if stars == "1":
                tags[-1].update(quit=True, wish="fewer ads please")
            if stars == "5":
                tags[-1].update(share=True, self="I play with my kids")
        return "```json\n" + json.dumps(tags) + "\n```", 3000, 900, 0.01


class ModelTest(WorkTest):
    """`run` after the fetch: themes, tags, counts and the digest, with the fake model."""

    def setUp(self):
        super().setUp()
        self.model = Model()

    def run_all(self, ids, key="test-key"):
        lines = []
        genre_research.run(self.work, ids, (), lines.append, self.net, TODAY, key, self.model)
        return lines

    def digest(self):
        return (self.work / "digest.md").read_text(encoding="utf-8")

    def test_the_last_lines_and_a_second_run_that_calls_no_model(self):
        self.find()
        first = self.run_all([ROYAL, "201", "301"])
        total = 2 * (APPLE_REVIEWS + PLAY_REVIEWS) + APPLE_REVIEWS
        self.assertEqual(first[5], "themes: 12")  # The 10 fixed ones and 2 of the model's 3: "Ads" is there already.
        self.assertEqual(json.loads((self.work / "tags" / "themes.json").read_text(encoding="utf-8")),
                         list(genre_research.FIXED_THEMES) + ["boosters", "levels"])
        # The theme call reads 300 reviews; then 5, 5 and 3 batches.
        self.assertEqual(len(re.findall(r"^#\d+ \| \d stars \| ", self.model.prompts[0], re.M)), 300)
        self.assertEqual(first[6], f"tagged: {total} of {total} reviews, 14 model calls now; untagged: 0")
        self.assertEqual(first[7], "cost: $0.15 in all, 44,000 tokens in and 11,720 out; this run $0.15")
        self.assertEqual(first[8], f"digest file: {self.work / 'digest.md'}")
        digest = self.digest()
        self.assertLessEqual(len(digest), 40_000)
        self.assertEqual(genre_research.picture_size(saved("trailer-frame.jpg")), (480, 360))
        tokens = round(22 * 480 * 360 / 750)  # 18 pictures and 4 trailer frames, all the saved frame.
        self.assertEqual(first[9], f"digest: {len(digest):,} chars (~{round(len(digest) / 4):,} tokens), "
                                   f"22 pictures (~{tokens:,} tokens)")
        self.assertEqual(len(first), 10)

        calls, requests = len(self.model.prompts), len(self.net.calls)
        second = self.run_all([ROYAL, "201", "301"])
        self.assertEqual((len(self.model.prompts), len(self.net.calls)), (calls, requests))
        self.assertEqual(second[6], f"tagged: {total} of {total} reviews, 0 model calls now; untagged: 0")
        self.assertEqual(second[7], "cost: $0.15 in all, 44,000 tokens in and 11,720 out; this run $0.00")
        self.assertEqual(second[9], first[9])
        self.assertEqual(self.digest(), digest)

    def test_one_app_per_batch_and_at_most_50_reviews(self):
        self.find()
        self.run_all([ROYAL, "201", "301"])
        sizes = {}
        for prompt in self.model.tag_prompts():
            name = re.match(r'Tag each of the (\d+) store reviews of the app "(.+?)" below', prompt)
            count = len(re.findall(r"^#\d+ \| \d stars \| ", prompt, re.M))
            self.assertEqual(count, int(name.group(1)))
            sizes.setdefault(name.group(2), []).append(count)
        # Each app's batches hold its reviews and no other: 235, 235 and 140.
        self.assertEqual({name: sorted(found) for name, found in sizes.items()},
                         {"Royal Match": [35, 50, 50, 50, 50], "Toy Winner": [35, 50, 50, 50, 50],
                          "Small One": [40, 50, 50]})
        self.assertIn("\n6 art and visuals: graphics, art style, animation, how the app looks\n",
                      self.model.tag_prompts()[0])  # The themes by number; a fixed one with what it covers.
        self.assertIn("\n11 boosters\n", self.model.tag_prompts()[0])
        tags = json.loads((self.work / "tags" / "301.json").read_text(encoding="utf-8"))
        self.assertEqual(len(tags), APPLE_REVIEWS)
        for review in self.reviews("301"):
            found = tags[f"App Store|{review['id']}"]
            self.assertEqual((found["like"], found["dislike"]),
                             (["art and visuals"], []) if review["stars"] >= 4 else ([], ["ads"]))
            self.assertEqual((found["quit"], found["share"]), (review["stars"] == 1, review["stars"] == 5))

    def test_the_digest_of_a_run(self):
        self.find()
        # 100 reviews from the feed and 40 from the site.
        RunTest.run_with_an_empty_feed(self, ["301"], order="sortby=mosthelpful")
        self.run_all([ROYAL, "201", "301", "205"])
        digest = self.digest()
        self.assertIn("Date 2026-10-10, country us, 4 apps, 845 reviews, 845 tagged, 0 untagged.", digest)
        self.assertIn("Failed sources: none", digest)
        rows = {}  # The first table row of each name.
        for line in digest.splitlines():
            if line.startswith("| "):
                rows.setdefault(line.split(" | ")[0][2:], line)
        self.assertRegex(rows["Toy Winner"], r"^\| Toy Winner \| winner \| App Store \+ Google Play \| 4\.7 \| 5,000,000 \| "
                                             r"#2 Puzzle \| 2015 \| 2026-09 \| Free \| \$1\.99 to \$6\.99 \(3\) \| 334 \| "
                                             r"100,000,000\+ \| Dream Games \(2\) \| 140 / 0 / 95 \| 235 \|$")
        self.assertIn("| 100 / 40 / 0 | 140 |", rows["Small One"])  # Each app's reviews per source.
        self.assertIn("| loser |", rows["Low Score"])
        low = [review for key in (ROYAL, "201", "301") for review in self.reviews(key) if review["stars"] <= 3]
        every = [review for key in (ROYAL, "201", "301") for review in self.reviews(key)]
        self.assertRegex(rows["ads"], rf"^\| ads \| 0% \| 0% \| {round(len(low) / len(every), 3):.0%} \| ")  # Winners.
        self.assertRegex(rows["winners"], r"^\| winners \| 3 \| 610 \| 4\.7 \| ")
        self.assertRegex(rows["losers"], r"^\| losers \| 1 \| 235 \| 3\.8 \| ")
        self.assertIn("## Losers against winners' low-star reviews\n", digest)
        self.assertRegex(digest, r"\n- Small One \(140 reviews; quit \d+%, recommend \d+%\): likes art and visuals \d+%; "
                                 r"dislikes ads \d+%\n")
        quotes = re.findall(r'^- (?:winner|loser): "(.*)" \((.+), (\d) stars\)$', digest, re.M)
        self.assertTrue(quotes)
        self.assertTrue(all(len(text) <= 200 for text, _, _ in quotes))
        self.assertIn("**ads, disliked**", digest)
        self.assertIn("- fewer ads please (", digest)
        self.assertIn("- I play with my kids (", digest)
        text = " ".join(json.loads(saved("lookup.json"))["results"][0]["description"].split())[:400]
        self.assertIn(f"- **Toy Winner** — King Robert’s Match 3 Puzzles: {text}\n", digest)
        self.assertIn("- Toy Winner (winner): pictures/201/icon.jpg, pictures/201/screenshot-1.jpg", digest)
        self.assertIn("pictures/201/trailer-3.jpg", digest)
        counts = json.loads((self.work / "counts.json").read_text(encoding="utf-8"))
        self.assertEqual(counts["apps"]["301"]["reviews"], 140)

    def test_a_batch_that_cannot_be_read_is_tried_once_more(self):
        self.find()
        self.model.once = ['Tag each of the 40 store reviews of the app "Small One"']
        lines = self.run_all(["301"])
        self.assertEqual(len(self.model.prompts), 1 + 3 + 1)
        self.assertEqual(lines[6], "tagged: 140 of 140 reviews, 5 model calls now; untagged: 0")
        self.assertEqual(lines[7], "cost: $0.06 in all, 14,100 tokens in and 2,730 out; this run $0.06")  # Paid too.

    def test_after_the_second_try_the_reviews_count_as_untagged(self):
        self.find()
        self.model.unreadable = ['Tag each of the 40 store reviews of the app "Small One"']
        lines = self.run_all(["301"])
        self.assertEqual(len(self.model.prompts), 1 + 3 + 1)
        self.assertEqual(lines[6], "tagged: 100 of 140 reviews, 5 model calls now; untagged: 40 "
                                   "(the model's answer cannot be read)")
        self.assertIn("140 reviews, 100 tagged, 40 untagged.", self.digest())
        self.assertIn("- Small One (100 reviews; ", self.digest())  # The shares are of the tagged reviews.

        self.model.unreadable = []
        lines = self.run_all(["301"])  # The next run tags what is missing: one batch.
        self.assertEqual(len(self.model.prompts), 5 + 1)
        self.assertEqual(lines[6], "tagged: 140 of 140 reviews, 1 model calls now; untagged: 0")

    def test_no_key_stops_after_the_fetch_and_says_why(self):
        self.find()
        lines = []
        with self.assertRaises(genre_research.ResearchError) as stopped:
            genre_research.run(self.work, ["301"], (), lines.append, self.net, TODAY, None, self.model)
        self.assertEqual(str(stopped.exception), "no model call: the user variable OPENROUTER_API_KEY is not set. "
                                                 "The fetched data stays for the next `run`.")
        self.assertRegex(lines[-1], r"^reviews: 140 from 1 apps: ")
        self.assertEqual(self.model.prompts, [])
        self.assertEqual(len(self.reviews("301")), APPLE_REVIEWS)
        self.assertFalse((self.work / "digest.md").exists())

    def test_a_model_that_does_not_answer_stops_the_run_and_the_next_run_goes_on(self):
        self.find()
        self.model.fails = "the model answers HTTP 402"
        with self.assertRaises(genre_research.ResearchError) as stopped:
            self.run_all(["301"])
        self.assertEqual(str(stopped.exception), "the theme call failed: the model answers HTTP 402. Nothing is tagged; "
                                                 "the fetched data stays for the next `run`.")
        self.assertEqual(len(self.model.prompts), 2)  # Tried once more, then no batch is sent.

        self.model.fails, self.model.tags_fail = None, "the model does not answer: timed out"
        with self.assertRaises(genre_research.ResearchError) as stopped:
            self.run_all(["301"])
        self.assertEqual(str(stopped.exception), "every model call failed: the model does not answer: timed out. "
                                                 "The fetched data stays for the next `run`.")
        self.assertFalse((self.work / "digest.md").exists())

        self.model.tags_fail = None
        calls, requests = len(self.model.prompts), len(self.net.calls)
        lines = self.run_all(["301"])
        self.assertEqual(len(self.net.calls), requests)  # Nothing is fetched again,
        self.assertEqual(len(self.model.prompts) - calls, 3)  # and the themes are not asked again.
        self.assertEqual(lines[6], "tagged: 140 of 140 reviews, 3 model calls now; untagged: 0")

    def test_main_gives_run_the_key_of_the_user_variable(self):
        with mock.patch.object(genre_research, "read_key", return_value="the-key"), \
                mock.patch.object(genre_research, "run") as run:
            code = genre_research.main(["genre_research.py", "run", str(self.work), "--apps", "201,301"], fetch=self.net)
        self.assertEqual(code, 0)
        self.assertEqual(run.call_args.args[:3], (str(self.work), ["201", "301"], []))
        self.assertEqual(run.call_args.kwargs["key"], "the-key")


NUMBERS = itertools.count(1)


def tagged(stars, like=(), dislike=(), tags=True, text="Some words about the game.", **more):
    """A review as `tag_reviews` leaves it."""
    review = {"app": "x", "store": "App Store", "order": "mostrecent", "id": str(next(NUMBERS)), "stars": stars,
              "date": "2026-10-01", "thumbs": 0, "text": text, "tags": None}
    if tags:
        review["tags"] = {"like": list(like), "dislike": list(dislike), "quit": False, "wish": "", "share": False,
                          "self": "", **more}
    return review


def facts_of(app_id, mark, text="Text. " * 200):
    return {"id": app_id, "name": f"App {app_id}", "mark": mark, "link": False, "stores": ["App Store"],
            "apple": {"title": f"App {app_id}", "subtitle": "A subtitle", "text": text, "developer": "Dev",
                      "developer_apps": 3, "price": "Free", "purchases": [["Coins", "$1.99"], ["Gems", "$99.99"]],
                      "released": "2020-01-01", "updated": "2026-09-01", "size_mb": 300, "age": "4+", "score": 4.5,
                      "ratings": 1000, "genres": ["Games"]},
            "google": None, "pictures": [f"pictures/{app_id}/icon.jpg"], "trailer": [], "reviews": 0,
            "reviews_by_source": {"feed": 0, "web": 0, "Google Play": 0}}


def plan_of(fetched):
    return {"date": "2026-10-10", "country": "us",
            "apps": [{"id": facts["id"], "chart": None, "search": 1, "free": None} for facts, _ in fetched]}


class CountTest(unittest.TestCase):
    """Shares, the `weak` mark, the groups and the table of the low-star reviews."""

    def test_shares_are_shares_of_the_tagged_reviews(self):
        themes = ["ads", "difficulty"]
        reviews = [tagged(1, dislike=["ads"], quit=True) for _ in range(8)] \
            + [tagged(5, like=["difficulty"], share=True) for _ in range(4)] \
            + [tagged(3, like=["difficulty"], dislike=["ads", "difficulty"])] + [tagged(4) for _ in range(12)] \
            + [tagged(2, tags=False) for _ in range(5)]  # Untagged reviews are in no share.
        found = genre_research.shares(reviews, themes)
        self.assertEqual((found["reviews"], found["weak"]), (25, False))
        self.assertEqual(found["dislike"], {"ads": 0.36, "difficulty": 0.04})
        self.assertEqual(found["like"], {"ads": 0.0, "difficulty": 0.2})
        self.assertEqual((found["quit"], found["share"]), (0.32, 0.16))

    def test_a_group_with_fewer_than_20_reviews_is_weak(self):
        self.assertTrue(genre_research.shares([tagged(5) for _ in range(19)], ["ads"])["weak"])
        self.assertFalse(genre_research.shares([tagged(5) for _ in range(20)], ["ads"])["weak"])
        empty = genre_research.shares([], ["ads"])
        self.assertEqual((empty["reviews"], empty["weak"], empty["like"]), (0, True, {"ads": 0.0}))

    def test_the_groups(self):
        winner = [tagged(5, like=["ads"]) for _ in range(30)] + [tagged(2, dislike=["ads"]) for _ in range(10)]
        loser = [tagged(1, dislike=["ads"]) for _ in range(6)] + [tagged(3) for _ in range(2)] + [tagged(4)]
        other = [tagged(1, dislike=["ads"]) for _ in range(3)]  # An added app with no mark is in no group of marks.
        groups = genre_research.count_groups([(facts_of("w", "winner"), winner), (facts_of("l", "loser"), loser),
                                              (facts_of("o", ""), other)], ["ads"])
        self.assertEqual({key: group["reviews"] for key, group in groups["apps"].items()}, {"w": 40, "l": 9, "o": 3})
        self.assertEqual({key: group["reviews"] for key, group in groups["stars"].items()}, {"1-2": 19, "3": 2, "4-5": 31})
        self.assertEqual((groups["stars"]["1-2"]["dislike"]["ads"], groups["stars"]["3"]["weak"]), (1.0, True))
        self.assertEqual({key: group["reviews"] for key, group in groups["marks"].items()}, {"winner": 40, "loser": 9})
        self.assertEqual((groups["marks"]["winner"]["like"]["ads"], groups["marks"]["winner"]["dislike"]["ads"]), (0.75, 0.25))
        self.assertEqual((groups["marks"]["loser"]["dislike"]["ads"], groups["marks"]["loser"]["weak"]), (0.667, True))
        self.assertEqual({key: group["reviews"] for key, group in groups["low"].items()}, {"winner": 10, "loser": 8})
        self.assertEqual(groups["low"]["loser"]["dislike"]["ads"], 0.75)

    def low_star(self, losers=20):
        """12 themes; (losers, winners) of each: how many of 20 and of 40 low-star reviews dislike it."""
        named = [(10, 4), (2, 20), (6, 0), (0, 10), (4, 0), (0, 6), (3, 0), (2, 0), (0, 2), (1, 0), (0, 1), (0, 0)]
        themes = [f"t{number}" for number in range(1, 13)]

        def reviews(count, column):
            made = [tagged(2, dislike=[theme for theme, pair in zip(themes, named) if number < pair[column]])
                    for number in range(count)]
            return made + [tagged(5, dislike=["t12"]) for _ in range(30)]  # Not low-star: in no share of this table.
        fetched = [(facts_of("l", "loser"), reviews(losers, 0)), (facts_of("w", "winner"), reviews(40, 1))]
        return themes, fetched, genre_research.count_groups(fetched, themes)

    def test_losers_against_winners_low_star_reviews(self):
        themes, fetched, groups = self.low_star()
        rows = genre_research.low_star_gaps(groups, themes)
        # The 10 biggest gaps of 12; those where the losers are higher first, then the others.
        self.assertEqual([row[0] for row in rows], ["t1", "t3", "t5", "t7", "t8", "t10", "t2", "t4", "t6", "t9"])
        self.assertEqual(rows[0], ("t1", 0.5, 0.1, 0.4))
        self.assertEqual(rows[6], ("t2", 0.1, 0.5, -0.4))
        digest = genre_research.build_digest(plan_of(fetched), fetched, themes, groups, [])
        self.assertIn("## Losers against winners' low-star reviews\n\nReviews with 3 stars or fewer: losers 20, "
                      "winners 40. The share of them that dislikes the theme.\n\n"
                      "| Theme | Losers | Winners | Gap |\n|---|---|---|---|\n| t1 | 50% | 10% | +40 |\n| t3 | 30% | 0% | +30 |",
                      digest)
        self.assertIn("| t2 | 10% | 50% | -40 |\n| t4 | 0% | 25% | -25 |", digest)

    def test_the_table_is_weak_with_fewer_than_20_low_star_reviews_of_losers(self):
        themes, fetched, groups = self.low_star(losers=19)
        digest = genre_research.build_digest(plan_of(fetched), fetched, themes, groups, [])
        self.assertIn("## Losers against winners' low-star reviews (weak)\n\nReviews with 3 stars or fewer: losers 19, "
                      "winners 40.", digest)


class DigestTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = genre_research.Work(Path(tmp.name) / "work")

    def write(self, apps):
        themes = list(genre_research.FIXED_THEMES) + [f"theme number {number}" for number in range(20)]
        fetched = []
        for number in range(apps):
            reviews = [tagged(1 + turn % 5, like=themes[turn % 30:turn % 30 + 2], dislike=themes[(turn + 7) % 30:][:2],
                              text="A long review. " * 60, wish=f"wish {number} {turn}", self=f"player {number} {turn}")
                       for turn in range(60)]
            fetched.append((facts_of(str(number), "winner" if number % 3 else "loser", "A store text. " * 400), reviews))
        groups = genre_research.count_groups(fetched, themes)
        path, size = genre_research.write_digest(self.work, plan_of(fetched), fetched, themes, groups)
        digest = path.read_text(encoding="utf-8")
        self.assertEqual(size, len(digest))
        return digest

    def test_the_digest_holds_at_most_40_000_characters(self):
        digest = self.write(20)
        self.assertLessEqual(len(digest), 40_000)
        self.assertGreater(len(digest), 36_000)  # The quotes take the room that is left.
        for title in ("## Apps", "## Groups", "## Themes", "## Losers against winners' low-star reviews",
                      "## Each app's top likes and dislikes", "## Quotes", "## Wishes", "## Players about themselves",
                      "## Store texts", "## Pictures"):
            self.assertIn(f"\n{title}", digest)
        self.assertEqual(len(re.findall(r"^- wish \d+ \d+ \(App \d+\)$", digest, re.M)), 40)
        self.assertEqual(len(re.findall(r"^- player \d+ \d+ \(App \d+\)$", digest, re.M)), 40)
        quotes = re.findall(r'^- (?:winner|loser): "(.*)" \(App \d+, \d stars\)$', digest, re.M)
        self.assertTrue(quotes)
        self.assertTrue(all(len(text) == 200 for text in quotes))  # Each long review is cut at 200 characters.
        self.assertIn("- **App 0** — A subtitle: " + ("A store text. " * 400)[:400] + "\n", digest)

    def test_too_many_apps_get_shorter_store_texts_and_then_a_cut(self):
        digest = self.write(60)
        self.assertLessEqual(len(digest), 40_000)
        self.assertIn("- **App 0** — A subtitle: " + ("A store text. " * 400)[:100] + "\n", digest)  # 100, not 400.
        self.assertNotIn("(cut at", digest)
        digest = self.write(400)
        self.assertLessEqual(len(digest), 40_000)
        self.assertTrue(digest.endswith("\n\n(cut at 40,000 characters)\n"))


class ReadTest(unittest.TestCase):
    """What the script reads from the model's answers, and from pictures."""

    def test_the_themes_are_the_fixed_ones_and_at_most_20(self):
        answer = json.dumps(["Boosters ", "ads", "boosters", 7, ""] + [f"theme {number}" for number in range(40)])
        themes = genre_research.read_themes("Sure!\n" + answer)
        self.assertEqual(themes[:11], list(genre_research.FIXED_THEMES) + ["boosters"])
        self.assertEqual((len(themes), themes[-1]), (20, "theme 8"))
        with self.assertRaises(ValueError):
            genre_research.read_themes("I have no themes.")

    def test_the_tags_of_a_batch(self):
        themes = ["ads", "difficulty", "story"]
        answer = json.dumps([
            {"n": 1, "like": [3, 3, 9, "2"], "dislike": [1], "quit": True, "wish": "more levels\nplease", "self": "a nurse"},
            {"n": 2, "share": "yes", "quit": 1},  # Only `true` counts.
            {"n": 7, "like": [1]}, {"n": "3", "like": [1]},  # No such review in a batch of 3.
        ])
        tags = genre_research.read_tags(f"```json\n{answer}\n```", 3, themes)
        self.assertEqual(tags, {1: {"like": ["story"], "dislike": ["ads"], "quit": True, "wish": "more levels / please",
                                    "share": False, "self": "a nurse"},
                                2: {"like": [], "dislike": [], "quit": False, "wish": "", "share": False, "self": ""}})
        for answer in ("no list", "[]", '[{"n": 9}]', '["text"]', '[{"n": 1, "like": [1]'):
            with self.assertRaises(genre_research.UNREADABLE):
                genre_research.read_tags(answer, 3, themes)

    def test_the_sample_takes_the_same_number_from_each_app_and_half_with_3_stars_or_fewer(self):
        apps = [(facts_of(str(number), "winner"), [tagged(5) for _ in range(200)] + [tagged(1) for _ in range(100)])
                for number in range(6)]
        apps.append((facts_of("few", "loser"), [tagged(5) for _ in range(45)] + [tagged(2) for _ in range(3)]))
        apps.append((facts_of("none", "loser"), []))
        chosen = genre_research.sample(apps)
        per_app = 300 // 7  # The app with no reviews takes no share.
        self.assertEqual(len(chosen), 7 * per_app)
        ids = {review["id"] for _, reviews in apps[:6] for review in reviews}
        self.assertEqual(sum(1 for review in chosen if review["id"] in ids and review["stars"] <= 3), 6 * (per_app // 2))
        few = [review for review in chosen if review["id"] not in ids]
        self.assertEqual((len(few), sum(1 for review in few if review["stars"] <= 3)), (per_app, 3))  # 5 stars fill up.

    def model_answer(self, reply):
        """`ask_model` with the endpoint replaced: (what it returns or raises, the request it sent)."""
        sent = []

        class Reply(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        def urlopen(request, timeout=None):
            sent.append(request)
            return Reply(json.dumps(reply).encode("utf-8"))
        with mock.patch.object(genre_research.urllib.request, "urlopen", urlopen):
            try:
                return genre_research.ask_model("the-key", "the prompt", 600), sent[0]
            except genre_research.SourceError as error:
                return error, sent[0]

    def test_the_model_call(self):
        reply = {"choices": [{"message": {"content": '["a"]', "reasoning": None}, "finish_reason": "stop"}],
                 "usage": {"prompt_tokens": 20094, "completion_tokens": 244, "cost": 0.0021314}}
        answer, request = self.model_answer(reply)
        self.assertEqual(answer, ('["a"]', 20094, 244, 0.0021314))  # The cost is the one the answer names.
        self.assertEqual(request.full_url, "https://openrouter.ai/api/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer the-key")
        body = json.loads(request.data)
        self.assertEqual((body["model"], body["max_tokens"], body["messages"]),
                         ("anthropic/claude-haiku-5.5", 600, [{"role": "user", "content": "the prompt"}]))
        self.assertEqual(body["reasoning"], {"effort": "medium"})  # The model reasons before it tags (D98).

        del reply["usage"]["cost"]
        answer, _ = self.model_answer(reply)
        self.assertEqual(answer[1:3], (20094, 244))
        self.assertAlmostEqual(answer[3], (20094 * 0.10 + 244 * 0.50) / 1_000_000)  # The price list.

    def test_a_model_answer_with_no_text_is_a_failed_call(self):
        reply = {"choices": [{"message": {"content": None, "reasoning": "Let me think"}, "finish_reason": "length"}],
                 "usage": {"prompt_tokens": 20096, "completion_tokens": 600, "cost": 0.0023096}}
        answer, _ = self.model_answer(reply)
        self.assertIsInstance(answer, genre_research.SourceError)
        self.assertEqual(str(answer), "the model gave no text (it stopped for: length)")
        answer, _ = self.model_answer({"error": {"message": "No credits", "code": 402}})
        self.assertEqual(str(answer), "the model answers an error: No credits")
        answer, _ = self.model_answer({"choices": []})
        self.assertEqual(str(answer), "the model's answer cannot be read")

    def test_the_instructions_for_the_model(self):
        themes = genre_research.themes_prompt([tagged(1, text="Too many ads\nI quit")])
        self.assertTrue(themes.startswith("Below are 1 store reviews"))
        self.assertIn("- not like the ad: the app is not what its own advertisement shows\n", themes)
        self.assertIn("Give at most 10 more themes", themes)
        self.assertIn("never a part or a kind of another theme", themes)
        self.assertTrue(themes.endswith("\n\n#1 | 1 stars | Too many ads / I quit"))  # One line per review.
        tags = genre_research.tags_prompt("My App", [tagged(5, text="Great")], ["ads", "boosters"])
        self.assertTrue(tags.startswith('Tag each of the 1 store reviews of the app "My App" below.'))
        for rule in ("only when the review praises it in its own words", "Never guess",
                     "both lists stay empty", "A plan or a threat to leave is not enough",
                     "take the one theme that fits best"):
            self.assertIn(rule, tags)
        self.assertTrue(tags.endswith("Answer with one JSON array of 1 objects and nothing else.\n\n#1 | 5 stars | Great"))

    def test_the_size_of_a_picture(self):
        self.assertEqual(genre_research.picture_size(saved("trailer-frame.jpg")), (480, 360))
        png = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + (392).to_bytes(4, "big") + (696).to_bytes(4, "big")
        self.assertEqual(genre_research.picture_size(png), (392, 696))
        self.assertIsNone(genre_research.picture_size(b"<html>"))


if __name__ == "__main__":
    unittest.main()
