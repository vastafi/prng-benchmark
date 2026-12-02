# prng-benchmark

 **50 de repetări**, fiecare cu **4.000.000 de cifre întregi în {0..9}** (4.000.000 = 2000 × 2000), cu cât mai multe metode (PRNG-uri și surse criptografice).

## Datele generate

Datele (128 de metode + π, 50 × 4.000.000 de cifre fiecare) sunt în repo-ul separat https://github.com/vastafi/prng-benchmark-data, ca arhive în release-ul v1.0: https://github.com/vastafi/prng-benchmark-data/releases/tag/v1.0

## Ce rulezi

```bash
./run_all.sh                       # toate limbajele instalate pe calculatorul tău (restul sunt omise)
./run_all.sh python go rust        # doar unele
python3 tools/pi_blocks.py --source mit    # cifrele lui π (50 × 4.000.000), ~25 s
python3 tools/validate.py out              # verifică fișierele (PRNG: 4.000.000; folderul pi: 4.000.000)
python3 tools/find_identical.py out        # metode cu rezultate identice
tools/pack_langs.sh out ../prng-benchmark-data --delete-after-verify <limbaj>   # împachetare gzip verificată
```

Nu pune nicio variabilă (`N=`, `REPS=`) pentru rularea finală; valorile implicite sunt cele corecte (N=4000000, REPS=50). `N=20000 REPS=3 ./run_all.sh <limbaj>` e doar testul rapid, iar după el șterge `out/`.

## Contractul (același în toate limbajele)

| Ce | Valoare |
|---|---|
| Repetări | 50 |
| Valori / repetare | 4.000.000 (`N`) |
| Interval | întregi 0..9 |
| Seed (la metodele care au) | numărul repetării, 1..50; fără seed → `NA`. Excepție: `cpp/minstd_rand_uid` (vezi „Perioada generatoarelor”) |
| Ieșire | `out/<limbaj>/<metoda>/rep_01.txt … rep_50.txt` |
| Un fișier | exact 4.000.000 de caractere `0`–`9` lipite, fără newline (4.000.000 octeți) |
| Timpi | `out/<limbaj>/timings.csv` (`lang,method,rep,seed,seconds`), doar timpul de generare |

Ordinea la Excel: matricea 2000×2000 citită pe rânduri (Excel are doar 1.048.576 rânduri pe coloană, de aceea matrice).

## Limbaje și aplicații incluse

| Limbaj / aplicație | Fișier | Metode |
|---|---|---|
| Python | `python/gen.py` | `random`, `secrets`, `SystemRandom`, `os.urandom`; NumPy (PCG64, MT19937, Philox, SFC64, RandomState…) |
| R | `r/gen.R` | `sample.int` cu 7 generatoare, `sample`, Rounding/Rejection, `runif` |
| C | `c/gen.c` | `rand`, `random`, PCG32, xoshiro256**, `/dev/urandom` |
| C++ | `cpp/gen.cpp` | `mt19937`, `mt19937_64`, `minstd`, `ranlux48`, `knuth_b`, modulo, `generate_canonical`, `random_device` |
| C# / F# (.NET) | `csharp/`, `fsharp/` | `Random`, `Random.Shared`, `RandomNumberGenerator` |
| Java | `java/Gen.java` | `Random`, `Math.random`, `ThreadLocalRandom`, `SecureRandom`, `SplittableRandom`, L64X128, Xoshiro256++ |
| JavaScript | `javascript/gen.js` | `Math.random`, mulberry32/sfc32/xoshiro128**, `crypto.*` |
| Go | `go/main.go` | `math/rand`, `math/rand/v2` (PCG, ChaCha8), `crypto/rand` |
| Rust | `rust/` | StdRng, SmallRng, ChaCha20, Pcg64Mcg, Xoshiro, thread_rng, getrandom |
| Julia | `julia/gen.jl` | Xoshiro, MersenneTwister, RandomDevice, floor, buclă |
| MATLAB | `matlab/gen.m` | `randi`, `floor(rand*10)` cu twister, combRecursive, multFibonacci, philox, threefry — **nerulat** (nu aveam MATLAB) |
| GNU Octave | `octave/gen.m` | `randi` și `floor(rand*10)` cu `rand('twister')` și `rand('seed')`; înlocuiește MATLAB (generatoare diferite, de aceea e etichetat `octave`) |
| Mathematica | `mathematica/gen.wl` | `RandomInteger` cu ExtendedCA, MersenneTwister, Legacy, Congruential, Rule30CA, MKL…; `RandomChoice` |
| PHP | `php/gen.php` | `rand`, `mt_rand`, `random_int`, `lcg_value`, `Random\Randomizer` (Mt19937, PCG64, Xoshiro, Secure) |
| Perl | `perl/gen.pl` | `rand` (cu seed), `/dev/urandom` |
| Ruby | `ruby/gen.rb` | `Random`, `Kernel#rand`, `SecureRandom`, `Random.urandom` |
| Excel | `excel/` | 9 metode: formule (`RANDBETWEEN`, `INT(RAND()*10)`, `TRUNC`, `RANDARRAY`) și VBA (`Rnd`, `RandBetween`, `Evaluate`); în plus Power Query, Office Scripts, ToolPak (netestate). Ghid pas cu pas: `excel/README.md` |
| π | `tools/pi_blocks.py` | set de referință, nu generator |

