# Excel - cum generăm cele 50 × 4.000.000 de cifre în VBA

Excel are doar 1.048.576 de rânduri pe coloană, deci **o repetare = o matrice 2000 × 2000 = 4.000.000 de cifre 0..9**, scrisă în fișier pe rânduri (rândul 1, apoi rândul 2, …). 50 de repetări = 50 de fișiere `rep_01.txt … rep_50.txt`, fiecare de exact 4.000.000 de octeți, fără newline.

Macro-ul `RngBenchmark.bas` rulează 9 metode și scrie `out/excel/<metoda>/rep_XX.txt` plus `out/excel/timings.csv` (`lang,method,rep,seed,seconds`, doar timpul de generare).

## Cele 9 metode

| Metodă | Cum se generează | Seed |
|---|---|---|
| `vba_rnd_int` | VBA `Int(Rnd * 10)`, seed prin `Rnd -rep` (rep = 1..50) | da (1..50) |
| `vba_wsf_randbetween` | VBA `WorksheetFunction.RandBetween(0, 9)` într-o buclă (3,8 milioane de apeluri pe repetare) | NA |
| `vba_evaluate_randarray` | VBA `Application.Evaluate("INT(RANDARRAY(2000,2000)*10)")`, fără a atinge foaia | NA |
| `formula_randbetween` | formula `=RANDBETWEEN(0,9)` pe 2000 × 2000 de celule | NA |
| `formula_int_rand` | `=INT(RAND()*10)` | NA |
| `formula_trunc_rand` | `=TRUNC(RAND()*10)` | NA |
| `formula_randarray_int` | `=RANDARRAY(2000,2000,0,9,TRUE)` (o singură formulă cu spill) | NA |
| `formula_int_randarray_float` | `=INT(RANDARRAY(2000,2000)*10)` | NA |
| `formula_randbetween_array` | `RANDBETWEEN` vectorizat cu `SEQUENCE` | NA |

Doar `Rnd` din VBA are seed. Funcțiile foii de calcul (`RAND`, `RANDBETWEEN`, `RANDARRAY`) nu pot fi inițializate, deci `seed = NA`. Metodele `RANDARRAY` cer **Excel 365 sau 2021+**.

## Pas cu pas (testat pe Excel pentru Mac)

### 1. Test mic (obligatoriu înainte de rularea reală)

1. Creează un registru gol (*File → New Blank Workbook*).
2. Salvează-l ca **Excel Macro-Enabled Workbook (.xlsm)** într-un folder al tău, de exemplu `excel_test/`. Macro-ul scrie în `out/excel/` **lângă registru**, deci alege folderul cu grijă.
3. Deschide editorul VBA: *Tools → Macro → Visual Basic Editor* (pe Mac, scurtătura `Option+F11` poate fi blocată; meniul merge întotdeauna).
4. În editor: *File → Import File…* și alege `RngBenchmark.bas`. Apare un modul `RngBenchmark`.
5. Dublu-click pe modul și schimbă temporar în capul fișierului:
   ```vba
   Private Const SIDE As Long = 100
   Private Const REPS As Long = 2
   ```
6. Rulează `RunAll`: *Tools → Macro → Macros… → RunAll → Run*.
7. **Prima dată**, macOS cere acces la fișiere. Apare „Grant File Access”: apasă *Select…* și apoi *Grant Access* pe folderul cerut (aici, folderul registrului sau `Users`/home, după cum cere dialogul).
8. Verifică în `out/excel/`: 9 foldere, fiecare cu `rep_01.txt` și `rep_02.txt` de 10.000 de cifre.
9. Șterge `out/` de test.

### 2. Rularea reală

1. Pune la loc `SIDE = 2000` și `REPS = 50`.
2. Rulează `RunAll` și lasă Excel deschis și calculatorul treaz (fără repaus).
   - `vba_rnd_int` durează sub 1 secundă pe repetare.
   - Formulele (4 milioane de celule) durează câteva secunde pe repetare.
   - `vba_wsf_randbetween` este cea mai lentă (3,8 milioane de apeluri pe repetare); ia zeci de minute în total.
3. La final apare mesajul „Gata: <folder>”. Rezultatul e în `out/excel/`.
4. Copiază `out/excel/` în repo-ul de cod, la `out/excel/`, apoi:
   ```bash
   python3 tools/validate.py out
   python3 tools/find_identical.py out
   ```

## Dacă apare o eroare

**„Run-time error '13': Type mismatch”** la `vba_evaluate_randarray`. `Application.Evaluate` poate întoarce o eroare în loc de matrice (apare după multe repetări, probabil din cauza memoriei). Macro-ul curent reîncearcă de până la 10 ori și apoi se oprește cu un mesaj clar („Generare esuata: …”). Dacă reîncercarea nu ajută: salvează registrul, **închide complet Excel** (*Excel → Quit Excel*), redeschide registrul (Enable Macros) și rulează din nou. Fișierele deja complete (4.000.000 de octeți) sunt sărite, iar `timings.csv` se continuă prin adăugare.

**„Grant File Access” apare pentru fiecare fișier.** După repornirea Excel, macOS poate cere din nou acces. Dacă dialogul cere un singur fișier (nu un folder), nu îl acorda unul câte unul: oprește macro-ul, închide dialogurile și redeschide registrul din folderul în care vrei să scrii.

**Reluare după o oprire.** `RunAll` sare peste fișierele care au deja exact 4.000.000 de octeți și adaugă la `timings.csv` în loc să-l rescrie. Șterge un folder de metodă dacă vrei să-l refaci de la zero.

**Alte observații**
- Comentariile din `.bas` au diacritice; pe Mac importul le poate arăta greșit (`√Ç` etc.). Nu afectează codul.
- Macro-ul creează o foaie temporară `scratch` și o șterge la următoarea rulare.
- Dacă Excel se oprește la jumătatea unei metode, un fișier poate rămâne incomplet: `validate.py` îl semnalează (lungime ≠ 4.000.000).

## Fișiere

| Fișier | Rol |
|---|---|
| `RngBenchmark.bas` | macro-ul principal (`RunAll`, `ExportSheets`) |
| `make_formula_workbook.py` | creează registrele cu formule |
| `powerquery.pq` | variante Power Query |
| `office_script.ts` | Office Script |

## Seed-ul la `vba_rnd_int` (Mac)

Pe Excel pentru Mac, `Rnd -1` urmat de `Randomize rep` **ignora seed-ul**: toate cele 50 de repetari
ieseau identice (aceeasi secventa, md5 identic). Testul din `excel_test/SeedTest.bas` a comparat cinci scheme:
`Randomize rep`, `Randomize rep+0.5`, `Randomize rep*1234.5678`, `Rnd -rep`, `Rnd -rep` + `Randomize`.
Doar `Rnd -rep` (argument negativ, fara `Randomize`) da serii diferite si reproductibile, deci aceasta e schema folosita.

Limitari de stiut (generatorul `Rnd` din VBA e un LCG pe 24 de biti, perioada 2^24 = 16.777.216):
- 50 x 4.000.000 = 200.000.000 de valori > perioada, deci repetarile se suprapun pe aceeasi orbita;
  fisierele sunt diferite, dar nu sunt serii independente.
- Pentru seed-uri consecutive, primele valori difera cu pasi constanti (0,25), deci repetarile sunt corelate.

Regenerare doar a acestei metode: importati `RngBenchmark.bas`, rulati macroul `RunRndInt`
(suprascrie `out/excel/vba_rnd_int`; timpii raman in `Sheet1!A1:A50`, pentru ca macOS poate bloca scrierea `timings.csv`).

