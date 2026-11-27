// dotnet run -c Release --project csharp     Env: N, REPS, OUT (../out)
using System.Diagnostics;
using System.Globalization;
using System.Security.Cryptography;

int N = int.Parse(Environment.GetEnvironmentVariable("N") ?? "4000000");
int REPS = int.Parse(Environment.GetEnvironmentVariable("REPS") ?? "50");
string dir = Path.Combine(Environment.GetEnvironmentVariable("OUT") ?? "../out", "csharp");
Directory.CreateDirectory(dir);

static void RejectFill(byte[] b, Action<byte[]> fill)
{
    var chunk = new byte[65536]; int i = 0;
    while (i < b.Length) { fill(chunk); foreach (var v in chunk) { if (v < 250 && i < b.Length) b[i++] = (byte)(v % 10); } }
}

var methods = new List<(string name, bool seeded, Action<int, byte[]> fn)>
{
    ("random_next", true, (s, b) => { var r = new Random(s); for (int i = 0; i < b.Length; i++) b[i] = (byte)r.Next(0, 10); }),
    ("random_nextdouble_floor", true, (s, b) => { var r = new Random(s); for (int i = 0; i < b.Length; i++) b[i] = (byte)(int)(r.NextDouble() * 10); }),
    ("random_nextbytes_reject", true, (s, b) => { var r = new Random(s); RejectFill(b, c => r.NextBytes(c)); }),
    ("linq_random_next", true, (s, b) => { var r = new Random(s); var a = Enumerable.Range(0, b.Length).Select(_ => (byte)r.Next(10)).ToArray(); Array.Copy(a, b, b.Length); }),
    ("random_shared_next", false, (s, b) => { for (int i = 0; i < b.Length; i++) b[i] = (byte)Random.Shared.Next(10); }),
    ("rng_getint32", false, (s, b) => { for (int i = 0; i < b.Length; i++) b[i] = (byte)RandomNumberGenerator.GetInt32(0, 10); }),
    ("rng_getbytes_reject", false, (s, b) => RejectFill(b, c => RandomNumberGenerator.Fill(c))),
};

using var tf = new StreamWriter(Path.Combine(dir, "timings.csv"));
tf.WriteLine("lang,method,rep,seed,seconds");
var buf = new byte[N]; var line = new byte[N];
foreach (var (name, seeded, fn) in methods)
{
    Directory.CreateDirectory(Path.Combine(dir, name));
    for (int rep = 1; rep <= REPS; rep++)
    {
        var sw = Stopwatch.StartNew(); fn(rep, buf); sw.Stop();
        for (int i = 0; i < N; i++) line[i] = (byte)(buf[i] + '0');
        File.WriteAllBytes(Path.Combine(dir, name, $"rep_{rep:D2}.txt"), line);
        tf.WriteLine(string.Create(CultureInfo.InvariantCulture, $"csharp,{name},{rep},{(seeded ? rep.ToString() : "NA")},{sw.Elapsed.TotalSeconds:F6}"));
    }
    Console.WriteLine($"[csharp] {name} ok");
}
