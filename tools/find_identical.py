#!/usr/bin/env python3
"""Găsește metode care produc fișiere IDENTICE (pe toate cele 50 de repetări).
Folosire: python3 tools/find_identical.py out [--csv out/identical_methods.csv]
Pentru fiecare metodă se face o amprentă din SHA256 al tuturor rep_XX.txt; metodele cu aceeași amprentă sunt echivalente
(același generator + aceeași transformare în 0..9). Pentru analiza statistică numără-le o singură dată."""
import csv, hashlib, sys
from collections import defaultdict
from pathlib import Path

args = sys.argv[1:]
csv_path = None
if "--csv" in args:
    i = args.index("--csv"); csv_path = args[i + 1]; del args[i:i + 2]
src = Path(args[0] if args else "out")
groups = defaultdict(list)
for lang in sorted(p for p in src.iterdir() if p.is_dir() and p.name != "pi"):
    for meth in sorted(p for p in lang.iterdir() if p.is_dir()):
        reps = sorted(meth.glob("rep_*.txt"))
        if not reps:
            continue
        h = hashlib.sha256()
        for r in reps:
            h.update(hashlib.sha256(r.read_bytes()).digest())
        groups[(h.hexdigest(), len(reps))].append(f"{lang.name}/{meth.name}")
dups = [v for v in groups.values() if len(v) > 1]
total = sum(len(v) for v in groups.values())
for v in sorted(dups):
    print(" = ".join(v))
print(f"\n{total} metode, {len(groups)} serii distincte, {len(dups)} grupuri cu rezultate identice")
if csv_path:
    with open(csv_path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["group", "method"])
        for i, v in enumerate(sorted(dups), 1):
            for m in v:
                w.writerow([i, m])
