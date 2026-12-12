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

    def test_single_candidate_always_plays(self):
        # Preserves today's behaviour: with nothing to disambiguate, asking would be noise.
        ranked = ranking.rank_stations("chfm", [st("Touch FM")])
        self.assertTrue(ranking.is_confident(ranked))

    def test_a_favourite_at_the_top_is_trusted(self):
        # A Cyrillic-named favourite scores NO name match against its English handle, so without
        # this rule a curated hit would be withheld. by_name() already applied the alias and
        # say_as handles to put it here, so its presence is intentional, not coincidence.
        ranked = [dict(st("Russkie Pesni", source="favorite"), _rank=None),
                  dict(st("Russian Songs Online"), _rank=2)]
        self.assertTrue(ranking.is_confident(ranked))

    def test_a_non_favourite_in_the_same_position_is_withheld(self):
        # Mirror of the above with only `source` changed -- proves the favourite rule is what
        # grants confidence, not the shape of the list.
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
