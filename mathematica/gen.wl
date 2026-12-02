(* Rulare: wolframscript -file mathematica/gen.wl
   Sau în notebook/Wolfram Engine: Get["mathematica/gen.wl"]
   Env: N (4000000), REPS (50), OUT (../out). Același format ca celelalte limbaje:
   out/mathematica/<metoda>/rep_01.txt ... rep_50.txt  (N cifre 0-9, fără newline) + timings.csv *)

envInt[name_, default_] := Module[{v = Environment[name]},
  If[StringQ[v] && v =!= "" && StringMatchQ[v, DigitCharacter ..], ToExpression[v], default]];

nn = envInt["N", 4000000];
reps = envInt["REPS", 50];
here = If[StringQ[$InputFileName] && $InputFileName =!= "", DirectoryName[AbsoluteFileName[$InputFileName]], Directory[]];
root = With[{o = Environment["OUT"]}, If[StringQ[o] && o =!= "", o, FileNameJoin[{here, "..", "out"}]]];
out = FileNameJoin[{root, "mathematica"}];
CreateDirectory[out, CreateIntermediateDirectories -> True];

(* Metoda: {nume, seeded?, f[seed] -> listă de nn întregi 0..9}.
   BlockRandom izolează starea generatorului; SeedRandom[seed, Method -> m] fixează seed-ul și generatorul. *)
seeded[m_] := Function[seed, BlockRandom[SeedRandom[seed, Method -> m]; RandomInteger[{0, 9}, nn]]];

methods = {
  {"randominteger_extendedca",     True,  seeded["ExtendedCA"]},        (* generatorul implicit *)
  {"randominteger_mersennetwister", True, seeded["MersenneTwister"]},
  {"randominteger_legacy",         True,  seeded["Legacy"]},
  {"randominteger_congruential",   True,  seeded["Congruential"]},
  {"randominteger_rule30ca",       True,  seeded["Rule30CA"]},
  {"randominteger_mkl_ars5",       True,  seeded[{"MKL", "ARS5"}]},
  {"randominteger_mkl_mt19937",    True,  seeded[{"MKL", "MT19937"}]},
  {"randominteger_mkl_mrg32k3a",   True,  seeded[{"MKL", "MRG32K3A"}]},
  {"randominteger_mkl_mcg59",      True,  seeded[{"MKL", "MCG59"}]},
  {"floor_randomreal",             True,  Function[seed, BlockRandom[SeedRandom[seed]; Floor[10 RandomReal[1, nn]]]]},
  {"randomchoice_range",           True,  Function[seed, BlockRandom[SeedRandom[seed]; RandomChoice[Range[0, 9], nn]]]},
  {"randominteger_unseeded",       False, Function[seed, RandomInteger[{0, 9}, nn]]}
};

tf = OpenWrite[FileNameJoin[{out, "timings.csv"}]];
WriteString[tf, "lang,method,rep,seed,seconds\n"];

Do[
  {name, isSeeded, f} = m;
  (* metoda indisponibilă pe această versiune/platformă (ex. MKL) => se omite cu un avertisment *)
  test = Quiet[Check[f[1], $Failed]];
  If[! ListQ[test] || Length[test] != nn,
    Print["[mathematica] ", name, " SKIP (indisponibila)"]; Continue[]];
  dir = FileNameJoin[{out, name}];
  CreateDirectory[dir, CreateIntermediateDirectories -> True];
  Do[
    {dt, x} = AbsoluteTiming[f[rep]];
    If[Length[x] != nn || Min[x] < 0 || Max[x] > 9, Print["EROARE ", name, " rep ", rep]; Abort[]];
    file = OpenWrite[FileNameJoin[{dir, "rep_" <> StringPadLeft[ToString[rep], 2, "0"] <> ".txt"}], BinaryFormat -> True];
    BinaryWrite[file, x + 48];            (* cifra d -> codul ASCII 48 + d *)
    Close[file];
    WriteString[tf, StringRiffle[{"mathematica", name, ToString[rep], If[isSeeded, ToString[rep], "NA"],
      ToString[NumberForm[dt, {10, 6}]]}, ","], "\n"],
    {rep, 1, reps}];
  Print["[mathematica] ", name, " ok"],
  {m, methods}];

Close[tf];
