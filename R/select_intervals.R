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
  last_rt_max <- -Inf

  purrr:::accumulate(1:nrow(df), function(acc, i) {
    # If the current row doesn't overlap, add it to the result
    if (df$rt_min[i] >= acc$last_rt_max) {
      acc$selected_intervals[[length(acc$selected_intervals) + 1]] <- df[i, ]
      acc$last_rt_max <- df$rt_max[i]
    }
    return(acc)
  }, .init = list(selected_intervals = list(), last_rt_max = last_rt_max))[[nrow(df)]]$selected_intervals
}
