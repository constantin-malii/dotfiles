#!/usr/bin/env python3
# Tests for station scoring and the play/ask gate.
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import ranking  # noqa: E402


def st(name, source="radiobrowser"):
    return {"name": name, "uri": "x://" + name.replace(" ", "_"), "source": source}


class RankOrderTest(unittest.TestCase):
    def test_exact_match_outranks_substring(self):
        got = ranking.rank_stations("Star 95.9", [st("Touch FM"), st("Star 95.9")])
        self.assertEqual(got[0]["name"], "Star 95.9")

    def test_prefix_outranks_mid_name_substring(self):
        got = ranking.rank_stations("star", [st("Rockstar Radio"), st("Star 95.9")])
        self.assertEqual(got[0]["name"], "Star 95.9")

    def test_unmatched_stations_are_kept_but_last(self):
        # A genre browse returns names that do not contain the query. Dropping them would empty
        # the result and turn a working category request into "I couldn't find a station".
        got = ranking.rank_stations("jazz", [st("Radio Noroc"), st("Smooth Jazz")])
        self.assertEqual([s["name"] for s in got], ["Smooth Jazz", "Radio Noroc"])
        self.assertEqual(len(got), 2)

    def test_ties_keep_music_assistant_order(self):
        got = ranking.rank_stations("fm", [st("Alpha FM"), st("Beta FM")])
        self.assertEqual([s["name"] for s in got], ["Alpha FM", "Beta FM"])

    def test_no_query_leaves_everything_unranked_and_in_order(self):
        got = ranking.rank_stations("", [st("B"), st("A")])
        self.assertEqual([s["name"] for s in got], ["B", "A"])
        self.assertTrue(all(s["_rank"] is None for s in got))

    def test_empty_input_is_empty_output(self):
        self.assertEqual(ranking.rank_stations("x", []), [])
        self.assertEqual(ranking.rank_stations("x", None), [])

    def test_original_dicts_are_not_mutated(self):
        src = st("Star 95.9")
        ranking.rank_stations("Star 95.9", [src])
        self.assertNotIn("_rank", src)


class ConfidenceGateTest(unittest.TestCase):
    def test_the_touch_fm_case_is_withheld(self):
        # THE REGRESSION THIS EXISTS FOR. "chfm" is a substring of "Touch FM" once spaces are
        # dropped, so it ranks as a match -- but it is a weak one, and a real alternative exists.
        # Playing it is how the live system played the wrong station.
        ranked = ranking.rank_stations("chfm", [st("Touch FM"), st("Beach FM 106.3")])
        self.assertFalse(ranking.is_confident(ranked))

    def test_exact_match_plays_even_with_alternatives(self):
        ranked = ranking.rank_stations("Star 95.9", [st("Star 95.9"), st("Star 102")])
        self.assertTrue(ranking.is_confident(ranked))

    def test_prefix_match_plays(self):
        ranked = ranking.rank_stations("star 95", [st("Star 95.9"), st("Wild 95.3")])
        self.assertTrue(ranking.is_confident(ranked))

    def test_a_lone_weak_candidate_is_still_withheld(self):
        # An earlier version played any single candidate on the reasoning that there was "nothing
        # to disambiguate". That is a different claim from "the match is good", and it reproduced
        # the original incident exactly: one incidental substring hit, wrong station plays.
        ranked = ranking.rank_stations("chfm", [st("Touch FM")])
        self.assertFalse(ranking.is_confident(ranked))

    def test_a_lone_exact_candidate_plays(self):
        ranked = ranking.rank_stations("Touch FM", [st("Touch FM")])
        self.assertTrue(ranking.is_confident(ranked))

    def test_a_curated_station_at_the_top_is_trusted(self):
        # A Cyrillic-named favourite scores NO name match against its English handle, so without
        # this rule a hit a human explicitly configured would be withheld.
        ranked = [dict(st("Russkie Pesni"), _rank=None, _curated=True),
                  dict(st("Russian Songs Online"), _rank=2)]
        self.assertTrue(ranking.is_confident(ranked))

    def test_source_favorite_alone_grants_NOTHING(self):
        # THE C1 REGRESSION. radiobrowser.station_from_item() stamps source="favorite" on ANY
        # Music Assistant library item, including one found by nothing but MA's substring search.
        # An earlier gate trusted that field and re-created the Touch FM bug it exists to prevent.
        ranked = [dict(st("Touch FM", source="favorite"), _rank=2),
                  dict(st("Beach FM"), _rank=2)]
        self.assertFalse(ranking.is_confident(ranked))

    def test_an_uncurated_station_in_the_same_position_is_withheld(self):
        # Mirror of the curated case with only the flag removed.
        ranked = [dict(st("Russkie Pesni"), _rank=None),
                  dict(st("Russian Songs Online"), _rank=2)]
        self.assertFalse(ranking.is_confident(ranked))

    def test_empty_is_not_confident(self):
        self.assertFalse(ranking.is_confident([]))
        self.assertFalse(ranking.is_confident(None))

    def test_unranked_top_with_alternatives_is_withheld(self):
        ranked = ranking.rank_stations("something odd", [st("Radio A"), st("Radio B")])
        self.assertFalse(ranking.is_confident(ranked))


class AmbiguousNamesTest(unittest.TestCase):
    def test_caps_the_list(self):
        ranked = [st("A"), st("B"), st("C"), st("D")]
        self.assertEqual(ranking.ambiguous_names(ranked, 2), ["A", "B"])

    def test_skips_blank_names(self):
        self.assertEqual(ranking.ambiguous_names([{"name": ""}, st("B")], 5), ["B"])

    def test_handles_empty(self):
        self.assertEqual(ranking.ambiguous_names([], 3), [])
        self.assertEqual(ranking.ambiguous_names(None, 3), [])


if __name__ == "__main__":
    unittest.main()
