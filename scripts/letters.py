"""The letters of each ayah as written in the app's Madinah mushaf (rasm uthmani), for the reading statistics.

python3 scripts/letters.py public out.json   (reads public/pages/*.svg and public/data/search.json)

A letter is every written letter of the Arabic alphabet, hamza and alif wasla included; the small dagger alif and the small
waw and ya, which are signs over the line, are not counted. Counted so, al-Fatiha has 139 letters and the basmala 19, as
in the classical counts. The whole Quran comes to 325,386; the counts reported from the early scholars differ from each
other (323,671 is the best known) because they counted by different rules.
Output: one number per ayah, in the order of data/search.json.
"""
import glob, json, os, re, sys
root, out = sys.argv[1:3]
LETTER = re.compile("[ء-غف-يٱ]")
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
