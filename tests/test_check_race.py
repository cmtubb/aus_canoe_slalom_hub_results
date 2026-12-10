import os
import sys
import json
import unittest

REPO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, REPO_DIR)

import ranking

def entry(runs, **extra):
    return {"bib": 1, "firstname": "Ann", "surname": "A", "runs": runs, **extra}

def race(entries, race_format="best_of_two"):
    return {"format": race_format, "classes": {"K1W": entries}}

class TestCheckRace(unittest.TestCase):

    def test_good_runs_pass(self):
        runs = [{"time": 100.5, "penalty": 2, "gates": [0, 2]}, {"status": "DNF", "penalty": 50}]
        self.assertEqual(ranking.check_race(race([entry(runs)])), [])

    def test_run_without_time_or_status(self):
        # The empty 2nd run after a DNS that broke the Tas 2026 K1W page
        problems = ranking.check_race(race([entry([{"status": "DNS"}, {"penalty": 0}])]))

        self.assertEqual(len(problems), 1)
        self.assertIn("K1W #1 Ann A", problems[0])
        self.assertIn("no time and no status", problems[0])

    def test_unknown_status(self):
        problems = ranking.check_race(race([entry([{"status": "DQ"}])]))
        self.assertIn("unknown status", problems[0])

    def test_missing_penalty(self):
        problems = ranking.check_race(race([entry([{"time": 100.0}])]))
        self.assertIn("no valid penalty", problems[0])

    def test_too_many_runs(self):
        problems = ranking.check_race(race([entry([{"time": 100.0, "penalty": 0}] * 3)]))
        self.assertIn("expected 1 or 2 runs", problems[0])

    def test_bad_final_name(self):
        bad = {"bib": 1, "firstname": "Ann", "surname": "A",
               "heats": [{"time": 100.0, "penalty": 0}], "final": {"name": "C", "time": 90.0, "penalty": 0}}
        problems = ranking.check_race(race([bad], "heats_finals"))
        self.assertIn("final has name 'C'", problems[0])

    def test_unknown_format(self):
        problems = ranking.check_race(race([], "fastest_run"))
        self.assertIn("format is 'fastest_run'", problems[0])

class TestRaceFiles(unittest.TestCase):

    def test_every_race_file_passes(self):
        """ Every race file listed in a season's series.json """

        with open(os.path.join(REPO_DIR, "seasons.json"), "rt") as fed:
            seasons = json.load(fed)

        for season in seasons:
            with open(os.path.join(REPO_DIR, season["dir"], "series.json"), "rt") as fed:
                series = json.load(fed)
            for info in series["races"]:
                if info.get("results") is None:
                    continue
                with self.subTest(race=f"{season['dir']}/{info['results']}"):
                    with open(os.path.join(REPO_DIR, season["dir"], info["results"]), "rt") as fed:
                        self.assertEqual(ranking.check_race(json.load(fed)), [])

if __name__ == "__main__":
    unittest.main()
