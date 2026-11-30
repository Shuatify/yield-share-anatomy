# Source ledger — YTSL (2026-11-29 research cut)

Amounts transcribed in CAD, whole dollars. Expenses and distributions stored positive; P&L signed. No annual periods duplicated. The first fiscal year is partial. H1 is six months; H2 is arithmetic annual less interim, not a separate audited report. Expense detail in 2024 annual uses net totals; 2025 comparative shows gross 2,200,426 less 87,971 = 2,112,455. For H2 the net expense residual can include year-end adjustments; do not infer an average H2 unit count. No actual 2026 P&L estimated.

| ID | Issuer document | Pages / scope | Check |
|---|---|---|---|
| annual2024 | [Audited 2024](https://documents.purposeinvest.com/Docs/YTSL/financial_statements/en/Tesla%20%28TSLA%29%20Yield%20Shares%20Purpose%20ETF%20Financial%20Statements%202024-10-31.pdf) | printed 24–25: YTSL FY2024 and FY2023 comparative | extracted text; screenshot unavailable (cache miss) |
| annual2025 | [Audited 2025](https://documents.purposeinvest.com/Docs/YTSL/financial_statements/en/Tesla%20%28TSLA%29%20Yield%20Shares%20Purpose%20ETF%20Financial%20Statements%202025-10-31.pdf) | printed 23–24: statements; 25: holdings/schedules; 26: FX risk; common notes 38–42: accounting, leverage | statements screenshot verified; schedules/notes extracted text; schedule screenshot unavailable |
| interim2025 | [Interim 2025](https://documents.purposeinvest.com/Docs/YTSL/financial_statements/en/Tesla%20%28TSLA%29%20Yield%20Shares%20Purpose%20ETF%20Financial%20Statements%202025-04-30.pdf) | printed 21–22: FY2025H1 and FY2024H1 | extracted text; screenshot unavailable |
| mrfp2025 | [Annual MRFP 2025](https://documents.purposeinvest.com/Docs/YTSL/mrfp/en/Tesla%20%28TSLA%29%20Yield%20Shares%20Purpose%20ETF%20MRFP%202025-10-31.pdf) | monthly distributions; financial highlights and ratios p.3 | extracted text; screenshot access denied |
| missing2026 | [Issuer document listing](https://www.purposeinvest.com/funds/tesla-yield-shares-purpose-etf/documents) | 2026-04-30 statements listed | PDF contents could not be retrieved; not used |

The 2024 comparative in the 2025 annual report was transcribed separately for the overlapping statement fields and compared exactly. This is a cross-document check, not independent audit of issuer accounting.

`fiscal_return_anchors.csv`: recomputed directly from four files read from [commit abeb202d1274c3ea79f35d530dcc7b61f14e63ef](https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef). NAV index uses exact ex-date NAV factors; cash distribution seed remains provisional. Git blob SHA identifiers (not SHA-256):

- `data/snapshots/2026-11-20/tsla_yahoo_daily.csv`: `19de8e23253654880dec7f76e5fd7ade53d2135b`
- `data/snapshots/2026-11-20/usdcad_boc_daily.csv`: `62ee28b45a1ad74a771769e4c15dac4e9e339b89`
- `data/snapshots/2026-11-20/ytsl_purpose_daily.csv`: `a1abcbefa0c0446476723f0b9ac5bb2ddfd0a0d1`
- `data/events/ytsl_cash_distributions.csv`: `8b807a5c06cd5d9d450ebebc7a750964be719853`

2025 year-end stock position 698,723 shares, CAD 447,426,035 fair value; NAV CAD 358,708,997; leverage balance CAD 70,609,612. Schedule 2 calls 20 line items, reported premium CAD 8,251,946 and liability CAD 6,163,521. Schedule 1 forwards net liability CAD 1,897,555. Note 11 reported loan rate 4.55% as of 2025-10-31; period interest CAD 2,525,831. Note E net currency exposure CAD 28,190,587 (7.9% of NAV); 2024 CAD 5,071,966 (3.1%).

MRFP net MER 2023/24/25 1.70/1.81/1.63%; before leverage 0.52/0.53/0.51%; TER 0.14/0.13/0.09%. 2025 monthly distributions 0.30 (Nov, Dec 2024), 0.55 (Jan–Jul 2025), 0.60 (Aug–Oct 2025); sum 6.25. Not a tax classification or proof of cash funding source.

Additional leverage-note QC (do not use these note figures to overwrite primary statements): FY2024 annual note 11 p.44 reports rate 5.38% at Oct 31, 2024 and interest 1,392,130 vs comprehensive income's loan-facility interest and related expenses 1,427,514 (difference 35,384; narrower label may matter). The extracted note lists maximum borrowing 5,368,793 despite year-end leverage balance 24,982,560: possible extraction or issuer inconsistency, not used. Interim 2025 p.40 reports rate 5.00% at Apr 30, 2025 and interest 1,081,562 vs comprehensive income 1,081,362 (difference 200); note lead-in references Oct 31, 2024 whereas table headings reference Apr 30, 2025. Screenshot validation unavailable. Preserve both figures, flag for PDF inspection; use primary income statement's interest-and-related-expenses for arithmetic reconciliation. FY2025 annual note matches comprehensive income exactly. These rate snapshots are not a historical daily financing series.
