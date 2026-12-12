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

    def test_a_single_weak_candidate_still_plays(self):
        # Nothing to disambiguate, so asking would be noise. Preserves prior behaviour.
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM")]})
        r = play(ma, {"station": "chfm"})
        self.assertTrue(r["played"])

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

    def test_ambiguous_answer_names_the_alternatives(self):
        ma = ScriptedMA({"chfm": [rb_item("u1", "Touch FM"), rb_item("u2", "Beach FM 106.3")]})
        r = play(ma, {"station": "chfm"})
        self.assertIn("Touch FM", r["spoken"])
        self.assertIn("Beach FM 106.3", r["spoken"])


if __name__ == "__main__":
    unittest.main()
