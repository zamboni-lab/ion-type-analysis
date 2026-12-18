#' Import dirs
#'
#' @param dirs List or character vector of directories containing feature tables
#' @param fun Reader function taking `(file = ..., columns = ...)`
#' @param columns Character vector of columns to keep
#'
#' @return A tidytable combining all files with normalized proportion columns
#' @export
import_dirs <- function(dirs, fun, columns) {
  files <- purrr::map(paste(unlist(dirs)), .f = list.files, full.names = TRUE) |>
    unlist(use.names = FALSE)
  purrr::map(files, \(x) fun(file = x, columns = columns)) |>
    tidytable::bind_rows() |>
    tidytable::mutate(
      ms1_common_percent = ifelse(ms1 > 0, fragments / ms1, NA_real_),
      ms2_common_percent = ifelse(ms2 > 0, fragments / ms2, NA_real_),
      fragmented_percent = ifelse(ms1 > 0, fragmented / ms1, NA_real_)
    )
}
