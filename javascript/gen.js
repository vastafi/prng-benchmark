// node javascript/gen.js     Env: N (4000000), REPS (50), OUT (../out)
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const N = parseInt(process.env.N || "4000000");
const REPS = parseInt(process.env.REPS || "50");
const OUT = path.join(process.env.OUT || path.join(__dirname, "..", "out"), "javascript");
fs.mkdirSync(OUT, { recursive: true });

// PRNG-uri cu seed (JS nu are unul standard)
function mulberry32(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function sfc32(a, b, c, d) { return () => { a >>>= 0; b >>>= 0; c >>>= 0; d >>>= 0; let t = (a + b) | 0; a = b ^ (b >>> 9); b = (c + (c << 3)) | 0; c = (c << 21) | (c >>> 11); d = (d + 1) | 0; t = (t + d) | 0; c = (c + t) | 0; return (t >>> 0) / 4294967296; }; }
function xoshiro128ss(a, b, c, d) { return () => { const r = Math.imul(((Math.imul(b, 5) << 7) | (Math.imul(b, 5) >>> 25)), 9) >>> 0; const t = b << 9; c ^= a; d ^= b; b ^= c; a ^= d; c ^= t; d = (d << 11) | (d >>> 21); return r / 4294967296; }; }

function rejectFill(out, fill) {
  const chunk = new Uint8Array(65536); let i = 0;
  while (i < out.length) { fill(chunk); for (let j = 0; j < chunk.length && i < out.length; j++) { const v = chunk[j]; if (v < 250) out[i++] = v % 10; } }
}
function floorGen(next) { return (seed, b) => { const r = next(seed); for (let i = 0; i < b.length; i++) b[i] = Math.floor(r() * 10); }; }

const methods = [
  ["math_random_floor", false, (s, b) => { for (let i = 0; i < b.length; i++) b[i] = Math.floor(Math.random() * 10); }],
  ["mulberry32_floor", true, floorGen((s) => mulberry32(s))],
  ["sfc32_floor", true, floorGen((s) => { const m = mulberry32(s); const w = () => (m() * 4294967296) >>> 0; return sfc32(w(), w(), w(), w()); })],
  ["xoshiro128ss_floor", true, floorGen((s) => { const m = mulberry32(s); const w = () => (m() * 4294967296) >>> 0; return xoshiro128ss(w(), w(), w(), w() | 1); })],
  ["crypto_getRandomValues_reject", false, (s, b) => rejectFill(b, (c) => crypto.webcrypto.getRandomValues(c))],
  ["crypto_randomFillSync_reject", false, (s, b) => rejectFill(b, (c) => crypto.randomFillSync(c))],
  ["crypto_randomBytes_reject", false, (s, b) => rejectFill(b, (c) => c.set(crypto.randomBytes(c.length)))],
  ["crypto_randomInt", false, (s, b) => { for (let i = 0; i < b.length; i++) b[i] = crypto.randomInt(10); }],
];

const tf = fs.openSync(path.join(OUT, "timings.csv"), "w");
fs.writeSync(tf, "lang,method,rep,seed,seconds\n");
const b = new Uint8Array(N), line = Buffer.alloc(N);
for (const [name, seeded, fn] of methods) {
  fs.mkdirSync(path.join(OUT, name), { recursive: true });
  for (let rep = 1; rep <= REPS; rep++) {
    const t0 = process.hrtime.bigint();
    fn(rep, b);
    const dt = Number(process.hrtime.bigint() - t0) / 1e9;
    for (let i = 0; i < N; i++) line[i] = b[i] + 48;
    fs.writeFileSync(path.join(OUT, name, `rep_${String(rep).padStart(2, "0")}.txt`), line);
    fs.writeSync(tf, `javascript,${name},${rep},${seeded ? rep : "NA"},${dt.toFixed(6)}\n`);
  }
  console.log(`[javascript] ${name} ok`);
}
fs.closeSync(tf);
