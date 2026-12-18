# Pure base-R unit checks for core non-plotting utilities (no CRAN pkgs needed).
source("R/choose_pal.R")
source("R/select_intervals.R")
source("R/install_dependencies.R")

stopifnot(length(choose_pal(9L)) == 9L)
stopifnot(length(choose_pal(20L)) == 20L)
err_over <- tryCatch({ choose_pal(21L); FALSE }, error = function(e) TRUE)
stopifnot(err_over)
err_zero <- tryCatch({ choose_pal(0L); FALSE }, error = function(e) TRUE)
stopifnot(err_zero)

empty_df <- data.frame(rt_min = numeric(), rt_max = numeric())
stopifnot(length(select_intervals(empty_df)) == 0L)

one_df <- data.frame(rt_min = 1, rt_max = 2)
stopifnot(length(select_intervals(one_df)) == 0L)

df <- data.frame(rt_min = c(0, 1, 2, 5), rt_max = c(2, 3, 4, 6))
sel <- select_intervals(df)
stopifnot(length(sel) == 2L, sel[[1]]$rt_min == 0, sel[[2]]$rt_min == 2)

pkgs <- .prepare_cran_packages(list(cran = c("a"), bioconductor = c("b"), github = c("c")))
stopifnot(identical(pkgs, c("a", "BiocManager", "remotes")))

for (f in c(sort(list.files("R", pattern = "\\.R$", full.names = TRUE)), "inst/scripts/plot_figures.R")) {
  parse(file = f)
}
cat("ALL_BASE_R_CHECKS_PASSED\n")
