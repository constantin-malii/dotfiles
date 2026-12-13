"""Offline stub tests for arr.py (no network): the `movies` filter and UTF-8 output with a faked get(), then the
real get()/send()/status against a faked urlopen for Plex auth headers, and token redaction."""
import io, json, sys, contextlib
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arr

FAKE = [
    {"title": "Interstellar", "year": 2014, "genres": ["Adventure", "Science Fiction"], "hasFile": True,
     "ratings": {"imdb": {"value": 8.7}}, "movieFile": {"quality": {"quality": {"name": "Bluray-1080p"}}}},
    {"title": "Dune: Part Two", "year": 2024, "genres": ["Science Fiction"], "hasFile": False, "ratings": {"imdb": {"value": 8.4}}},
    {"title": "Source Code", "year": 2011, "genres": ["Thriller", "Science Fiction"], "hasFile": True,
     "ratings": {"imdb": {"value": 7.5}}, "movieFile": {"quality": {"quality": {"name": "WEBDL-1080p"}}}},
    {"title": "Léon: The Professional", "year": 1994, "genres": ["Crime"], "hasFile": True, "ratings": {"imdb": {"value": 8.5}}},
    {"title": "Иван Васильевич меняет профессию", "year": 1973, "genres": ["Comedy", "Science Fiction"], "hasFile": True, "ratings": {}},
]
arr.get = lambda app, endpoint="", **p: FAKE if (app, endpoint) == ("radarr", "movie") else sys.exit("unexpected call")


def run(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        arr.cmd_movies(args)
    return buf.getvalue()


checks = []
o = run(["--genre", "science fiction", "--min-imdb", "7.5", "--have"])
checks.append(("sci-fi >=7.5 have -> Interstellar, Source Code only",
               "Interstellar" in o and "Source Code" in o and "Dune" not in o and "Иван" not in o and "2 match" in o))
o = run(["--genre", "science fiction", "--missing"])
checks.append(("missing -> Dune only", "Dune: Part Two" in o and "Interstellar" not in o and "1 match" in o))
o = run(["--title", "Иван"])
checks.append(("Cyrillic title search + output intact", "Иван Васильевич" in o and "?" not in o.split("|")[1]))
o = run(["--title", "Léon"])
checks.append(("accented title intact", "Léon: The Professional" in o))
try:
    run(["--bogus"])
    checks.append(("unknown option rejected", False))
except SystemExit as e:
    checks.append(("unknown option rejected", "unknown option" in str(e)))

# Plex: token header + JSON Accept, never X-Api-Key, and never the token in the URL
os.environ["MEDIA_ARR_PLEX_KEY"] = "PLEXTOK"
os.environ["MEDIA_ARR_RADARR_KEY"] = "RADKEY"
seen = []


class _Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def _fake_urlopen(req, timeout=None):
    seen.append((req.full_url, {k.lower(): v for k, v in req.header_items()}))
    if req.full_url.endswith("/identity"):
        return _Resp(b'{"MediaContainer": {"version": "1.2.3-test", "claimed": true}}')
    return _Resp(b'{"MediaContainer": {"size": 0}}')


import importlib
real = importlib.reload(arr)  # restore the real get(); the movies stub above is no longer needed
real.urllib.request.urlopen = _fake_urlopen
res = real.get("plex", "library/sections")
url, hdr = seen[-1]
checks.append(("plex get -> :32400/library/sections with X-Plex-Token + JSON Accept",
               url == f"http://{real.HOST}:32400/library/sections" and hdr.get("x-plex-token") == "PLEXTOK"
               and hdr.get("accept") == "application/json" and "x-api-key" not in hdr
               and "PLEXTOK" not in url and res == {"MediaContainer": {"size": 0}}))
real.get("radarr", "system/status")
url, hdr = seen[-1]
checks.append(("radarr still uses X-Api-Key only", hdr.get("x-api-key") == "RADKEY" and "x-plex-token" not in hdr))

real.send("plex", "PUT", "library/sections/4", {"x": 1})
url, hdr = seen[-1]
checks.append(("plex send -> token + JSON Accept + Content-Type, no X-Api-Key",
               hdr.get("x-plex-token") == "PLEXTOK" and hdr.get("content-type") == "application/json"
               and hdr.get("accept") == "application/json" and "x-api-key" not in hdr and "PLEXTOK" not in url))

buf, n = io.StringIO(), len(seen)
try:
    with contextlib.redirect_stdout(buf):
        real.cmd_status("plex")
    calls, o = [u for u, _ in seen[n:]], buf.getvalue()
    ok = (len(calls) == 1 and calls[0].endswith(":32400/identity") and o.startswith("plex 1.2.3-test")
          and "claimed=True" in o and "HTTP" not in o)
except Exception:
    ok = False
checks.append(("status plex -> only /identity, prints version + claimed", ok))

r = real.redact({"MediaContainer": {"Setting": [{"id": "PlexOnlineToken", "value": "SECRET", "default": "D"},
                                                {"id": "FriendlyName", "value": "nas"}],
                                    "authToken": "SECRET2", "accessToken": None, "title": "x"}})
s = json.dumps(r)
checks.append(("redact blanks token settings and *Token fields, keeps the rest",
               "SECRET" not in s and '"nas"' in s and '"title": "x"' in s and "PlexOnlineToken" in s))

for name, ok in checks:
    print(("PASS " if ok else "FAIL ") + name)
sys.exit(0 if all(ok for _, ok in checks) else 1)
