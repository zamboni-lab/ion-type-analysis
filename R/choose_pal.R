#' Choose color palette for ion-type subclasses
#'
#' @param subclasses Integer number of classes in 1..20
#'
#' @return Character vector of hex colors of length `subclasses`
#' @export
choose_pal <- function(subclasses) {
  if (!is.numeric(subclasses) || length(subclasses) != 1L || is.na(subclasses)) {
    stop("`subclasses` must be a single non-missing integer.")
  }
  n <- as.integer(subclasses)
  if (n < 1L || n > 20L) {
    stop("`subclasses` must be between 1 and 20, got ", subclasses)
  }

  if (n <= 8L) {
    color <- khroma::color("batlow")
    return(color(n))
  }

  tableau20 <- c(
    "#4E79A7",
    "#A0CBE8",
    "#F28E2B",
    "#FFBE7D",
    "#59A14F",
    "#8CD17D",
    "#B6992D",
    "#F1CE63",
    "#499894",
    "#86BCB6",
    "#E15759",
    "#FF9D9A",
    "#79706E",
    "#BAB0AC",
    "#D37295",
    "#FABFD2",
    "#B07AA1",
    "#D4A6C8",
    "#9D7660",
    "#D7B5A6"
  )
  tableau20[seq_len(n)]
}
