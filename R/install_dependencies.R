.prepare_cran_packages <- function(dependencies) {
  cran <- dependencies$cran
  if (!is.null(dependencies$bioconductor)) {
    cran <- append(cran, "BiocManager")
  }
  if (!is.null(dependencies$github)) {
    cran <- append(cran, "remotes")
  }
  unique(cran)
}

#' Install dependencies 1
#'
#' Installs missing CRAN prerequisites (plus BiocManager / remotes when needed).
#'
#' @param dependencies Named list with optional `cran`, `bioconductor`, `github` entries
#'
#' @return Invisibly returns list of `install.packages` results
#' @export
install_dependencies_1 <- function(dependencies) {
  installed_packages <- rownames(installed.packages())
  cran_pkgs <- .prepare_cran_packages(dependencies)
  missing_cran <- cran_pkgs[!(cran_pkgs %in% installed_packages)]
  invisible(lapply(X = missing_cran, FUN = install.packages))
}

#' Install dependencies 2
#'
#' Installs missing CRAN, Bioconductor, and GitHub prerequisites.
#'
#' @param dependencies Named list with optional `cran`, `bioconductor`, `github` entries
#'
#' @return Invisibly returns NULL
#' @export
install_dependencies_2 <- function(dependencies) {
  installed_packages <- rownames(installed.packages())
  cran_pkgs <- .prepare_cran_packages(dependencies)
  missing_cran <- cran_pkgs[!(cran_pkgs %in% installed_packages)]
  if (length(missing_cran) > 0L) {
    install.packages(missing_cran)
  }

  bioc_pkgs <- dependencies$bioconductor
  missing_bioc <- bioc_pkgs[!(bioc_pkgs %in% installed_packages)]
  if (length(missing_bioc) > 0L) {
    BiocManager::install(missing_bioc)
  }

  gh_pkgs <- dependencies$github
  missing_gh <- gh_pkgs[!(gh_pkgs %in% installed_packages)]
  if (length(missing_gh) > 0L) {
    lapply(X = missing_gh, FUN = remotes::install_github)
  }
  invisible(NULL)
}
