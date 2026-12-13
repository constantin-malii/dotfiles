#!/usr/bin/env python3
# Integration tests for multi-dimension search, query-form probing, and the play/ask gate.
#
# These drive radio.resolve_radio() end to end against a fake Music Assistant, so they cover the
# wiring that the spoken.py and ranking.py unit tests cannot see.
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import radio  # noqa: E402

RC = {
    "favorites": [
        {"name": "101 SMOOTH JAZZ", "uri": "library://radio/2", "country": "us",
         "language": "en", "genres": ["jazz"]},
        {"name": "Radio Romania Actualitati", "uri": "library://radio/10", "country": "ro",
         "language": "ro", "genres": ["news"]},
    ],
    "aliases": {}, "country_codes": {"romania": "ro"}, "languages": {"romanian": "ro"},
    "genre_synonyms": {"jazz": ["jazz"], "news": ["news"], "rock": ["rock"]},
    "defaults": {"find_internal": 5, "find_speak": 3},
}


def rb_item(uuid, name):
    return {"item_id": uuid, "provider": "radiobrowser", "name": name,
            "uri": "radiobrowser://radio/" + uuid, "media_type": "radio",
            "provider_mappings": [{"provider_domain": "radiobrowser", "available": True}]}


class ScriptedMA(object):
    """Fake MA that answers searches from a per-query script and records the order of probes."""

    def __init__(self, by_query=None, browse=None):
        self._by_query = by_query or {}
        self._browse = browse or []
        self.search_queries = []
        self.browse_paths = []
        self.played = []

    def connect(self):
        pass

    def cmd(self, command, **a):
        if command == "music/search":
            q = a.get("search_query")
            self.search_queries.append(q)
            return {"result": {"radio": self._by_query.get(q, [])}}
        if command == "music/browse":
            self.browse_paths.append(a.get("path"))
            return {"result": {"items": self._browse}}
        return None

    def play(self, q, uri, option="replace"):
        self.played.append((q, uri, option))
        return {"result": {}}

    def close(self):
        pass


class FakeSettings(object):
    queue_id = "q1"
    ceiling_entity = "media_player.ceiling_speakers"
    radio_confirm_after_ms = 0


class FakeCtx(object):
    def __init__(self, ma, radio_cfg=None):
        self._ma = ma
        self.radio_cfg = radio_cfg or RC
        self.settings = FakeSettings()

    def ma_factory(self):
        return self._ma


def play(ma, params, cfg=None):
    ctx = FakeCtx(ma, cfg)
    p = {"mode": "play"}
    p.update(params)
    return radio.resolve_radio(ctx, p, "rid")


class ProbeOrderTest(unittest.TestCase):
    def test_a_working_name_still_costs_exactly_one_probe(self):
        # The cost guarantee. Retries must only be paid by lookups that would have failed anyway.
        ma = ScriptedMA({"Star 95.9": [rb_item("u1", "Star 95.9")]})
        r = play(ma, {"station": "Star 95.9"})
        self.assertEqual(ma.search_queries, ["Star 95.9"])
        self.assertTrue(r["ok"] and r["played"])

    def test_repaired_form_is_tried_when_the_spoken_form_finds_nothing(self):
        # REAL LOG: "star ninety-five point nine" returned candidates=0 against a station that
        # exists. The repaired form must reach MA.
        ma = ScriptedMA({"star 95.9": [rb_item("u1", "Star 95.9")]})
        r = play(ma, {"station": "star ninety-five point nine"})
        self.assertIn("star 95.9", ma.search_queries)
        self.assertEqual(ma.search_queries[0], "star ninety-five point nine")  # original first
        self.assertTrue(r["ok"] and r["played"])
        self.assertEqual(r["uri"], "radiobrowser://radio/u1")

    def test_spelled_out_call_sign_reaches_the_directory(self):
        # REAL LOG: "C H F M" returned candidates=0.
        ma = ScriptedMA({"chfm": [rb_item("u2", "CHFM Star 95.9")]})
        r = play(ma, {"station": "C H F M"})
        self.assertTrue(r["ok"] and r["played"])

    def test_a_curated_alias_is_probed_before_the_raw_text(self):
        # Needing an alias is proof the raw text is bad. It must not get first refusal, or a junk
        # hit on it would be taken and the alias never tried.
        cfg = dict(RC); cfg["aliases"] = {"norok": "Radio Noroc Moldova"}
        ma = ScriptedMA({"Radio Noroc Moldova": [rb_item("u3", "Radio Noroc Moldova")],
                         "norok": [rb_item("u9", "Norok Junk FM")]})
        r = play(ma, {"station": "norok"}, cfg)
        self.assertEqual(ma.search_queries, ["Radio Noroc Moldova"])
        self.assertEqual(r["uri"], "radiobrowser://radio/u3")

    def test_probing_stops_at_the_first_form_that_matches(self):
        # Later forms are trusted less; folding them in would let a repaired guess compete with a
        # station the user named exactly.
        ma = ScriptedMA({"star ninety-five point nine": [rb_item("u1", "Ninety Five FM")],
                         "star 95.9": [rb_item("u2", "Star 95.9")]})
        play(ma, {"station": "star ninety-five point nine"})
        self.assertEqual(ma.search_queries, ["star ninety-five point nine"])

    def test_every_form_is_tried_before_giving_up(self):
        ma = ScriptedMA({})
        r = play(ma, {"station": "The Christmas Radio"})
        self.assertFalse(r["ok"])
        self.assertIn("Christmas Radio", ma.search_queries)   # article stripped
        self.assertGreater(len(ma.search_queries), 1)


