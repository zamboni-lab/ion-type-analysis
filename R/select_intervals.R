#' Select greedy earliest-ending non-overlapping RT intervals
#'
#' Expects `df` sorted in ascending order of `rt_max` and iteratively retains
#' each interval whose `rt_min` is at or after the previous kept `rt_max`.
#'
#' @param df Data frame sorted by `rt_max` with columns `rt_min` and `rt_max`
#'
#' @return A list of single-row data frames forming a greedy non-overlapping set
#' @export
select_intervals <- function(df) {
  n <- nrow(df)
  if (is.null(n) || n <= 1L) {
    # Note: the legacy `purrr:::accumulate(...)[[nrow(df)]]` index returned the
    # state prior to evaluating row `nrow(df)` (an empty list for `nrow(df) == 1`).
    # Keep identical non-empty behavior while avoiding the empty-df crash (`1:0`).
    return(list())
  }

  last_rt_max <- -Inf
  selected_intervals <- list()
  for (i in seq_len(n - 1L)) {
    if (df$rt_min[i] >= last_rt_max) {
      selected_intervals[[length(selected_intervals) + 1L]] <- df[i, ]
      last_rt_max <- df$rt_max[i]
    }
  }
  selected_intervals
}
