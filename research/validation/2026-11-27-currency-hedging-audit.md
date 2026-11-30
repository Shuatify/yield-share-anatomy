# Currency and Hedging Audit — 2026-11-27

## Provenance and scope

Source repo: https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef .

Four full source CSVs were read through the GitHub connector at that commit and independently processed in JavaScript, separate from the existing pandas modules. Git blob IDs (not SHA-256 file digests):

- `tsla_yahoo_daily.csv`: `19de8e23253654880dec7f76e5fd7ade53d2135b`
- `usdcad_boc_daily.csv`: `62ee28b45a1ad74a771769e4c15dac4e9e339b89`
- `ytsl_purpose_daily.csv`: `a1abcbefa0c0446476723f0b9ac5bb2ddfd0a0d1`
- `ytsl_cash_distributions.csv`: `8b807a5c06cd5d9d450ebebc7a750964be719853`

985 NAV observations; 47 cash events; 963 exact shared dates in the comparison window. All cash event dates had NAV observations. FX ages on common dates: 955 same day, four one day, four three days. Cash event source verification remains provisional. No changes were made to the remote repo or website.

## Phase 2A — Independent results

Window: 2022-12-21 through 2026-11-20.

| Component | Value |
|---|---:|
| TSLA USD | +151.3774724960% |
| USD/CAD change | +5.2380252718% |
| Equity/FX interaction | +7.9291902652 pp |
| Total currency conversion increment | +13.1672155370 pp |
| TSLA CAD | +164.5446880330% |
| YTSL NAV DRIP | +120.4113949222% |
| TSLA CAD minus YTSL | 44.1332931108 pp |
| TSLA USD minus YTSL | 30.9660775738 pp |

Exact multiplicative identity W_CAD = W_USD × W_FX. The simple-return bridge includes interaction; the log-wealth gap of 0.182514412852 splits exactly into 0.051054505962 from currency conversion and 0.131459906890 residual USD-versus-YTSL log gap. Neither the residual nor the log decomposition identifies option or leverage effects.

| Year | Start | End | TSLA USD % | TSLA CAD % | YTSL % | Currency increment pp |
|---|---|---|---:|---:|---:|---:|
| 2022 partial | 2022-12-21 | 2022-12-30 | -10.460134 | -10.907439 | -12.192325 | -0.447305 |
| 2023 | 2022-12-30 | 2023-12-29 | 101.721055 | 96.984840 | 89.785097 | -4.736215 |
| 2024 | 2023-12-29 | 2024-12-31 | 62.524148 | 76.815361 | 45.671142 | 14.291213 |
| 2025 | 2024-12-31 | 2025-12-31 | 11.360936 | 6.074987 | 16.833266 | -5.285949 |
| 2026 partial | 2025-12-31 | 2026-11-20 | -23.103263 | -19.630398 | -22.285972 | 3.472864 |

Monthly (46 complete months, Jan 2023–Oct 2026): Benchmark-minus-YTSL monthly differences are positive in 23/46 cases against CAD and 22/46 against USD. Mean benchmark-minus-YTSL monthly difference: +0.139947 pp against CAD; +0.093699 pp against USD. Rolling 12-month intervals (35): currency increment ranges from -7.574339 pp to +17.528038 pp; Benchmark-minus-YTSL rolling differences are positive in 22/35 cases against each benchmark. Rolling intervals overlap and are not independent samples.

## Phase 2B — Exploratory CDR evidence, NOT validated

Primary methodology: CIBC FAQ, https://cdr.cibc.com/en/faq (retrieved 2026-11-27). CDR ratio is adjusted daily; CIBC identifies interest-rate differences, FX/equity volatility and hedge implementation/timing as potential tracking factors. Forward quote spread averages up to 0.60% annually. CDR ratio and forward rate history are advertised by https://cdr.cibc.com/en/cdr-directory but their full dated tables could not be extracted in this session.

Exchange transition: TSX listing on 2025-02-05, https://www.tsx.com/en/news/new-company-listings?id=1898 ; Cboe delisting at close on 2025-02-13, https://cibc.mediaroom.com/2025-02-11-CIBC-voluntarily-de-lists-10-Canadian-Depositary-Receipts-from-Cboe-Canada . Verify both venue/ticker histories, overlap, splits, CUSIP/ISIN and actual closing-price convention. Do not assume they are separate assets or automatically stitch them.

YTSL launch documentation: https://www.globenewswire.com/news-release/2022/12/20/2576977/0/en/Purpose-Investments-Debuts-Yield-Shares-the-World-s-First-Yield-Focused-Single-Stock-ETFs.html . Initial stated hedge, 50% covered-call target and maximum 25% leverage target are not realized exposure observations. Historical policy amendments and actual hedge/option exposures require further audit.

Two secondary-source search results report TSLA CDR CAD 29.89 on 2026-11-20: https://twelvedata.com/markets/978821/stock/tsx/tsla/historical-data and https://www.fundlibrary.com/Stocks/Detail/833782?FundName=Tesla+CDR+%28CAD+Hedged%29 . The previously reported +129.92% would imply a starting value of approximately CAD 13.00. That value is **inferred**, not independently observed, so the full-window return is not validated.

Month-labelled CDR prices: https://www.digrin.com/stocks/detail/TSLA.NE/price (retrieved 2026-11-27). The source provides month labels rather than exact dates. Derived extract `2026-11-27-cdr-monthly-probe.csv` deliberately retains these labels separately from repository dates. `cdr_monthly_probe.py` reproduces the results. A second source shows a concrete mismatch: Twelve Data reports Oct 30, 2026 close CAD 34.50 versus the Digrin October value of CAD 34.48. Possible venue or pricing convention differences must be investigated. A September 30 close of 30.67 agrees with Fund Library. Annual CDR values are additionally consistent with Digrin/Stock Analysis year-end summaries (https://stockanalysis.com/quote/tsx/TSLA/financials/ratios/), but these may share an underlying vendor.

Exploratory comparison (Dec 2022 month anchor–Oct 2026; 46 monthly returns): TSLA USD +224.5738%; CDR +195.2055%; YTSL +193.0801%. Final YTSL wealth is ~0.72% below the CDR. YTSL wins 27/46 months vs CDR; CDR wins 5/46 vs TSLA USD. Mean CDR-minus-USD monthly difference -0.21635 pp. This supports pursuing the hedged benchmark; it is not a validated causal result and must not replace existing website numbers.

## Interpretation

- The unhedged CAD conversion effect is exactly identifiable for the frozen reference; it explains 13.1672 pp of the 44.1333 pp gap, not all of the CDR-versus-CAD difference.
- CDR tracking difference appears persistently negative in the exploratory monthly probe. It cannot be assigned entirely to fees, interest differentials or volatility without ratio/forward data and a documented pricing convention.
- YTSL's return is closer to the CDR in the exploratory comparison. This neither proves zero covered-call drag nor identifies the contributions of leverage and other mechanisms.
- Obtain the dated daily CDR ratio and FX forward history from CIBC, and daily market closes from the relevant venues across migration. Verify corporate actions and price dates before constructing a research-grade return series.

## Validation state

Independent full-source JS calculation was executed; proposed Python module uses the same definitions. Local pytest: 3 passed, 1 skipped (full repository snapshot absent in the execution container). The skipped test is intended to run in the real repo. Direct `git ls-remote` from the execution container failed DNS, so the full original pytest suite was not executed. The GitHub connector was read-only for this session by choice, in keeping with review-before-commit. The module and tests are proposed additions, not yet integrated, and the full CDR audit remains incomplete.
