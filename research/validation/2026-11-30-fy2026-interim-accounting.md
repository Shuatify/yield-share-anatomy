# FY2026 H1 — Fund accounting addendum

Source: user-supplied Purpose Funds unaudited interim statements, 30 April 2026. See `data/reference/fund_accounting/source_2026_interim.md` for source hash, pages and limitations. Printed pages 23–26 and 45 checked against rendered PDF images. Amounts CAD, fund-level, not investor return contributions.

| Component | FY2026 H1 CAD | Cumulative through April 30, 2026 CAD |
|---|---:|---:|
| Stock P&L | -102,205,346 | 74,873,054 |
| Options P&L | 35,731,955 | 98,938,971 |
| FX forwards | 8,287,886 | -8,591,020 |
| Other FX | 2,773,937 | -180,199 |
| Financing expenses | -1,858,805 | -6,120,350 |
| Net operations | -58,277,353 | 155,767,734 |

Positive options accounting P&L offsets 34.96% of current-period stock accounting loss, not a causal comparison against a no-option portfolio. The option P&L total includes realized 38,948,126 and unrealized change -3,216,171. Fund-reported dividend income 6,064 is separate, not attributed to Tesla. The source does not specify written-call assignment treatment in sufficient detail for causal attribution. Prior period figures come from Phase 3A, not re-extracted here except the FY2025H1 comparative column (22 fields match exactly).

NAV bridge: 358,708,997 - 58,277,353 + 214,000,542 - 71,644,403 + 32,625,850 - 92,070,850 = 383,342,783. Net distribution after reinvestment 59,445,000 is not the actual cash paid. Cash flow reports 47,460,000 paid net of reinvestments; conventional payable bridge yields 55,560,000, discrepancy 8,100,000. Cash flow totals reconcile including FX adjustment; preserve source without inventing explanation. The source cash flow issuance/redemption signs are unusual. Tax nature of reinvestment not inferred.

Position at 2026-04-30: 930,555 TSLA shares; 3,632 short calls (20 lines), assumed 100 shares/contract => 39.03% nominal coverage. Strike USD 352.50–395; expiry May 2, 9, 16 per report. Premium 5,353,728; liability 6,416,685. Ten FX forwards mature June 18, counterparty CIBC; net fair value 3,918,317. Net USD exposure 22,687,559 (5.92% NAV), not unhedged share of gross equity. Equity/NAV 125.84%, loan/NAV 22.17%. Forward carrying value change differs by CAD 2 from reported unrealized change. Note 11 prints 4.30% with October 31, 2025 heading despite interim-period introductory language; do not assign this rate to April 30 without clarification.

Run `python -m yield_share_anatomy.fund_accounting_2026` from repository root. Existing baseline inputs and module preserved. Results are reproducible in JSON. Full FY2026 financial statements, CDR daily ratio and actual option trade history remain outstanding.
