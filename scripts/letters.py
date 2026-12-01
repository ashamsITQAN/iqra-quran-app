"""The letters of each ayah as written in the app's Madinah mushaf (rasm uthmani), for the reading statistics.

python3 scripts/letters.py public out.json   (reads public/pages/*.svg and public/data/search.json)

A letter is every written letter of the Arabic alphabet, hamza and alif wasla included, and the letters written small
(Ahmad, 1 Dec 2026: «كل ما ذكرت تعد حروفا»): the dagger alif, the small waw and ya, the small high ya and the small high
noon. The other small marks are signs, not letters: of pause, of iqlab (the small mim), of a silent letter, of prostration.
The whole Quran comes to 337,365 so counted; the counts reported from the early scholars differ from each other
(323,671 is the best known) because they counted by different rules.
Output: one number per ayah, in the order of data/search.json.
"""
import glob, json, os, re, sys
root, out = sys.argv[1:3]
LETTER = re.compile("[\u0621-\u063A\u0641-\u064A\u0671\u0670\u06E5\u06E6\u06E7\u06E8]")   # letters, alif wasla, and the letters written small
per = {}
for f in sorted(glob.glob(os.path.join(root, "pages", "*.svg"))):
    for tag in re.findall(r'<g[^>]*class="word[^"]*"[^>]*>', open(f, encoding="utf8").read()):
        k = re.search(r'data-word-key="([^"]+)"', tag); r = re.search(r'data-rasm-uthmani="([^"]*)"', tag)
        if k and r:
            s, a, w = k.group(1).split(":")
            per.setdefault((int(s), int(a)), {})[int(w)] = len(LETTER.findall(r.group(1)))
rows = json.load(open(os.path.join(root, "data", "search.json"), encoding="utf8"))
counts = [sum(per[(r[0], r[1])].values()) for r in rows]
json.dump(counts, open(out, "w"), separators=(",", ":"))
print("ayat", len(counts), "letters", sum(counts))