## Starea datelor (generate și validate)

Generate pe un MacBook (arm64, macOS) și validate cu `tools/validate.py`: **128 de metode în 17 limbaje/aplicații + π**, fiecare cu 50 de fișiere × 4.000.000 de cifre, 0 erori de structură.

| Limbaj | Metode | Limbaj | Metode |
|---|---|---|---|
| Python | 14 | C# | 7 |
| R | 11 | Go | 7 |
| Java | 10 | Julia | 7 |
| Excel | 9 | C | 6 |
| PHP | 9 | Ruby | 5 |
| C++ | 8 | F# | 4 |
| JavaScript | 8 | Octave | 4 |
| Mathematica | 8 | Perl | 3 |
| Rust | 8 | π | 1 (50 blocuri) |

### Metode care dau rezultate identice

Unele metode folosesc același generator și aceeași transformare, deci produc fișiere identice (în toate cele 50 de repetări). `python3 tools/find_identical.py out` le găsește; la analiză numără fiecare grup o singură dată. **128 de metode = 104 serii distincte**:

- `cpp/mt19937_uid` = `python/np_randomstate_randint` = `ruby/kernel_srand_rand` = `ruby/random_new_rand`
- `csharp/linq_random_next` = `csharp/random_next` = `csharp/random_nextdouble_floor` = `fsharp/random_next_array_init` = `fsharp/random_next_seq`
- `java/random_ints_stream` = `java/random_nextInt`
- `julia/xoshiro_1_10_minus1` = `julia/xoshiro_loop` = `julia/xoshiro_rand_range`
- `mathematica/randomchoice_range` = `mathematica/randominteger_extendedca`
- `mathematica/randominteger_legacy` = `mathematica/randominteger_rule30ca`
- `octave/floor_rand_seed` = `octave/randi_seed`
- `octave/floor_rand_twister` = `octave/randi_twister` = `python/random_choices` = `python/random_floor`
- `perl/rand_floor` = `perl/rand_int_scaled`
- `php/mt_rand_fn` = `php/rand_fn` = `php/randomizer_mt19937`
- `python/random_randint` = `python/random_randrange`
- `r/runif_floor` = `r/runif_min_max` = `r/sample_rounding`
- `r/sample_int_Mersenne_Twister` = `r/sample_vec`
- `rust/smallrng` = `rust/xoshiro256pp`

Lista poate fi nouă pentru alte versiuni de limbaj: seed-urile sunt reproductibile doar în aceeași versiune.

### Probleme întâlnite (și rezolvate)

