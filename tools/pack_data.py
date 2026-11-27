#!/usr/bin/env python3
"""Împachetează out/ în repo-ul de date: data/<lang>/<metoda>/rep_XX.txt.gz (reproductibil), timings/<lang>.csv,
MANIFEST.sha256, catalog.csv, timings/all.csv.

Folosire:
  python3 tools/pack_data.py out /cale/rng-benchmark-data              # toate limbajele
  python3 tools/pack_data.py out /cale/rng-benchmark-data python c pi  # doar limbajele numite (incremental)

Se poate rula de mai multe ori, pe limbaje diferite: catalogul și manifestul se combină (limbajele repetate se înlocuiesc).
Fiecare fișier comprimat este verificat (decomprimat și comparat cu originalul); la orice diferență scriptul se oprește.
Verifică spațiul înainte: gzip-ul ocupă ~1,7 MB pe fișier (~83 MB pe metodă).
"""
import csv, gzip, hashlib, shutil, sys
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)
src, dst = Path(sys.argv[1]), Path(sys.argv[2])
only = set(sys.argv[3:])

if not src.is_dir():
    sys.exit(f"Nu există folderul sursă: {src}")
try:
    (dst / "timings").mkdir(parents=True, exist_ok=True)
except OSError as e:
    sys.exit(f"Nu pot crea {dst}: {e}\n(verifică calea și permisiunile; pentru disc extern: ls /Volumes)")

langs = sorted(p for p in src.iterdir() if p.is_dir() and (not only or p.name in only))
if only and {p.name for p in langs} != only:
    sys.exit(f"Limbaje inexistente în {src}: {sorted(only - {p.name for p in langs})}")

# estimare de spațiu (aprox. 0,42 din dimensiunea textului)
need = sum(f.stat().st_size for l in langs for f in l.glob("*/rep_*.txt")) * 0.42
free = shutil.disk_usage(dst).free
print(f"Necesar estimat: {need / 2**30:.1f} GiB; liber la destinație: {free / 2**30:.1f} GiB")
if need > free * 0.95:
    sys.exit("Spațiu insuficient la destinație. Eliberează spațiu sau alege alt disc (sau împachetează mai puține limbaje).")

new_rows, packed = [], set()
for ld in langs:
    seeded = {}
    tp = ld / "timings.csv"
    if tp.exists():
        shutil.copy(tp, dst / "timings" / f"{ld.name}.csv")
        for r in csv.DictReader(open(tp)):
            seeded[r["method"]] = r["seed"] != "NA"
    for f in sorted(ld.glob("*/rep_*.txt")):
        out = dst / "data" / ld.name / f.parent.name / (f.name + ".gz")
        out.parent.mkdir(parents=True, exist_ok=True)
        h = hashlib.sha256()
        with open(f, "rb") as fi, open(out, "wb") as fo, gzip.GzipFile(fileobj=fo, mode="wb", mtime=0, compresslevel=9) as gz:
            while True:
                chunk = fi.read(1 << 20)
                if not chunk:
                    break
                h.update(chunk); gz.write(chunk)
        h2 = hashlib.sha256()                       # verificare: decomprimă și compară cu originalul
        with gzip.open(out, "rb") as g:
            while True:
                chunk = g.read(1 << 20)
                if not chunk:
                    break
                h2.update(chunk)
        if h.digest() != h2.digest():
            sys.exit(f"VERIFICARE ESUATA (copia comprimata difera de original): {out}")
        sha = hashlib.sha256(out.read_bytes()).hexdigest()
        new_rows.append(dict(lang=ld.name, method=f.parent.name, rep=int(f.stem.split("_")[1]),
                             seeded=seeded.get(f.parent.name, ""), file=out.relative_to(dst).as_posix(),
                             bytes=out.stat().st_size, sha256=sha))
    packed.add(ld.name)
    print(f"[pack] {ld.name} gata", flush=True)

fields = ["lang", "method", "rep", "seeded", "file", "bytes", "sha256"]
old = []
cp = dst / "catalog.csv"
if cp.exists():
    old = [r for r in csv.DictReader(open(cp)) if r["lang"] not in packed]
rows = sorted(old + [{k: str(v) for k, v in r.items()} for r in new_rows], key=lambda r: (r["lang"], r["method"], int(r["rep"])))
with open(cp, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
(dst / "MANIFEST.sha256").write_text("".join(f"{r['sha256']}  {r['file']}\n" for r in rows))

all_t = []
for tp in sorted((dst / "timings").glob("*.csv")):
    if tp.name != "all.csv":
        all_t += list(csv.DictReader(open(tp)))
if all_t:
    with open(dst / "timings" / "all.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(all_t[0])); w.writeheader(); w.writerows(all_t)
print(f"{len(new_rows)} fișiere noi; catalog total {len(rows)} fișiere în {dst}")
