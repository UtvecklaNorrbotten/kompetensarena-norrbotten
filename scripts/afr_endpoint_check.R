source("R/etl/etl_api.R")
source("R/etl/afr_client.R")
source("R/etl/afr_normalize.R")

check <- function(ok, message) {
  if (!isTRUE(ok)) stop(message, call. = FALSE)
}

# The shared client can include the request path in diagnostics. A company
# lookup must never expose an identifier in the Actions log.
scb_get <- function(path, query = list(), label) {
  tryCatch(
    suppressMessages(afr_get(path, query, max_tries = 4L)),
    error = function(e) {
      status <- regmatches(conditionMessage(e), regexpr("HTTP [0-9]{3}", conditionMessage(e)))
      stop(paste(c(label, "SCB-anropet misslyckades", status), collapse = " · "), call. = FALSE)
    }
  )
}

read_workplaces <- function(path, label, expected = NULL, get = scb_get) {
  pages <- list()
  cursors <- character()
  query <- list(limit = AFR_PAGE_LIMIT)
  repeat {
    body <- get(paste0(path, "/full"), query, label)
    items <- body$arbetsstallen
    pagination <- body$pagination
    check(is.list(items) && length(items) > 0L && length(items) <= AFR_PAGE_LIMIT &&
            is.logical(pagination$hasMore) && length(pagination$hasMore) == 1L &&
            !is.na(pagination$hasMore), paste(label, "ogiltigt svarsformat eller tom sida"))
    pages[[length(pages) + 1L]] <- afr_normalize_ae_page(items)
    if (!pagination$hasMore) break
    next_cursor <- pagination$nextCursorId
    cursor <- if (is.numeric(next_cursor)) format(next_cursor, scientific = FALSE, trim = TRUE) else as.character(next_cursor)
    check(length(cursor) == 1L && grepl("^[0-9]+$", cursor) && !cursor %in% cursors,
          paste(label, "saknad eller upprepad pagineringsmarkör"))
    check(length(pages) < 100L, paste(label, "sidgränsen nåddes"))
    cursors <- c(cursors, cursor)
    query$cursorId <- cursor
  }
  rows <- afr_combine_pages(pages)
  check(!anyNA(rows$key) && !anyDuplicated(rows$key), paste(label, "saknar unika CFAR-nummer"))
  if (!is.null(expected)) check(nrow(rows) == expected, paste(label, "avviker från SCB:s count"))
  message(sprintf("%s: %d arbetsställen över %d sidor", label, nrow(rows), length(pages)))
  rows
}

check_subset <- function(rows, parent, label) {
  ix <- match(rows$key, parent$key)
  check(!anyNA(ix), paste(label, "CFAR-urval avviker"))
  check(identical(afr_canonical_sni(rows$sni), afr_canonical_sni(parent$sni[ix])),
        paste(label, "SNI avviker"))
}

find_company <- function(county) {
  active <- county$ae_stat %in% 1L
  corporate <- grepl("^16[0-9]{10}$", county$pe_org_nr)
  counts <- sort(table(county$pe_org_nr[active & corporate]), decreasing = TRUE)
  for (id in head(names(counts), 10L)) {
    company <- scb_get(paste0("/juridiskaenheter/", id, "/full"), label = "Juridisk enhet")
    total <- suppressWarnings(as.integer(company$aeAnt))
    seat <- as.character(company$lanSate)
    if (length(total) == 1L && !is.na(total) && total > counts[[id]] &&
        length(seat) == 1L && grepl("^[0-9]{2}$", seat) && seat != "25") {
      return(list(id = id, active_count = total))
    }
  }
  stop("Hittade inget bolag med säte utanför Norrbotten och tillräckligt många arbetsställen i stickprovet",
       call. = FALSE)
}

