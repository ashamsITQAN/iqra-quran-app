"""The tajweed-coloured mushaf in the ayah and word window (Ahmad, Dec 2026).

Usage: python3 scripts/tajweed.py public [path to a quran-tajweed checkout]

Takes quran.ws's specialist-reviewed tajweed annotations (github.com/quran-ws/quran-tajweed, the pinned TAG; corpus
CC BY 4.0) as they are, checks that its text is the one the offsets were measured against (its own sha256 digest),
and writes:
  public/content/tajweed-mushaf/{page}.json  {"s:a": {"t": text, "s": [[start, end, rule, focusStart?, focusEnd?], ...],
                                              "x": 1 when its words do not match the printed page's words one to one}}
  public/data/tajweed-rules.json             the rules' names and their topic/category/hukum tree, in Arabic
Offsets are code-point positions in "t". Nothing in the data is corrected here: an ayah whose words differ from the
printed page's is marked, and the app says so rather than guessing the match.
"""
import glob, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata

TAG = "v0.4.3"
out = sys.argv[1]
src = sys.argv[2] if len(sys.argv) > 2 else None
if not src:
    src = os.path.join(tempfile.mkdtemp(), "quran-tajweed")
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--branch", TAG, "https://github.com/quran-ws/quran-tajweed.git", src], check=True)

edition = json.load(open(os.path.join(src, "editions/uthmani-hafs.json"), encoding="utf8"))
notes = json.load(open(os.path.join(src, "packages/annotations/uthmani-hafs.json"), encoding="utf8"))
rules = json.load(open(os.path.join(src, "packages/rules/rules.json"), encoding="utf8"))

ayahs = edition["ayahs"]
order = sorted(ayahs, key=lambda k: tuple(map(int, k.split(":"))))
digest = hashlib.sha256("\u0001".join(k + "\u0000" + ayahs[k] for k in order).encode("utf8")).hexdigest()
if digest != notes["edition"]["sha256"]:
    sys.exit(f"tajweed: the edition's digest {digest} is not the one the annotations name ({notes['edition']['sha256']}); not used")

# where each ayah is printed, and how many words the printed page gives it
page_of = {f"{r[0]}:{r[1]}": r[2] for r in json.load(open(os.path.join(out, "data/search.json"), encoding="utf8"))}
printed = {}
for f in glob.glob(os.path.join(out, "pages/*.svg")):
    for k in re.findall(r'data-word-key="(\d+:\d+):\d+"', open(f, encoding="utf8").read()):
        printed[k] = printed.get(k, 0) + 1

# A word is a run with a letter in it: a sign standing alone between spaces (۞ at a quarter of a hizb) is not a word on the page.
words_of = lambda t: [w for w in t.split(" ") if any(unicodedata.category(c) == "Lo" for c in w)]
pages, odd = {}, []
for k in order:
    if k not in page_of:
        continue
    row = {"t": ayahs[k], "s": notes["spans"].get(k, [])}
    words = len(words_of(ayahs[k]))
    if printed.get(k) and printed[k] != words:
        row["x"] = 1; odd.append(f"{k} (printed {printed[k]}, tajweed text {words})")
    pages.setdefault(page_of[k], {})[k] = row

folder = os.path.join(out, "content/tajweed-mushaf")
os.makedirs(folder, exist_ok=True)
for p, rows in pages.items():
    json.dump(rows, open(os.path.join(folder, f"{p:03d}.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))

by_id = {r["id"]: r for r in rules["rules"]}
meta = {
    "version": notes["corpusVersion"], "tag": TAG,
    "topics": [[t["id"], t["label"]["ar"]] for t in rules["topics"]],
    "cats": [[c["id"], c["label"]["ar"], c["topic"]] for c in rules["categories"] if not c.get("empty")],
    "hukums": [[h["id"], h["label"]["ar"], h["category"]] for h in rules["hukums"]],
    # index in the spans -> [hukum, the case in words]
    "rules": [[by_id[i]["hukum"], (by_id[i].get("label") or {}).get("ar", "")] if i in by_id else ["", ""] for i in notes["ruleIds"]],
}
json.dump(meta, open(os.path.join(out, "data/tajweed-rules.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print(f"tajweed {notes['corpusVersion']} ({TAG}): {len(pages)} pages, {sum(len(v) for v in pages.values())} ayahs, "
      f"{sum(len(r['s']) for v in pages.values() for r in v.values())} spans; words not matching the printed page: {', '.join(odd) or 'none'}")
