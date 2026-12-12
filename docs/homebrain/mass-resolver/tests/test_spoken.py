#!/usr/bin/env python3
# Tests for deterministic spoken-query repair.
#
# Every "REAL LOG" case below is a verbatim query from resolver.log that returned candidates=0 on
# the live system. They are the reason this module exists, so they are asserted on directly.
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spoken  # noqa: E402


class NumberWordsTest(unittest.TestCase):
    def test_real_log_star_95_9(self):
        # REAL LOG 2026-12-12: 'star ninety-five point nine' -> candidates=0.
        # "95.9" must appear literally, because that is what substring matching needs.
        self.assertEqual(spoken.normalize("star ninety-five point nine"), "star 95.9")

    def test_spaced_compound_matches_hyphenated(self):
        self.assertEqual(spoken.normalize("star ninety five point nine"), "star 95.9")

    def test_digit_run_concatenates(self):
        self.assertEqual(spoken.normalize("star nine five nine"), "star 959")

    def test_tens_absorbs_following_ones(self):
        self.assertEqual(spoken.normalize("wild ninety five point three"), "wild 95.3")

    def test_teens_are_not_split(self):
        self.assertEqual(spoken.normalize("nashe nineteen"), "nashe 19")

    def test_bare_tens_word_survives_alone(self):
        self.assertEqual(spoken.normalize("radio ninety"), "radio 90")

    def test_oh_reads_as_zero(self):
        self.assertEqual(spoken.normalize("one oh one point one"), "101.1")

    def test_tens_does_not_absorb_zero(self):
        # "ninety oh five" is a digit-style reading; absorbing the zero would give "90" and lose
        # the 5 entirely.
        self.assertEqual(spoken.normalize("ninety oh five"), "9005")

    def test_plain_words_are_untouched(self):
        self.assertEqual(spoken.normalize("smooth jazz"), "smooth jazz")

    def test_existing_digits_are_untouched(self):
        self.assertEqual(spoken.normalize("star 95.9"), "star 95.9")


class InitialsTest(unittest.TestCase):
    def test_real_log_chfm(self):
        # REAL LOG 2026-12-12: 'C H F M' -> candidates=0.
        self.assertEqual(spoken.normalize("c h f m"), "chfm")

    def test_initials_inside_a_longer_query(self):
        self.assertEqual(spoken.normalize("play c h f m please"), "play chfm please")

    def test_single_letter_is_left_alone(self):
        # "radio x" is a real station-name shape. Fusing single letters would corrupt it.
        self.assertEqual(spoken.normalize("radio x"), "radio x")

    def test_two_separate_single_letters_do_not_fuse_across_a_word(self):
        self.assertEqual(spoken.normalize("x radio y"), "x radio y")


class ArticleTest(unittest.TestCase):
    def test_real_log_leading_the_is_stripped(self):
        # REAL LOG: 'Christmas Radio' -> 4 candidates; 'The Christmas Radio' -> 0.
        self.assertEqual(spoken.strip_article("The Christmas Radio"), "Christmas Radio")

    def test_article_inside_the_name_is_kept(self):
        self.assertEqual(spoken.strip_article("Radio The Voice"), "Radio The Voice")

    def test_the_prefix_of_a_word_is_not_stripped(self):
        # "Theme Radio" must not become "me Radio" -- the regex requires a word boundary.
        self.assertEqual(spoken.strip_article("Theme Radio"), "Theme Radio")


class VariantsTest(unittest.TestCase):
    def test_original_is_always_first(self):
        # This is the safety property: an already-correct query is probed unchanged, first, so
        # these rules can only add reach and never take it away.
        v = spoken.variants("Star 95.9")
        self.assertEqual(v[0], "Star 95.9")

    def test_variants_are_deduplicated(self):
        v = spoken.variants("smooth jazz")
        self.assertEqual(len(v), len(set(v)))

    def test_a_clean_query_produces_no_extra_probes(self):
        # Costs matter: every extra variant is another round trip to Music Assistant.
        self.assertEqual(spoken.variants("smooth jazz"), ["smooth jazz"])

    def test_mangled_query_adds_the_repaired_form(self):
        v = spoken.variants("star ninety-five point nine")
        self.assertIn("star 95.9", v)

    def test_empty_query_yields_nothing(self):
        self.assertEqual(spoken.variants(""), [])
        self.assertEqual(spoken.variants(None), [])


class NoHijackTest(unittest.TestCase):
    """The alias table could silently play ANOTHER station. These rules must not be able to."""

    def test_normalization_never_invents_a_station_name(self):
        # Repairing a query must not turn one station's name into a different station's name.
        for q in ("touch fm", "beach fm", "french fm", "church fm"):
            self.assertEqual(spoken.normalize(q), q)

    def test_unrelated_phrases_pass_through_unchanged(self):
        for q in ("play some jazz", "turn it up", "russian songs"):
            self.assertEqual(spoken.normalize(q), q)


if __name__ == "__main__":
    unittest.main()
