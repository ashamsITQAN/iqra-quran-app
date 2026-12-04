"""The Hafs recitations in Fanar, each with the surahs it has and the surahs that carry ayah timings.

python3 scripts/recitations.py public/data/recitations.json

Fanar's public API (api.cms.itqan.dev) is read at build time, every day, so a recitation timed in Fanar is offered for
memorising in the app the next morning, surah by surah, without each device asking Fanar about every recitation.
Output: [{id, reciter, riwayah, title, publisher, surahs: [n, ...], timed: [n, ...]}], timed recitations first.
If Fanar cannot be read the file is left as it was and the app asks Fanar itself, as it did before.
"""
import json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

API = "https://api.cms.itqan.dev"
out = sys.argv[1]


def get(path):
    for attempt in range(4):
        try:
            req = urllib.request.Request(API + path, headers={"Accept-Language": "ar", "User-Agent": "iqra-build"})
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


recs = [x for x in get("/recitations/?page_size=200")["results"]
        if x.get("riwayah") and "حفص" in x["riwayah"]["name"] and (x.get("surahs_count") or 0) > 0]


def one(x):
    tracks = get(f"/recitations/{x['id']}/?page_size=114")["results"]
    have = sorted({t["surah_number"] for t in tracks if t.get("audio_url")})
    timed = sorted({t["surah_number"] for t in tracks if t.get("audio_url") and t.get("ayahs_timings")})
    row = {"id": str(x["id"]), "reciter": x["reciter"]["name"], "riwayah": x["riwayah"]["name"], "title": x.get("name") or "",
           "publisher": (x.get("publisher") or {}).get("name") or "", "surahs": have, "timed": timed}
    return row


with ThreadPoolExecutor(6) as ex:
    rows = [r for r in ex.map(one, recs) if r["surahs"]]
# Timings kept in the app itself (public/timings, listed in data/timings.json; Munajjam's work, as for al-Minshawi, which
# Fanar has untimed) count as timed too: they carry each ayah's bounds as well as its words and sentences.
try:
    local = json.load(open(os.path.join(os.path.dirname(out), "timings.json"), encoding="utf8"))
    for r in rows:
        mine = [n for n in local.get(r["id"], []) if os.path.exists(os.path.join(os.path.dirname(out), "..", "timings", r["id"], f"{n:03d}.json"))]
        r["timed"] = sorted(set(r["timed"]) | (set(mine) & set(r["surahs"])))
except FileNotFoundError:
    pass
rows.sort(key=lambda r: (-len(r["timed"]), r["reciter"]))
json.dump(rows, open(out, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("recitations:", len(rows), "fully timed:", sum(len(r["timed"]) == len(r["surahs"]) for r in rows),
      "partly timed:", sum(0 < len(r["timed"]) < len(r["surahs"]) for r in rows), "untimed:", sum(not r["timed"] for r in rows))
