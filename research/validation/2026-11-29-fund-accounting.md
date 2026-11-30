# Phase 3A — Fund-level accounting attribution (YTSL)

Research cut 2026-11-29. This is a review package, not a new published article or trading signal. See `data/reference/fund_accounting/source_ledger.md` for sources and limitations. The accessible audited annual records cover inception through 2025-10-31; 2026-04-30 report is listed by Purpose but not retrieved. Interim 2025 is unaudited. H2 is derived, not separately audited. The source CSVs are manual transcriptions; the original PDFs are linked, not embedded. No historical repo inputs changed.

## Reconciled findings

CAD million (rounded). Stock/option/forward P&L = realized + change in unrealized. Other FX = transaction FX realized + unrealized change + FX on cash. Net operating result excludes distributions and unit issuance/redemption.

| Period | Stock | Options | FX forward | Other FX | Interest + related expense | Net operations |
|---|---:|---:|---:|---:|---:|---:|
| FY2023 (partial) | -6.530 | 7.057 | -1.837 | -0.327 | -0.308 | -2.113 |
| FY2024 | 35.301 | 11.480 | -4.689 | -0.907 | -1.428 | 39.072 |
| FY2025 | 148.308 | 44.671 | -10.353 | -1.720 | -2.526 | 177.086 |
| FY2024 H1 | -12.988 | 4.334 | -1.076 | -0.176 | -0.499 | -10.647 |
| FY2024 H2 (derived) | 48.289 | 7.145 | -3.613 | -0.731 | -0.928 | 49.719 |
| FY2025 H1 | 15.341 | 8.950 | -2.728 | -0.245 | -1.081 | 19.680 |
| FY2025 H2 (derived) | 132.966 | 35.721 | -7.624 | -1.475 | -1.444 | 157.406 |

All seven period bridges reconcile to the dollar. FY2024 overlapping primary statement fields match the FY2025 audited comparative. Cumulative annual net operating P&L 214,045,087; stock 177,078,400; options 63,207,016; forwards -16,878,906; other FX -2,954,136; interest income 499; financing expense -4,261,545; management fees -1,568,562; transaction costs -371,181; residual net expenses -206,498. Cumulative distributions 99,472,658 and net unit transactions 244,136,568. Closing net assets reconcile: 0 + 214,045,087 + 244,136,568 - 99,472,658 = 358,708,997.

## Interpretation and accounting limits

Positive option-account P&L is directly observed, not a simulated premium. Under Note 3, written premiums begin as derivative liabilities, marks change unrealized P&L, expiration or closing can generate realized P&L, and exercised put premiums affect acquisition cost. Call exercise/assignment can change stock realization and subsequent exposure; the reports inspected do not separately identify assignment-linked foregone upside. The equity line contains CAD translation as well as equity performance, and currency forwards offset currency exposure; forward losses are not equivalent to hedge implementation costs. Historical fund flow magnitudes make summed CAD dollars unsuitable as per-unit TWR attribution. The 63.54% options-P&L/distributions ratio is only a scale comparison, not a cash-funding share or tax-character claim. Options are pooled, so neither individual covered calls nor all historical call/put outcomes are isolated. Do not claim that covered calls have been proven beneficial relative to a no-call counterfactual.

## Fiscal periods and return cross-check

Exact date anchors were independently reconstructed from the repository's frozen files via GitHub connector. FY2023 starts at inception, 2022-12-19, unlike Phase 2's common comparison start of 2022-12-21. These comparisons are NAV DRIP (provisional seed) vs USD original and CAD converted TSLA adjusted-close reference. They are not accounting P&L attribution. All fiscal anchors fall on actual shared dates. 2025 MRFP per-unit cash amounts agree with all twelve seed amounts at month level, totaling 6.25; exact ex-date audit still pending. 2024 reported cash-like distribution amount 4.00 matches seed sum; another 2.07 per unit classified as capital gains in MRFP is not to be added automatically as cash. 2023 seed sum 3.5036 rounds to issuer 3.50. Confirm actual tax event treatment and dates separately.

| Period | YTSL NAV DRIP | TSLA USD | TSLA CAD |
|---|---:|---:|---:|
| FY2023 (partial) | 18.63% | 34.01% | 36.15% |
| FY2024 | 17.77% | 24.40% | 24.81% |
| FY2025 | 84.80% | 82.73% | 84.07% |
| FY2024 H1 | -12.49% | -8.74% | -9.57% |
| FY2024 H2 | 34.58% | 36.32% | 38.01% |
| FY2025 H1 | 5.28% | 12.93% | 12.09% |
| FY2025 H2 | 75.53% | 61.81% | 64.22% |

FY2023 fund-level loss despite positive NAV DRIP is not a contradiction: timing of unit issuance/redemption, exposure and returns differs. Weighted-average-unit P&L is not TWR. Source anchors independently calculated; optional `--snapshot` and `--events` verifies them directly against a local checkout.

## Actual year-end exposures, 2025-10-31

Stock CAD 447,426,035 (124.73% of net assets); borrowing 70,609,612 (19.68% of net assets); equity shares 698,723. Sum of 20 call rows: 2,846 contracts; assuming standard multiplier 100, nominal 284,600 / 698,723 = 40.73% share coverage, not delta-adjusted or period-average exposure. Premium 8,251,946 and liability fair value 6,163,521 match schedule totals. The difference 2,088,425 is an open-position mark vs inception premium, not annual option P&L. Forward rows sum to -1,897,555 and net USD notional sold 246,088,659. Issuer risk note reports residual USD exposure 7.9% of NAV (3.1% FY2024). Neither identical daily hedging to CDR nor zero USD exposure is established.

Loan-facility note reports 2025-10-31 rate 4.55%, versus prior Phase 2 proxy 3.25% on the same date (2.25% policy + 1%). Snapshot gap 130 bp, not full-period error. Rate at 2024-10-31 5.38% and 2025-04-30 5.00%. FY2024 and FY2025H1 loan-note vs income-statement discrepancies flagged in ledger. Actual financing expense comes from primary statement, not the proxy. MRFP net MER minus pre-leverage MER: 1.18, 1.28, 1.12 pp in FY2023–25. Distinguish management fee 0.40% from actual expense ratio. TER separate; no double subtraction of expenses from NAV.

## Validation and next gate

Five standalone tests pass, plus 7/7 exact bridges, cumulative capital bridge, overlapping FY2024 values, position schedule totals, and frozen-return anchor output. Full existing repo pytest not run. Local integration with original CSV not executed here; connector-based independent reconstruction already used exact full input sequences. 2026 financial statements, tax factors, CDR daily historical ratio/forward rates and actual YTSL transaction ledger remain missing. Prioritize obtaining original 2026 interim and subsequently full annual financial statements (when available), cross-check all note discrepancies with original PDFs, inspect call assignment policy/transaction records, and use daily capital or asset exposures before estimating per-investor component returns. Do not infer missing periods or claim causality from aggregate accounting rows.
