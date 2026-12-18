#' Import standards table
#'
#' Reads one file and retains the most intense annotated standard row.
#' By default (`per_compound = FALSE`), keeps the single most intense annotated
#' row per injection file (matching the published analysis where pooled
#' injections are represented by their most intense detected standard). Set
#' `per_compound = TRUE` to retain the most intense feature per unique `smiles`.
#'
#' @param file Path to input CSV/TSV file
#' @param columns Character vector of columns to keep
#' @param per_compound Logical; if TRUE group by `smiles` before taking max area
#'
#' @return A tidytable of filtered rows
#' @export
import_standards <- function(file, columns, per_compound = FALSE) {
  df <- tidytable::fread(file) |>
    tidytable::select(tidytable::any_of(columns))

  col_names <- names(columns)
  target_cols <- if (is.null(col_names)) {
    unname(columns)
  } else {
    ifelse(nzchar(col_names), col_names, unname(columns))
  }
  for (col in target_cols) {
    if (!col %in% names(df)) {
      df[[col]] <- NA
    }
  }

  df <- df |>
    tidytable::filter(!is.na(ms1), !is.na(smiles))

  if (nrow(df) == 0L) {
    return(
      df |>
        tidytable::mutate(filename = character(), cutoff = character())
    )
  }

  if (isTRUE(per_compound)) {
    df <- df |>
      tidytable::group_by(smiles)
  }

  df <- df |>
    tidytable::filter(area == max(area)) |>
    tidytable::filter(ms1 == max(ms1))

  if (isTRUE(per_compound)) {
    df <- df |>
      tidytable::ungroup()
  }

  df |>
    tidytable::mutate(filename = file, cutoff = basename(dirname(file)))
}
