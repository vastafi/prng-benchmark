// Excel > Data > Get Data > From Other Sources > Blank Query > Advanced Editor. Lipește O SINGURĂ varianta.
// 4.000.000 valori > 1.048.576 rânduri, deci rezultatul e o matrice 2000 x 2000 (2000 coloane), nu o coloană.
// Încarcă în foaie ("Close & Load"), apoi exportă cu macro-ul ExportSheets sau cu Save As CSV.

// --- Varianta 1: List.Random cu SEED (reproductibilă) ---
let
    Side = 2000,
    Seed = 1,                                   // schimbă 1..50 pentru fiecare repetare
    Digits = List.Transform(List.Random(Side * Side, Seed), each Number.RoundDown(_ * 10)),
    Rows = List.Split(Digits, Side)
in
    Table.FromRows(Rows)

// --- Varianta 2: Number.RandomBetween (fără seed) ---
// let
//     Side = 2000,
//     Digits = List.Buffer(List.Transform(List.Numbers(1, Side * Side), each Number.RoundDown(Number.RandomBetween(0, 10)))),
//     Rows = List.Split(Digits, Side)
// in
//     Table.FromRows(Rows)
