"""The Hafs recitations in Fanar, each with the surahs it has and the surahs that carry ayah timings.

python3 scripts/recitations.py public/data/recitations.json

Fanar's public API (api.cms.itqan.dev) is read at build time, every day, so a recitation timed in Fanar is offered for
memorising in the app the next morning, surah by surah, without each device asking Fanar about every recitation.
Output: [{id, reciter, riwayah, title, surahs: [n, ...], timed: [n, ...], k?}], timed recitations first.

k: some recitations' timings were made with a clock of 44 000 for audio at 44 100 Hz, so every time runs 0.227% long and
the last ayah ends, by its timing, after its file does (found Dec 2026 in 18 recitations; the files' sizes agree with their
stated durations, not with the timings). When most of a recitation's timed surahs show that very ratio, k = 44000/44100 is
given and the app multiplies all its times by it.
If Fanar cannot be read the file is left as it was and the app asks Fanar itself, as it did before.
"""
import json, sys, time, urllib.request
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
           "surahs": have, "timed": timed}
    ratios = [max(a["end_ms"] for a in t["ayahs_timings"]) / t["duration_ms"] for t in tracks if t.get("ayahs_timings") and t.get("duration_ms")]
    if ratios and sum(1.0018 < r < 1.0028 for r in ratios) >= len(ratios) / 2:
        row["k"] = round(44000 / 44100, 6)
    return row


with ThreadPoolExecutor(6) as ex:
    rows = [r for r in ex.map(one, recs) if r["surahs"]]
rows.sort(key=lambda r: (-len(r["timed"]), r["reciter"]))
json.dump(rows, open(out, "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print("recitations:", len(rows), "fully timed:", sum(len(r["timed"]) == len(r["surahs"]) for r in rows),
      "partly timed:", sum(0 < len(r["timed"]) < len(r["surahs"]) for r in rows), "untimed:", sum(not r["timed"] for r in rows),
      "| stretched timings corrected:", ", ".join(r["reciter"] for r in rows if r.get("k")) or "none")