class FanOutTest(unittest.TestCase):
    def test_station_and_genre_both_contribute(self):
        # Previously an exclusive if/elif: a request carrying both could only ever be searched as
        # one of them, chosen before anything was known about what exists.
        ma = ScriptedMA({"rock thing": [rb_item("u1", "Rock Thing FM")]},
                        browse=[rb_item("u2", "Genre Rock Station")])
        r = play(ma, {"station": "rock thing", "genre": "rock", "mode": "find"})
        names = [s["name"] for s in r["stations"]]
        self.assertIn("Rock Thing FM", names)
        self.assertIn("Genre Rock Station", names)

    def test_country_and_language_both_browse(self):
        ma = ScriptedMA({}, browse=[rb_item("u1", "Some Station")])
        play(ma, {"country": "Romania", "language": "Romanian", "mode": "find"})
        self.assertEqual(len(ma.browse_paths), 2)

    def test_label_names_every_dimension_asked_for(self):
        # The label is what the user hears back on a miss. With fan-out it must account for
        # everything that was searched, not just the first dimension.
        ma = ScriptedMA({})
        r = play(ma, {"station": "nothing here", "genre": "rock"})
        self.assertFalse(r["ok"])
        self.assertIn("nothing here", r["spoken"])
        self.assertIn("rock", r["spoken"])