- **PHP 8.4:** `lcg_value()` e depreciată și umplea jurnalul cu avertismente; `gen.php` le ascunde.
- **JavaScript:** starea inițială pentru `sfc32` și `xoshiro128**` se derivă prin `mulberry32`; altfel seed-urile 2 și 3 dădeau aceeași stare.
- **Excel:** `Application.Evaluate` a dat odată o eroare în matrice (Type mismatch); macro-ul reîncearcă acum automat. Detalii în `excel/README.md`.
- **macOS:** bash 3.2 nu are `declare -A` (de aceea `tool_for()` folosește `case`); fișierele descărcate din chat nu au drept de executare (`chmod +x run_all.sh tools/*.sh`).
- **Disc:** 50 × 4.000.000 pentru ~130 de metode ocupă ~25 GB necomprimat (~8 GB gzip). Folosește `tools/pack_langs.sh` pentru a împacheta limbaj cu limbaj.

## Cifrele lui π

`rep_k` = zecimalele `(k-1)·4.000.000+1 … k·4.000.000` de după virgulă (fără „3”). Se descarcă doar începutul din [pi-billion.txt de la MIT](https://stuff.mit.edu/afs/sipb/contrib/pi/pi-billion.txt) (~200 MB), iar scriptul verifică 20 de poziții aleatoare cu [pi.delivery](https://api.pi.delivery/v1/pi?start=0&numberOfDigits=100). Alte moduri: `--source file --file pi.txt`, `--source compute` (Chudnovsky local), `--source pidelivery`. Ieșire: `out/pi/pi_decimals/rep_01..50.txt` + `out/pi/blocks.csv`. `validate.py` așteaptă automat 4.000.000 de cifre în folderul `pi`.


## Unelte suplimentare

- `tools/collect_env.sh [DEST]`: scrie versiunile uneltelor în `environment/<limbaj>.txt` (implicit `environment/`, în proiect).

## Documentație

`GENERATORS.md` descrie fiecare limbaj și fiecare metodă (familie de generator, perioadă, cum se obține cifra) și include codul sursă. Se regenerează cu `python3 tools/make_generators_doc.py`.

## Reproductibilitate

Seed-urile sunt reproductibile doar pe aceeași platformă și versiune de bibliotecă: `rand()` (macOS vs glibc) și `std::uniform_int_distribution` (libc++ vs libstdc++) dau cifre diferite pentru același seed. Datele publicate sunt generate pe macOS (Apple clang). Verificare: `OUT=/tmp/chk REPS=3 ./run_all.sh` apoi `python3 tools/check_reproducible.py /tmp/chk ../rng-benchmark-data --reps 3`. Rezultat pe Mac: 85 de metode cu seed identice; cele 33 fără seed nu se compară.

## Perioada generatoarelor

Fiecare metodă consumă 200 de milioane de cifre (50 × 4.000.000), deci perioada generatorului trebuie să fie clar peste această valoare, iar repetările să nu se suprapună.
Pe cele 128 de metode cu generator:

- **Sub 200M:** doar `excel/vba_rnd_int` (VBA `Rnd`, 2^24 ≈ 1,7·10^7; cele 50 de repetări parcurg ≈ 12 cicluri). E păstrat ca defect documentat.
- **Perioadă 10^9–10^10 (`minstd`, `libc rand()`/`random()` pe macOS, `knuth_b`, `mulberry32`):** am căutat suprapuneri pe date (ferestre de 18 cifre între toate cele 50 de repetări). Doar `cpp/minstd_rand_uid` cu seed 1..50 se suprapunea (6 perechi, 0,4–3,2M cifre comune); celelalte nu.
  `minstd_rand_uid` a fost regenerat cu seed-uri distanțate egal în ciclu: `seed = 48271^(rep·⌊(m−1)/50⌋) mod m`, `m = 2^31−1` (0 suprapuneri după regenerare). Coloana `seed` din `timings` rămâne numărul repetării.
- **Perioadă nedocumentată:** 7 metode Mathematica (ExtendedCA, Rule30CA, congruential).
- **Fără perioadă:** 24 de metode CSPRNG / entropie OS.
- Restul: perioade de la 6,9·10^12 în sus.

Tabelul complet (perioadă, status, suprapuneri) e în `_quality_later/perioade.csv`, generat de `perioade.py`; verificarea pe date: `_quality_later/overlap_check.py`.
