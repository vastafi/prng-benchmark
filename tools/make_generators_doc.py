#!/usr/bin/env python3
"""Generează GENERATORS.md din codul sursă, docs/generatoare.csv și (opțional) environment/<limbaj>.txt.
Folosire: python3 tools/make_generators_doc.py [DIR_ENV]   (implicit ../rng-benchmark-data/environment)"""
import csv, sys, collections
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ENV = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "rng-benchmark-data" / "environment"
SRC = {"python": "python/gen.py", "r": "r/gen.R", "c": "c/gen.c", "cpp": "cpp/gen.cpp", "csharp": "csharp/Program.cs",
       "fsharp": "fsharp/Program.fs", "java": "java/Gen.java", "javascript": "javascript/gen.js", "go": "go/main.go",
       "rust": "rust/src/main.rs", "julia": "julia/gen.jl", "octave": "octave/gen.m", "mathematica": "mathematica/gen.wl",
       "php": "php/gen.php", "perl": "perl/gen.pl", "ruby": "ruby/gen.rb", "excel": "excel/RngBenchmark.bas"}
NAME = {"python": "Python", "r": "R", "c": "C", "cpp": "C++", "csharp": "C#", "fsharp": "F#", "java": "Java", "javascript": "JavaScript",
        "go": "Go", "rust": "Rust", "julia": "Julia", "octave": "GNU Octave", "mathematica": "Mathematica", "php": "PHP",
        "perl": "Perl", "ruby": "Ruby", "excel": "Excel (VBA și formule)"}
FENCE = {"python": "python", "r": "r", "c": "c", "cpp": "cpp", "csharp": "csharp", "fsharp": "fsharp", "java": "java",
         "javascript": "javascript", "go": "go", "rust": "rust", "julia": "julia", "octave": "matlab", "mathematica": "text",
         "php": "php", "perl": "perl", "ruby": "ruby", "excel": "vb"}

SPECIAL = {("julia", "xoshiro_1_10_minus1"): "`rand(Xoshiro(s), 1:10, n) .- 1`",
           ("r", "runif_min_max"): "`floor(runif(N, 0, 10))`",
           ("python", "random_choices"): "`random.choices(range(10), k=N)`"}

def cifra(lang, m):
    if (lang, m) in SPECIAL: return SPECIAL[(lang, m)]
    if lang == "excel": return "formulă sau macro Excel (vezi `excel/README.md`)"
    if m.startswith("sample_int_"): return "`sample.int(10, replace=TRUE) - 1` (R, `sample.kind=\"Rejection\"`)"
    if m == "sample_rounding": return "`sample.int` cu `sample.kind=\"Rounding\"` (metoda veche R < 3.6, cu bias mic)"
    if m == "sample_vec": return "`sample(0:9, N, replace=TRUE)`"
    if "floor" in m or m.endswith("_scaled") or m.endswith("scaled"): return "`floor(u·10)`, u uniform în [0,1)"
    if m.endswith("_reject") or "_reject" in m or m.endswith("rejection"): return "octeți aleși uniform; se păstrează `b < 250`, cifra = `b mod 10` (fără bias)"
    if m.endswith("_uid"): return "`std::uniform_int_distribution<int>(0, 9)`"
    if m.endswith("_lemire"): return "întreg mărginit prin metoda Lemire (înmulțire pe 32/64 de biți)"
    if m.endswith("_modulo") or m.endswith("_mod"): return "`x mod 10` (bias mic)"
    return "funcția bibliotecii pentru un întreg în [0, 9] (vezi codul)"

rows = list(csv.DictReader(open(ROOT / "docs" / "generatoare.csv", encoding="utf-8")))
by = collections.defaultdict(list)
for r in rows: by[r["lang"]].append(r)
out = []
w = out.append
w("# Generatoare și limbaje\n")
w("Document generat de `tools/make_generators_doc.py` din codul sursă din repo și din `docs/generatoare.csv`. Nu se editează de mână: se regenerează.\n")
w(f"Sunt **{len(rows)} de metode** în **{len(by)} limbaje/aplicații** (plus π ca set de referință). Fiecare metodă produce 50 de repetări × 4.000.000 de cifre (0..9).\n")
w("## Convenții comune\n")
w("- Ieșire: `out/<limbaj>/<metodă>/rep_01.txt … rep_50.txt`, 4.000.000 de caractere `0`–`9`, fără newline; timpi în `timings.csv`.\n"
  "- Seed (la metodele cu seed): numărul repetării, `1..50`; fără seed → `NA`. Excepții: `cpp/minstd_rand_uid` (seed-uri distanțate egal în ciclu, ca repetările să nu se suprapună) și `excel/vba_rnd_int` (`Rnd -rep`, pentru că `Randomize` ignoră seed-ul pe Mac).\n"
  "- Parametri: variabilele de mediu `N` (4000000), `REPS` (50), `OUT`.\n"
  "- Perioada: o metodă consumă 200 de milioane de valori, deci perioada trebuie să fie mult peste. Vezi coloana „Perioadă” și secțiunea din `README.md`.\n"
  "- Sufixele din nume spun cum se obține cifra: `_floor` = `floor(u·10)`, `_reject` = respingere pe octeți, `_uid` = `uniform_int_distribution`, `_mod` = `x mod 10`, `_lemire` = întreg mărginit Lemire.\n")
w("## Rezumat\n")
w("| Limbaj | Metode | Familii de generatoare |\n|---|---|---|")
for l in SRC:
    fams = sorted({r["familie"] for r in by[l]})
    w(f"| {NAME[l]} | {len(by[l])} | {'; '.join(fams)} |")
w("")
for l, src in SRC.items():
    w(f"## {NAME[l]}\n")
    w(f"Cod: `{src}`.\n")
    ef = ENV / f"{l}.txt"
    if ef.exists():
        lines = [x for x in ef.read_text().splitlines() if x.strip() and not x.startswith(("# ", "os:", "cpu:"))]
        w("Versiuni folosite:\n\n```\n" + "\n".join(lines) + "\n```\n")
    w("| Metodă | Familie | Perioadă | Status | Cum se obține cifra |\n|---|---|---|---|---|")
    for r in by[l]:
        w(f"| `{r['metoda']}` | {r['familie']} | {r['perioada']} | {r['status']} | {cifra(l, r['metoda'])} |")
    w("")
    code = (ROOT / src).read_text(encoding="utf-8", errors="replace")
    w(f"<details><summary>Codul complet ({src}, {len(code.splitlines())} linii)</summary>\n\n````{FENCE[l]}\n{code.rstrip()}\n````\n\n</details>\n")
w("## π\n\nSet de referință: zecimalele lui π, `rep_k` = zecimalele `(k-1)·4.000.000+1 … k·4.000.000`. Cod: `tools/pi_blocks.py`.\n")
(ROOT / "GENERATORS.md").write_text("\n".join(out), encoding="utf-8")
print("GENERATORS.md:", len(rows), "metode,", len("\n".join(out).splitlines()), "linii")
