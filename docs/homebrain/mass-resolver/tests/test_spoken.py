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

    def test_scale_words_multiply(self):
        # 100.x and 101.x are ordinary FM frequencies, and this is a natural way to say them.
        self.assertEqual(spoken.normalize("one hundred point three"), "100.3")
        self.assertEqual(spoken.normalize("two thousand"), "2000")

    def test_a_remainder_after_a_scale_is_added_not_concatenated(self):
        # "one hundred three" is 103, not 1003 -- the difference between a real frequency and a
        # query that matches nothing.
        self.assertEqual(spoken.normalize("one hundred three"), "103")
        self.assertEqual(spoken.normalize("one hundred and one point five"), "101.5")
        self.assertEqual(spoken.normalize("one thousand seventy"), "1070")

    def test_common_station_number_readings(self):
        self.assertEqual(spoken.normalize("ten ten"), "1010")
        self.assertEqual(spoken.normalize("six twenty"), "620")
        self.assertEqual(spoken.normalize("kiss one oh eight"), "kiss 108")

    def test_point_is_only_a_decimal_between_numbers(self):
        # "West Point Radio" and "Point Blank FM" are real station-name shapes; rewriting their
        # "point" to "." corrupted the query outright.
        self.assertEqual(spoken.normalize("west point radio"), "west point radio")
        self.assertEqual(spoken.normalize("point blank fm"), "point blank fm")

    def test_digits_the_user_already_said_as_digits_do_not_fuse(self):
        # Only pieces this module GENERATED may fuse. "top 40 2000s" must not become "top 402000s".
        self.assertEqual(spoken.normalize("top 40 2000s"), "top 40 2000s")
        self.assertEqual(spoken.normalize("radio 538 two"), "radio 538 2")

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

    def test_a_spelled_out_initial_is_not_eaten_as_an_article(self):
        # Whisper spells "ABC Jazz" as "a b c jazz". Stripping the article BEFORE fusing initials
        # removed the station's own first letter, leaving "bc jazz" -- which then scored as an
        # anchored match against a real "BC Jazz" and would have played the wrong station.
        self.assertEqual(spoken.normalize("a b c jazz"), "abc jazz")
        self.assertEqual(spoken.normalize("a m radio"), "am radio")
        self.assertEqual(spoken.normalize("a n c radio"), "anc radio")

    def test_a_real_leading_article_is_still_stripped_after_fusing(self):
        self.assertEqual(spoken.normalize("the christmas radio"), "christmas radio")
        self.assertEqual(spoken.normalize("an f m station"), "fm station")

    def test_short_single_letter_call_signs_survive_untouched(self):
        for q in ("q 107", "k love", "z 100", "b 98.5", "la z radio", "m 2 o"):
            self.assertEqual(spoken.normalize(q), q)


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

    def test_variants_are_deduplicated_case_insensitively(self):
        # normalize() lowercases, so without a case-insensitive check every ordinary capitalised
        # name produced a second probe differing only in case -- a wasted round trip on exactly
        # the lookups that are already failing. Asserting on a lowercase input hid this entirely.
        self.assertEqual(spoken.variants("Star 95.9"), ["Star 95.9"])
        self.assertEqual(spoken.variants("Mega Hits"), ["Mega Hits"])

    def test_a_clean_query_produces_no_extra_probes(self):
        # Costs matter: every extra variant is another round trip to Music Assistant.
        self.assertEqual(spoken.variants("smooth jazz"), ["smooth jazz"])
        self.assertEqual(len(spoken.variants("Radio Romania Actualitati")), 1)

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
        # Includes names carrying numbers and single letters, so the number and initial passes are
        # actually exercised -- an earlier version of this test used only plain words, so it
        # asserted a strong safety property while reaching none of the code that could break it.
        for q in ("touch fm", "beach fm", "french fm", "church fm",
                  "wild 95.3", "radio x", "q 107", "k love", "classic fm 100.9"):
            self.assertEqual(spoken.normalize(q), q)

    def test_unrelated_phrases_pass_through_unchanged(self):
        for q in ("play some jazz", "turn it up", "russian songs"):
            self.assertEqual(spoken.normalize(q), q)


if __name__ == "__main__":
    unittest.main()
