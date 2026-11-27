# Rscript r/gen.R    Env: N (4000000), REPS (50), OUT (../out)
N    <- as.integer(Sys.getenv("N", "4000000"))
REPS <- as.integer(Sys.getenv("REPS", "50"))
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("--file=", "", args[grep("--file=", args)])))
root <- Sys.getenv("OUT", file.path(dirname(here), "out"))
OUT  <- file.path(root, "r")
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)

kinds <- c("Mersenne-Twister", "Wichmann-Hill", "Marsaglia-Multicarry",
           "Super-Duper", "Knuth-TAOCP", "Knuth-TAOCP-2002", "L'Ecuyer-CMRG")

methods <- list()
for (k in kinds) {
  local({
    kk <- k
    nm <- paste0("sample_int_", gsub("[^A-Za-z0-9]+", "_", kk))
    methods[[nm]] <<- list(TRUE, function(s) {
      RNGkind(kk, "Inversion", "Rejection"); set.seed(s)
      sample.int(10L, N, replace = TRUE) - 1L })
  })
}
RNGdef <- function(s) { RNGkind("Mersenne-Twister", "Inversion", "Rejection"); set.seed(s) }
methods$sample_vec        <- list(TRUE, function(s) { RNGdef(s); sample(0:9, N, replace = TRUE) })
methods$sample_rounding   <- list(TRUE, function(s) { suppressWarnings(RNGkind("Mersenne-Twister", "Inversion", "Rounding")); set.seed(s); sample.int(10L, N, replace = TRUE) - 1L })
methods$runif_floor       <- list(TRUE, function(s) { RNGdef(s); floor(runif(N) * 10) })
methods$runif_min_max     <- list(TRUE, function(s) { RNGdef(s); floor(runif(N, 0, 10)) })

write_rep <- function(path, x) { con <- file(path, "wb"); writeBin(as.raw(as.integer(x) + 48L), con); close(con) }

tf <- file(file.path(OUT, "timings.csv"), "w")
writeLines("lang,method,rep,seed,seconds", tf)
for (nm in names(methods)) {
  fn <- methods[[nm]][[2]]; seeded <- methods[[nm]][[1]]
  dir.create(file.path(OUT, nm), showWarnings = FALSE)
  for (rep in 1:REPS) {
    t0 <- proc.time()[["elapsed"]]
    x <- fn(rep)
    dt <- proc.time()[["elapsed"]] - t0
    stopifnot(length(x) == N)
    write_rep(file.path(OUT, nm, sprintf("rep_%02d.txt", rep)), x)
    writeLines(sprintf("r,%s,%d,%s,%.6f", nm, rep, if (seeded) rep else "NA", dt), tf)
  }
  cat("[r]", nm, "ok\n")
}
close(tf)
