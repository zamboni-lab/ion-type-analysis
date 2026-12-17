#' Import unknowns table
#'
#' Reads one file and selects a maximal-count greedy set of non-overlapping
#' retention-time intervals ordered by earliest `rt_max`.
#'
#' @param file Path to input CSV/TSV file
#' @param columns Character vector of columns to keep
#'
#' @return A tidytable of non-overlapping rows
#' @export
import_unknowns <- function(file, columns) {
  tidytable::fread(file) |>
    tidytable::select(tidytable::any_of(columns)) |>
    tidytable::filter(!is.na(rt_max)) |>
    tidytable::arrange(rt_max) |>
    select_intervals() |>
    tidytable::bind_rows() |>
    tidytable::mutate(filename = file, cutoff = basename(dirname(file)))
}
