"""
Parse Basketball-Reference player index pages (saved as PDFs, one per letter)
into one CSV: name, first season, last season, colleges.
Usage: python parse_bref_index.py <folder of PDFs> ../data/bref_player_index_2026-08-03.csv
Needs pdftotext (poppler). Checks parsed rows against each page's declared player count.
"""
import re, subprocess, sys, glob, csv, os
src, out = sys.argv[1], sys.argv[2]
row = re.compile(r"^\s*(?P<name>[^\d].*?)\s*\*?\s+(?P<frm>(19|20)\d{2})\s+(?P<to>(19|20)\d{2})\s+(?P<pos>[A-Z]{1,2}(-[A-Z])?)\b(?P<rest>.*)$")
bd = re.compile(r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\s*(?P<col>.*)$")
rows, counts = [], {}
for f in sorted(glob.glob(os.path.join(src, "*.pdf"))):
    letter = re.search(r"Starting_with_([A-Z])_", f).group(1)
    txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    declared = re.search(r"(\d+)\s+Players", txt)
    n = 0
    for line in txt.splitlines():
        m = row.match(line)
        if not m or m.group("name").strip() in ("Player",): continue
        name = m.group("name").strip().rstrip("*").strip()
        b = bd.search(m.group("rest")); col = b.group("col").strip() if b else ""
        rows.append(dict(letter=letter, name=name, frm=int(m.group("frm")), to=int(m.group("to")), colleges=col)); n += 1
    counts[letter] = (n, int(declared.group(1)) if declared else None)
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["letter","name","frm","to","colleges"]); w.writeheader(); w.writerows(rows)
bad = {k: v for k, v in counts.items() if v[0] != v[1]}
print("parsed", len(rows), "rows from", len(counts), "letters; letters where parsed != declared:", bad)
