source("scripts/afr_endpoint_check.R")

workplace <- function(cfar, sni = "12345") {
  list(cfarNr = cfar, naringsgrenar = list(list(rangordning = 1L, naringsgren = sni)))
}

scb_page <- function(rows, more, cursor = NULL) {
  list(arbetsstallen = rows, pagination = list(hasMore = more, nextCursorId = cursor))
}

mock_pages <- function(second_page) {
  function(path, query, label) {
    if (is.null(query$cursorId)) return(scb_page(list(workplace(10000000L)), TRUE, 10000000L))
    stopifnot(identical(query$cursorId, "10000000"))
    second_page
  }
}

expect_error <- function(expr, expected) {
  error <- tryCatch({ force(expr); NULL }, error = identity)
  stopifnot(inherits(error, "error"), grepl(expected, conditionMessage(error), fixed = TRUE))
}

second <- scb_page(list(workplace(10000001L)), FALSE)
rows <- read_workplaces("/test", "Exempel", 2L, get = mock_pages(second))
stopifnot(identical(rows$key, c("10000000", "10000001")))
check_subset(rows[2, , drop = FALSE], rows, "Exempel")

expect_error(read_workplaces("/test", "Exempel", 3L, get = mock_pages(second)), "avviker från SCB:s count")
expect_error(read_workplaces("/test", "Exempel", get = mock_pages(scb_page(
  list(workplace(10000000L)), FALSE))), "saknar unika CFAR-nummer")
expect_error(read_workplaces("/test", "Exempel", get = mock_pages(scb_page(
  list(workplace(10000001L)), TRUE, 10000000L))), "upprepad pagineringsmarkör")
changed <- afr_combine_pages(list(afr_normalize_ae_page(list(workplace(10000001L, "54321")))))
expect_error(check_subset(changed, rows, "Exempel"), "SNI avviker")
