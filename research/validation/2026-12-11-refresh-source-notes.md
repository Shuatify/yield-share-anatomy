# December 11 refresh — source observations, not a released snapshot

- Target: 2026-12-11; original 2026-11-20 snapshot and ledger remain unchanged.
- Purpose official Download NAVs link: https://www.purposeinvest.com/api/nav?fundId=YTSL&seriesId=ETF (via https://www.purposeinvest.com/funds/tesla-yield-shares-purpose-etf/performance). Web retrieval on 2026-12-11 exposed a cached response through 2026-12-09. The excerpt in data/reference/ytsl_purpose_nav_excerpt_2026-12-09.csv contains 13 new rows and one overlap anchor (2026-11-20, NAV 14.68, price 14.78, volume 0), matching the frozen record. This is an excerpt, not a byte-for-byte raw download or a complete December 11 dataset.
- Issuer cash distribution: https://www.purposeinvest.com/thoughtful/purpose-investments-inc-announces-november-2026-distributions (November 17, 2026): ex-date 2026-11-26; pay-date 2026-12-02; CAD 0.35. Added to a separately dated 48-row cash ledger; previous entries retain their provenance labels.
- Purpose performance page as of 2026-11-30: 1M 4.68%, 3M 17.91%, 6M -1.66%, YTD -5.01%, 1Y -0.83%, 3Y annualized 19.00%, since inception annualized 25.41%. November NAV return from issuer NAV 17.14 on October 30, 17.56 on November 30 and 0.35 distribution at 16.07 ex-date NAV: 4.681749%; rounding agrees with issuer 1M.
- CIBC product page https://cdr.cibc.com/en/cdr-directory/TSLA displayed December 11 update and N/A for both dividend history and corporate actions. This supports the no-extra-cash-flow assumption, not independent validation of historical daily quotes.
- Collection workflow produces candidates only; do not promote until exact endpoints, native calendars, full overlap revisions, distribution entitlements and source checks have been reviewed. No new published returns or replacement of frozen inputs.

- Purpose overview https://www.purposeinvest.com/funds/tesla-yield-shares-purpose-etf separately reported NAV CAD 14.44 as of 2026-12-10; this is a dated issuer spot observation, not part of the cached CSV excerpt. December 11 NAV remains unconfirmed.

## User-supplied full issuer CSV (December 10 endpoint)

- File: data/raw/purpose/ytsl_2026-12-10.csv, 27,751 bytes, SHA-256 fcd078aeafc41b23d43502219192c1494978deff9a743692d120638a71c49a51. The Git blob SHA af7351fd880546c7875c9843b4a09e4accb91af7 matches the uploaded file exactly. Removing the 14 new rows reproduces the original frozen Purpose raw file byte-for-byte (Git blob aa1d17f23b279c9c2d7cff31fa7eef4031ea3087).
- 999 rows, no duplicate dates, no missing or nonpositive NAV, three existing missing market price/volume entries. All 48 cash ex-dates match the native NAV calendar.
- Recomputed all seven November 30 issuer return anchors independently using the existing nav.py arithmetic and 365.25-day annualization convention. All seven pass the existing 0.20 percentage point diagnostic tolerance; largest absolute difference 0.020718 pp. See 2026-11-30-nav-reconciliation-candidate.csv. This check is an independent calculation, not a new Python CI execution.
- December 11 NAV still absent. Do not label this file as a December 11 snapshot or publish December 11 total returns. Prior excerpt superseded by complete December 10 download.