check_saved_hashes <- function(rows) {
  wanted <- rows$key
  actual <- rep(NA_character_, length(wanted))
  after <- sprintf("%.0f", min(as.numeric(wanted)) - 1)
  repeat {
    page <- etl_request("/api/public/jobs/afr/hashes") |>
      req_url_query(entity = "ae", limit = 50000L, after = after) |>
      etl_perform_json(retry_safe = TRUE)
    items <- page$items
    if (length(items)) {
      ix <- match(wanted, as.character(items[, 1]))
      found <- !is.na(ix)
      actual[found] <- as.character(items[ix[found], 2])
    }
    if (all(!is.na(actual)) || !isTRUE(page$has_more)) break
    next_after <- as.character(page$next_after)
    check(length(next_after) == 1L && grepl("^[0-9]+$", next_after) &&
            as.numeric(next_after) > as.numeric(after), "AFR-lagrets paginering stannade")
    if (as.numeric(next_after) > max(as.numeric(wanted))) break
    after <- next_after
  }
  changed <- sum(!is.na(actual) & actual != afr_hash_ae(rows))
  message(sprintf("AFR-lagret: %d jämförda CFAR, %d saknas, %d har avvikande kärnuppgifter",
                  length(wanted), sum(is.na(actual)), changed))
  check(!anyNA(actual) && changed == 0L, "SCB:s uttag avviker från publicerade AFR-uppgifter")
}

source_date <- function() {
  date <- as.character(scb_get("/api-info", label = "SCB:s källdatum")$senasteUppdateringsDatum)
  check(length(date) == 1L && grepl("^[0-9]{4}-[0-9]{2}-[0-9]{2}([T ].*)?$", date),
        "SCB:s källdatum saknas eller har oväntat format")
  date
}

published_date <- function() {
  as.character(etl_get_source_state("scb-afr")$state$latest_successful_period)
}

read_area <- function(filter, label) {
  path <- paste0("/arbetsstallen/", filter)
  count <- suppressWarnings(as.integer(scb_get(paste0(path, "/count"), label = label)$count))
  check(length(count) == 1L && !is.na(count) && count > 0L, paste(label, "saknar giltigt count"))
  read_workplaces(path, label, expected = count)
}

run_check <- function() {
  date <- source_date()
  county <- read_area("lan/25", "Norrbottens län")
  municipality <- read_area("kommun/2580", "Luleå kommun")
  check(all(county$lan %in% "25") && all(municipality$kommun %in% "2580"),
        "SCB:s geografi avviker från begärt urval")
  county_municipality <- county[county$kommun %in% "2580", , drop = FALSE]
  check(setequal(municipality$key, county_municipality$key),
        "Luleås CFAR-urval skiljer sig mellan läns- och kommunuttaget")
  check_subset(municipality, county_municipality, "Luleå kommun")

  company <- find_company(county)
  workplaces <- read_workplaces(paste0("/arbetsstallen/peorgnr/", company$id), "Företagets arbetsställen")
  active <- workplaces$ae_stat %in% 1L
  check(all(workplaces$pe_org_nr %in% company$id) && sum(active) == company$active_count &&
          any(active & !is.na(workplaces$lan) & workplaces$lan != "25"),
        "Företagsuttaget avviker i koppling, antal verksamma arbetsställen eller geografisk täckning")
  county_company <- county[county$pe_org_nr %in% company$id, , drop = FALSE]
  local <- workplaces[workplaces$lan %in% "25", , drop = FALSE]
  check(setequal(local$key, county_company$key), "Företagets CFAR-urval i Norrbotten skiljer sig")
  check_subset(local, county_company, "Företagets arbetsställen i Norrbotten")
  message(sprintf("Företagets verksamma arbetsställen: %d i Norrbotten, %d i övriga kända län",
                  sum(active & workplaces$lan %in% "25"),
                  sum(active & !is.na(workplaces$lan) & workplaces$lan != "25")))

  check(identical(date, source_date()), "SCB:s källdatum ändrades under kontrollen")
  message("SCB:s filter, paginering och företagskoppling passerade för källdatum ", date)
  check(identical(date, published_date()),
        "SCB och AFR-lagret har olika källdatum. Källkontrollen passerade men lagerjämförelsen väntar.")
  outside <- workplaces[!workplaces$key %in% county$key, , drop = FALSE]
  check_saved_hashes(rbind(county, outside))
  check(identical(date, published_date()) && identical(date, source_date()),
        "Källdatum ändrades under jämförelsen med AFR-lagret")
}

if (sys.nframe() == 0L) run_check()
