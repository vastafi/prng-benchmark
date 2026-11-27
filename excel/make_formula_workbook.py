#!/usr/bin/env python3
"""Generează în excel/ câte un workbook mic pe metodă (rng_<metoda>.xlsx), cu 50 de foi rep_01..rep_50.
Fiecare foaie are O formulă dinamică în A1 care umple o matrice SIDE x SIDE (implicit 2000 x 2000 = 4.000.000 valori).
Fișierele rămân mici (doar formule); Excel 365/2021+ calculează la deschidere (F9 = regenerare).
Apoi rulezi macro-ul ExportSheets (RngBenchmark.bas) în fiecare workbook.
Folosire: python3 excel/make_formula_workbook.py [SIDE] [REPS]"""
import sys
from pathlib import Path
import xlsxwriter

SIDE = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
REPS = int(sys.argv[2]) if len(sys.argv) > 2 else 50
s = f"{SIDE},{SIDE}"
METHODS = {
    "randarray_int":      f"=RANDARRAY({s},0,9,TRUE)",
    "int_randarray":      f"=INT(RANDARRAY({s})*10)",
    "randbetween_array":  f"=RANDBETWEEN(SEQUENCE({s})*0,SEQUENCE({s})*0+9)",
    "trunc_randarray":    f"=TRUNC(RANDARRAY({s})*10)",
    "randarray_1_10_minus1": f"=RANDARRAY({s},1,10,TRUE)-1",
}
here = Path(__file__).parent
for name, f in METHODS.items():
    out = here / f"rng_{name}.xlsx"
    wb = xlsxwriter.Workbook(out)
    for rep in range(1, REPS + 1):
        ws = wb.add_worksheet(f"rep_{rep:02d}")
        ws.write_dynamic_array_formula(0, 0, 0, 0, f)
    wb.close()
    print("scris", out)
