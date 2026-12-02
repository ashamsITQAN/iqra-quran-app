"""«المفصل في تجويد كلام الله المنزل»، إعداد أحمد محمود شمس: ayah by ayah, from data/mufassal-tajweed.csv.gz (the export
of the project, one row per ayah: رقم السورة، رقم الآية، المحتوى، الهامش) into the app's per-page content files.
Usage: python3 scripts/mufassal.py <public dir>
Run after the mushaf pages are fetched: it reads public/content/ayah-text to know which page each ayah is on."""
import csv, glob, gzip, io, json, os, sys
dst = sys.argv[1]
csv.field_size_limit(1 << 30)
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "mufassal-tajweed.csv.gz")
ayah_page = {}
for f in sorted(glob.glob(os.path.join(dst, "content/ayah-text/*.json"))):
    for k, v in json.load(open(f, encoding="utf8")).items():
        ayah_page[k] = v["الصفحة"]
if not ayah_page:
    sys.exit("public/content/ayah-text is empty: fetch the pages first")
by_page, rows, missing = {}, 0, []
with gzip.open(src, "rt", encoding="utf-8-sig", newline="") as fh:
    for r in csv.DictReader(fh):
        rows += 1
        key = f"{int(r['رقم السورة'])}:{int(r['رقم الآية'])}"
        if key not in ayah_page: missing.append(key); continue
        text = (r.get("المحتوى") or "").strip()
        if not text: continue
        entry = {"النص": text}
        if (r.get("الهامش") or "").strip(): entry["الهامش"] = r["الهامش"].strip()
        by_page.setdefault(ayah_page[key], {})[key] = entry
out = os.path.join(dst, "content", "mufassal-tajweed"); os.makedirs(out, exist_ok=True)
for n in set(ayah_page.values()):
    json.dump(by_page.get(n, {}), open(os.path.join(out, f"{n:03d}.json"), "w", encoding="utf8"), ensure_ascii=False, separators=(",", ":"))
print(f"mufassal-tajweed: {rows} rows, {sum(len(v) for v in by_page.values())} ayahs on {len(by_page)} pages, not placed: {missing[:10]}")
if missing: sys.exit(1)
