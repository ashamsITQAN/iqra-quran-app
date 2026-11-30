"""Surah introductions (أسماء السورة، فضائلها وخصائصها، المكي والمدني، مقاصدها، موضوعاتها) from Ahmad's document
of «موسوعة التفسير - موقع الدرر السنية», converted to plain text with pandoc (pandoc src.docx -t plain --wrap=none).

python3 scripts/surah_intro.py src.txt public/data/meta.json rows.json [public/data/surah-intro.json]
rows.json: one row per surah with every section and its footnotes (the table Ahmad reviewed);
the app file: {surah: {names, fadail, makki, maqasid, mawduat}}, each footnote written into its place as ¬note¥,
the app's own form for numbered notes (richText). A surah's empty section is left out, so its sub-tab is not shown.
"""
import re, json, sys
src, meta_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
L = open(src, encoding='utf8').read().split('\n')
meta = json.load(open(meta_path, encoding='utf8'))
DIA = re.compile(r'[ً-ْٰـ]')
norm = lambda s: re.sub(r'\s+', ' ', DIA.sub('', s)).strip()
first_fn = next(i for i, l in enumerate(L) if l.startswith('[1] '))
body, fnl = L[:first_fn], L[first_fn:]
# footnotes: "[n] text", continuation paragraphs until the next "[n] "
fn, cur = {}, None
for l in fnl:
    m = re.match(r'^\[(\d+)\]\s+(.*)$', l)
    if m: cur = int(m.group(1)); fn[cur] = [m.group(2).strip()]
    elif cur and l.strip(): fn[cur].append(l.strip())
fn = {k: '\n'.join(v) for k, v in fn.items()}
KIND = [('names', r'^أسماء السورة:$'), ('fadail', r'^(فضائل|فضل)(ها| السورة) وخصائصها:$'), ('makki', r'^بيان المكي والمدني:$'), ('maqasid', r'^مقاصد السورة:$'), ('mawduat', r'^موضوعات السورة:$')]
heads = [i for i, l in enumerate(body) if re.match(KIND[0][1], norm(l))]
assert len(heads) == 114, len(heads)
title_at = []
for h in heads:
    j = h - 1
    while not body[j].strip(): j -= 1
    title_at.append(j)
rows, problems = [], []
for n in range(114):
    a, b = title_at[n], (title_at[n + 1] if n < 113 else len(body))
    title = body[a].strip()
    sec, order, buf = {}, [], None
    for l in body[a + 1:b]:
        k = next((k for k, rx in KIND if re.match(rx, norm(l))), None)
        if k: buf = sec.setdefault(k, []); order.append(k); continue
        if buf is not None and l.strip(): buf.append(l.strip())
    want = [k for k, _ in KIND if k in sec]
    if order != want or any(order.count(k) > 1 for k in order): problems.append((n + 1, title, order))
    # footnotes renumbered per surah, in order of first appearance
    seen = {}
    def mark(m):
        g = int(m.group(1))
        if g not in seen: seen[g] = len(seen) + 1
        return '[' + str(seen[g]) + ']'
    cells = {}
    for k, _ in KIND:
        t = '\n'.join(sec.get(k, []))
        t = re.sub(r'\^\(([^)]*)\)', r'\1', t)
        t = re.sub(r'\[(\d+)\]', mark, t)
        cells[k] = t.strip()
    notes = '\n'.join(f'[{i}] {fn.get(g, "؟")}' for g, i in seen.items())
    missing = [g for g in seen if g not in fn]
    if missing: problems.append((n + 1, 'missing footnotes', missing))
    s = meta['surahs'][str(n + 1)]
    if norm(s['name']).replace('ال', '') not in norm(title).replace('ال', '').replace('إ', 'ا').replace('أ', 'ا') and norm(s['name']).replace('إ','ا').replace('أ','ا').replace('ال','') not in norm(title).replace('إ','ا').replace('أ','ا').replace('ال',''):
        problems.append((n + 1, 'title?', title, s['name']))
    rows.append({'n': n + 1, 'name': s['name'], 'title': title, **cells, 'notes': notes})
json.dump(rows, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('rows', len(rows), 'footnotes', len(fn))
print('with fadail', sum(1 for r in rows if r['fadail']))
for p in problems: print('PROBLEM', p)
for k, _ in KIND: print(k, 'empty in', [r['n'] for r in rows if not r[k]][:20])

if len(sys.argv) > 4:
    app = {}
    for r in rows:
        notes = dict(re.findall(r'^\[(\d+)\] (.*?)(?=\n\[\d+\] |\Z)', r['notes'], flags=re.S | re.M))
        one = {}
        for k, _ in KIND:
            if r[k]: one[k] = re.sub(r'\[(\d+)\]', lambda m: '¬' + notes.get(m.group(1), '').replace('¬', '').replace('¥', '') + '¥', r[k])
        app[str(r['n'])] = one
    json.dump(app, open(sys.argv[4], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print('app file', sys.argv[4])
