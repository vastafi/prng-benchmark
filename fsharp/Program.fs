// dotnet run -c Release --project fsharp     Env: N, REPS, OUT (../out)
open System
open System.IO
open System.Diagnostics
open System.Globalization
open System.Security.Cryptography

let envOr (k: string) (d: string) =
    match Environment.GetEnvironmentVariable k with
    | null | "" -> d
    | v -> v

let N = int (envOr "N" "4000000")
let REPS = int (envOr "REPS" "50")
let dir = Path.Combine(envOr "OUT" "../out", "fsharp")
Directory.CreateDirectory dir |> ignore

let methods : (string * bool * (int -> byte[])) list =
    [ "random_next_array_init", true,
        (fun seed ->
            let r = Random(seed)
            Array.init N (fun _ -> byte (r.Next(0, 10))))
      "random_next_seq", true,
        (fun seed ->
            let r = Random(seed)
            Seq.init N (fun _ -> byte (r.Next 10)) |> Seq.toArray)
      "random_shared_next", false,
        (fun _ -> Array.init N (fun _ -> byte (Random.Shared.Next 10)))
      "rng_getint32", false,
        (fun _ -> Array.init N (fun _ -> byte (RandomNumberGenerator.GetInt32(0, 10)))) ]

[<EntryPoint>]
let main _ =
    use tf = new StreamWriter(Path.Combine(dir, "timings.csv"))
    tf.WriteLine "lang,method,rep,seed,seconds"
    let line = Array.zeroCreate<byte> N
    for (name, seeded, fn) in methods do
        Directory.CreateDirectory(Path.Combine(dir, name)) |> ignore
        for rep in 1 .. REPS do
            let sw = Stopwatch.StartNew()
            let x = fn rep
            sw.Stop()
            for i in 0 .. N - 1 do line.[i] <- x.[i] + byte '0'
            File.WriteAllBytes(Path.Combine(dir, name, sprintf "rep_%02d.txt" rep), line)
            let seed = if seeded then string rep else "NA"
            tf.WriteLine(String.Format(CultureInfo.InvariantCulture, "fsharp,{0},{1},{2},{3:F6}", name, rep, seed, sw.Elapsed.TotalSeconds))
        printfn "[fsharp] %s ok" name
    0