class ConfidenceGateTest(unittest.TestCase):
    def test_weak_match_with_an_alternative_asks_instead_of_playing(self):
        # THE REGRESSION THIS EXISTS FOR: "chfm" is a substring of "Touch FM" once spaces are
        # dropped. The live system played Touch FM for a CHFM request.
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM"), rb_item("u2", "Beach FM 106.3")]})
        r = play(ma, {"station": "chfm"})
        self.assertTrue(r["ok"])
        self.assertFalse(r.get("played"))
        self.assertEqual(ma.played, [])
        self.assertIn("not sure which", r["spoken"])

    def test_exact_match_plays_even_when_others_came_back(self):
        ma = ScriptedMA({"Star 95.9": [rb_item("u1", "Star 95.9"), rb_item("u2", "Star 102")]})
        r = play(ma, {"station": "Star 95.9"})
        self.assertTrue(r["played"])
        self.assertEqual(r["uri"], "radiobrowser://radio/u1")

    def test_a_lone_weak_candidate_is_withheld_end_to_end(self):
        # The original incident verbatim: one incidental substring hit, nothing else returned.
        # An earlier version of the gate played it because there was "nothing to disambiguate".
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM")]})
        r = play(ma, {"station": "chfm"})
        self.assertFalse(r.get("played"))
        self.assertEqual(ma.played, [])

    def test_a_library_item_does_not_sneak_past_the_gate(self):
        # C1: station_from_item() stamps source="favorite" on any MA library item, so a gate keyed
        # on that field would play this.
        lib = dict(rb_item("u1", "Touch FM"), provider="library")
        ma = ScriptedMA({"chfm": [lib, rb_item("u2", "Beach FM")]})
        r = play(ma, {"station": "chfm"})
        self.assertFalse(r.get("played"))

    def test_a_genre_request_is_never_gated(self):
        # Genre results legitimately share no words with the query. Gating them would break every
        # working category request.
        ma = ScriptedMA({}, browse=[rb_item("u1", "Alpha"), rb_item("u2", "Beta")])
        r = play(ma, {"genre": "rock"})
        self.assertTrue(r["played"])

    def test_a_country_request_is_never_gated(self):
        ma = ScriptedMA({}, browse=[rb_item("u1", "Alpha"), rb_item("u2", "Beta")])
        r = play(ma, {"country": "Romania"})
        self.assertTrue(r["played"])

    def test_find_mode_is_unaffected_by_the_gate(self):
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM"), rb_item("u2", "Beach FM")]})
        r = play(ma, {"station": "chfm", "mode": "find"})
        self.assertTrue(r["ok"])
        self.assertEqual(len(r["stations"]), 2)

    def test_an_alias_hit_plays_and_is_not_second_guessed(self):
        # C3: the gate scored the RAW spoken text, but the candidates came from the ALIAS probe.
        # match_rank("C H F M", "Star 95.9") is None, so the gate withheld the very station the
        # alias had just correctly identified -- defeating the whole point of the change.
        cfg = dict(RC); cfg["aliases"] = {"chfm": "Star 95.9"}
        ma = ScriptedMA({"Star 95.9": [rb_item("u1", "Star 95.9"),
                                       rb_item("u2", "Star 95.9 Calgary")]})
        r = play(ma, {"station": "C H F M"}, cfg)
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "radiobrowser://radio/u1")

    def test_a_repaired_probe_is_scored_against_the_repaired_form(self):
        # Same bug, non-alias route: the hits came from "star 95.9", so that is what they must be
        # scored against -- not the mangled text that found nothing.
        ma = ScriptedMA({"star 95.9": [rb_item("u1", "Star 95.9"), rb_item("u2", "Star 95.9 FM")]})
        r = play(ma, {"station": "star ninety-five point nine"})
        self.assertTrue(r.get("played"))

    def test_a_failed_station_lookup_does_not_play_a_genre_favourite(self):
        # I1: with fan-out, a station miss falls through to genre favourites. Those carry
        # source="favorite" and no name match, so a gate keyed on that field played an unrelated
        # station on the weakest possible evidence -- worse than the honest miss it replaced.
        ma = ScriptedMA({}, browse=[])
        r = play(ma, {"station": "zzz nonexistent", "genre": "jazz"})
        self.assertFalse(r.get("played"))
        self.assertEqual(ma.played, [])

    def test_the_question_strips_bitrate_cruft_from_names(self):
        # I2: the question is spoken aloud and must be answerable. RadioBrowser names carry
        # quality suffixes that Piper reads out literally, so the question went through the same
        # _disp()/_spoken() discipline every other speech path here already used.
        #
        # NOTE the limit: a Cyrillic RadioBrowser result has no say_as handle to fall back on, so
        # it is still spoken raw. That is a gap in the directory data, not something this path can
        # repair -- only curated favourites carry handles.
        # "ukraine" sits MID-name in both, so neither is anchored and the gate asks.
        ma = ScriptedMA({"ukraine": [rb_item("u1", "Hit FM (UKraine) - 128kb/s"),
                                     rb_item("u2", "Radio Ukraine 320kbps")]})
        r = play(ma, {"station": "ukraine"})
        self.assertFalse(r.get("played"))
        self.assertNotIn("128kb/s", r["spoken"])
        self.assertNotIn("320kbps", r["spoken"])
        self.assertIn("Hit FM (UKraine)", r["spoken"])

    def test_a_fuzzily_matched_favourite_does_NOT_bypass_the_gate(self):
        # THIRD instance of the original bug class, through the favourites path. by_name()'s
        # second pass is a match_rank fuzzy fallback, so with a favourite named "Touch FM" and no
        # alias, "chfm" reaches it at rank 2 through compaction. Curating everything by_name()
        # returned handed that guess full trust and played it.
        cfg = dict(RC)
        cfg["favorites"] = [{"name": "Touch FM", "uri": "library://radio/55", "country": "ca",
                             "language": "en", "genres": ["pop"]}]
        ma = ScriptedMA({"chfm": [rb_item("u2", "Beach FM 106.3")]})
        r = play(ma, {"station": "chfm"}, cfg)
        self.assertFalse(r.get("played"))
        self.assertEqual(ma.played, [])

    def test_an_alias_does_not_vouch_for_every_hit_on_its_target(self):
        # FIFTH instance of the class. The alias author said the phrase means "Star 95.9"; they
        # did not say that every MA substring hit on that string is it. Searching the target also
        # returns "Superstar 95.9" (rank 2, no word boundary), which curating blindly played.
        cfg = dict(RC); cfg["aliases"] = {"chfm": "Star 95.9"}
        ma = ScriptedMA({"Star 95.9": [rb_item("u1", "Superstar 95.9")]})
        r = play(ma, {"station": "chfm"}, cfg)
        self.assertFalse(r.get("played"))
        self.assertEqual(ma.played, [])

    def test_an_alias_still_vouches_for_a_word_boundary_hit_on_its_target(self):
        # The flag must remain earnable, or alias curation does nothing at all.
        #
        # "Radio Star 95.9" carries the target as WORDS but is not anchored -- match_rank 2, below
        # the gate's threshold -- so only curation can play it. An earlier version of this test
        # used "Star 95.9 Calgary", which is a rank-1 prefix the gate accepts on its own, so it
        # passed whether or not alias hits were curated at all.
        cfg = dict(RC); cfg["aliases"] = {"chfm": "Star 95.9"}
        ma = ScriptedMA({"Star 95.9": [rb_item("u1", "Radio Star 95.9"),
                                       rb_item("u2", "Superstar 95.9")]})
        r = play(ma, {"station": "chfm"}, cfg)
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "radiobrowser://radio/u1")

    def test_a_mid_word_substring_does_not_earn_curation(self):
        # "star" sits inside "Mustard Radio" and "ouch" inside "Touch FM". Both score match_rank 2
        # on CLEANED text, with no compaction involved -- so an unpadded substring test handed
        # them full trust and played an unrelated favourite uncontested.
        for query, fav in (("star", "Mustard Radio"), ("ouch", "Touch FM"), ("hit", "White Radio")):
            cfg = dict(RC)
            cfg["favorites"] = [{"name": fav, "uri": "library://radio/55", "country": "ca",
                                 "language": "en", "genres": ["pop"]}]
            cfg["aliases"] = {}
            ma = ScriptedMA({})
            r = play(ma, {"station": query}, cfg)
            self.assertFalse(r.get("played"), "%r must not play %r" % (query, fav))

    def test_a_partial_word_does_not_earn_curation(self):
        # Padding only the LEFT side would let a query match the START of an interior word:
        # " jaz" sits in " 101 smooth jazz". It is a word fragment, not a word, and match_rank
        # scores it 2 -- so the gate must judge it rather than curation waving it through.
        cfg = dict(RC)
        cfg["favorites"] = [{"name": "101 SMOOTH JAZZ", "uri": "library://radio/2",
                             "country": "us", "language": "en", "genres": ["jazz"]}]
        cfg["aliases"] = {}
        ma = ScriptedMA({})
        r = play(ma, {"station": "jaz"}, cfg)
        self.assertFalse(r.get("played"))

    def test_a_whole_word_match_still_earns_curation(self):
        # The padded test must not break the legitimate case it exists to allow.
        ma = ScriptedMA({"smooth jazz": [rb_item("u1", "Smooth Jazz")]})
        r = play(ma, {"station": "smooth jazz"})
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "library://radio/2")

    def test_an_exactly_named_favourite_plays(self):
        # The flag still has to be earned somewhere: naming a favourite outright is the case it
        # exists for.
        ma = ScriptedMA({"101 SMOOTH JAZZ": [rb_item("u1", "Smoothest Jazz Radio")]})
        r = play(ma, {"station": "101 SMOOTH JAZZ"})
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "library://radio/2")

    def test_a_favourite_reached_by_its_say_as_handle_plays(self):
        # say_as handles are folded into the alias map, so resolve_alias turns the handle into the
        # real name before the exactness check -- which is what keeps curation working for a
        # Cyrillic favourite nobody can say.
        cfg = dict(RC)
        cfg["favorites"] = [{"name": "Русское Радио",
                             "uri": "library://radio/88", "say_as": "Russian Radio",
                             "country": "ru", "language": "ru", "genres": ["pop"]}]
        ma = ScriptedMA({})
        r = play(ma, {"station": "Russian Radio"}, cfg)
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "library://radio/88")

    def test_a_curated_station_sorts_above_a_better_scoring_stranger(self):
        # is_confident() only ever looks at the TOP candidate, so ordering and the gate must
        # agree. "101 SMOOTH JAZZ" is a configured favourite but only a rank-2 word match, while
        # the stranger "Smooth Jazz" is an exact rank-0 hit. Sorting on rank alone put the
        # stranger on top, and the gate -- seeing an anchored match -- played it instead of the
        # station the owner had actually configured.
        ma = ScriptedMA({"smooth jazz": [rb_item("u1", "Smooth Jazz")]})
        r = play(ma, {"station": "smooth jazz"})
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "library://radio/2")

    def test_nameless_candidates_fall_back_to_an_honest_miss(self):
        # ambiguous_names() can legitimately return nothing; names[-1] then raised IndexError.
        # Asserting only ok/played is NOT enough -- capability.run() turns the exception into an
        # error result too, so those assertions hold whether or not the guard exists. The honest
        # miss has to be identified by its text.
        ma = ScriptedMA({"chfm": [rb_item("u1", ""), rb_item("u2", "")]})
        r = play(ma, {"station": "chfm"})
        self.assertFalse(r.get("played"))
        self.assertFalse(r["ok"])
        self.assertIn("couldn't find a station", r["spoken"] or "")

    def test_an_alias_hit_whose_name_cannot_be_scored_is_offered_not_played(self):
        # DELIBERATE TRADE-OFF. If the station Music Assistant returns shares no text with the
        # alias target -- a Cyrillic name, say -- there is no evidence it is the right station,
        # only that MA returned it for that search. Trusting that is provenance-not-match, the
        # mistake that produced five separate wrong-station defects in this change.
        #
        # So it is offered rather than played. The cost is one extra turn for an alias pointing at
        # a station that is not a favourite; the fix for anyone who hits it is to add the station
        # as a favourite, which is the curated path.
        cfg = dict(RC); cfg["aliases"] = {"russian songs": "Russkie Pesni"}
        ma = ScriptedMA({"Russkie Pesni": [rb_item("u1", "Русские Песни"),
                                           rb_item("u2", "Other Station")]})
        r = play(ma, {"station": "russian songs"}, cfg)
        self.assertFalse(r.get("played"))
        self.assertTrue(r["ok"])

    def test_a_non_ascii_alias_target_still_plays_when_the_hit_IS_the_target(self):
        # Pins that the case above is a trade-off and NOT a broken exact-match test. _curate_named
        # compares lowercased strings directly, without match.clean, so a non-ASCII target still
        # matches its own name exactly. If this ever withholds, the exactness test has stopped
        # firing and that is a defect, not a judgement call.
        cyr = "Русские Песни"
        cfg = dict(RC); cfg["aliases"] = {"russian songs": cyr}
        ma = ScriptedMA({cyr: [rb_item("u1", cyr), rb_item("u2", "Other Station")]})
        r = play(ma, {"station": "russian songs"}, cfg)
        self.assertTrue(r.get("played"))
        self.assertEqual(r["uri"], "radiobrowser://radio/u1")

    def test_internal_annotations_do_not_leak_to_the_caller(self):
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM"), rb_item("u2", "Beach FM")]})
        r = play(ma, {"station": "chfm"})
        for s in r["stations"]:
            self.assertEqual([k for k in s if k.startswith("_")], [])

    def test_ambiguous_answer_names_the_alternatives(self):
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM"), rb_item("u2", "Beach FM 106.3")]})
        r = play(ma, {"station": "chfm"})
        self.assertIn("Touch FM", r["spoken"])
        self.assertIn("Beach FM 106.3", r["spoken"])


if __name__ == "__main__":
    unittest.main()
