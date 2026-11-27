// cd go && go run .     Env: N (4000000), REPS (50), OUT (../out)
package main

import (
	crand "crypto/rand"
	"fmt"
	"math/big"
	"math/rand"
	randv2 "math/rand/v2"
	"os"
	"path/filepath"
	"strconv"
	"time"
)

type method struct {
	name   string
	seeded bool
	fn     func(seed int64, b []byte)
}

func envInt(k string, d int) int {
	if v := os.Getenv(k); v != "" {
		n, _ := strconv.Atoi(v)
		return n
	}
	return d
}

func main() {
	N, REPS := envInt("N", 4000000), envInt("REPS", 50)
	root := os.Getenv("OUT")
	if root == "" {
		root = "../out"
	}
	dir := filepath.Join(root, "go")
	os.MkdirAll(dir, 0o755)

	ms := []method{
		{"mathrand_intn", true, func(s int64, b []byte) { r := rand.New(rand.NewSource(s)); for i := range b { b[i] = byte(r.Intn(10)) } }},
		{"mathrand_float64_floor", true, func(s int64, b []byte) { r := rand.New(rand.NewSource(s)); for i := range b { b[i] = byte(r.Float64() * 10) } }},
		{"mathrandv2_pcg_intn", true, func(s int64, b []byte) { r := randv2.New(randv2.NewPCG(uint64(s), 0)); for i := range b { b[i] = byte(r.IntN(10)) } }},
		{"mathrandv2_chacha8_intn", true, func(s int64, b []byte) {
			var seed [32]byte
			copy(seed[:], fmt.Sprintf("%032d", s))
			r := randv2.New(randv2.NewChaCha8(seed))
			for i := range b { b[i] = byte(r.IntN(10)) }
		}},
		{"mathrandv2_global_intn", false, func(s int64, b []byte) { for i := range b { b[i] = byte(randv2.IntN(10)) } }},
		{"cryptorand_int", false, func(s int64, b []byte) {
			ten := big.NewInt(10)
			for i := range b {
				v, _ := crand.Int(crand.Reader, ten)
				b[i] = byte(v.Int64())
			}
		}},
		{"cryptorand_read_reject", false, func(s int64, b []byte) {
			buf := make([]byte, 65536)
			i := 0
			for i < len(b) {
				crand.Read(buf)
				for _, v := range buf {
					if v < 250 && i < len(b) {
						b[i] = v % 10
						i++
					}
				}
			}
		}},
	}

	tf, _ := os.Create(filepath.Join(dir, "timings.csv"))
	defer tf.Close()
	fmt.Fprintln(tf, "lang,method,rep,seed,seconds")
	b := make([]byte, N)
	line := make([]byte, N)
	for _, m := range ms {
		os.MkdirAll(filepath.Join(dir, m.name), 0o755)
		for rep := 1; rep <= REPS; rep++ {
			t0 := time.Now()
			m.fn(int64(rep), b)
			dt := time.Since(t0).Seconds()
			for i := range b {
				line[i] = b[i] + '0'
			}
			os.WriteFile(filepath.Join(dir, m.name, fmt.Sprintf("rep_%02d.txt", rep)), line, 0o644)
			seed := "NA"
			if m.seeded {
				seed = strconv.Itoa(rep)
			}
			fmt.Fprintf(tf, "go,%s,%d,%s,%.6f\n", m.name, rep, seed, dt)
		}
		fmt.Printf("[go] %s ok\n", m.name)
	}
}
