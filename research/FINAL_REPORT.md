# YTSL vs. TSLA: Final research report

**Research cut:** November 30, 2026. **Market window:** December 21, 2022–November 20, 2026. **Financial-statement coverage:** inception–April 30, 2026. **Frozen source commit:** [`abeb202d1274c3ea79f35d530dcc7b61f14e63ef`](https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef).

This is the consolidated research record, not website copy, an investment recommendation, or a reconstruction of every fund trade. Earlier phase reports are retained as a chronological audit trail; where their scope or evidence status differs, this report supersedes their interpretation. The study stops at the boundary of the available evidence.

## 1. Main findings

- YTSL NAV with distributions reinvested grew 120.41%, versus 164.54% for unhedged TSLA valued in CAD. The 44.13 percentage-point gap is **not covered-call drag**.
- The existing frozen TSLA CDR candidate grew 129.92%; YTSL was 9.51 points behind it. The CDR historical backfill is not independently verified. This is an observed vendor-data comparison, not a perfectly matched hedge experiment.
- Direct currency conversion adds 13.17 points to TSLA USD return over this window. Additional hedge effects are investigated using explicitly hypothetical scenarios, not assigned as actual fund costs.
- YTSL was more exposed to negative than positive moves in the synthetic hedge reference. It had higher realized volatility and a deeper maximum drawdown than the 1x reference. Larger arithmetic average returns did not translate into larger compound wealth.
- Risk-matched comparisons and holding-period results depend on the sample window and assumptions. Conditional bootstrap intervals for risk-matched relative log wealth include zero. No persistent alpha or permanent disadvantage is established.
- Reported option accounting P&L was positive in FY2023, FY2024, FY2025 and FY2026H1. Aggregate net option P&L was CAD 98.94 million through April 2026. This is not the incremental return from writing options, nor cash premiums earned or paid out to investors.

## 2. Frozen data and return conventions

Inputs: Purpose daily NAV; Yahoo TSLA USD adjusted close; Bank of Canada USD/CAD; 47 provisional cash distribution events and separate notional events; existing Yahoo TSLA CDR candidate. Compute each NAV DRIP path on its native calendar using exact cash ex-date NAV factors, before joining. Use the last known FX reference subject to a staleness bound. All market comparisons start and end at the same closes (963 observations, 962 paired intervals); some intervals span multiple trading sessions. The reference USD return is not a CAD-hedged investment. Wealth normalized to 1 in the consolidated export (legacy three-way tables normalize to 100). All returns are nominal, before investor taxes, spreads and execution costs.

NAV reconciliation against seven issuer return horizons was completed in Phase 1; the 2026 interim MRFP corroborates the fiscal NAV return at the reported rounding precision. Purpose NAV is not necessarily the price an investor could transact at. Earlier market-price data defects remain documented. For distribution inputs, six FY2026H1 ex-date/pay-date/amount records match issuer announcements; FY2025 monthly amounts also match issuer reporting, but the full 47-event history has not been individually source-certified. The 2025 annual notional distribution differs by CAD 0.01 per unit across issuer disclosures; retain both, never add a notional distribution as cash.

| Series | Cumulative return | End wealth per CAD 100 initial (USD series: USD 100) | Evidence class |
|---|---:|---:|---|
| TSLA CAD, unhedged | 164.5447% | 264.5447 | computed reference |
| TSLA USD | 151.3775% | 251.3775 | computed USD reference |
| TSLA CDR CAD | 129.9231% | 229.9231 | provisional vendor candidate |
| YTSL NAV DRIP | 120.4114% | 220.4114 | reconstructed NAV, provisional distribution seed |

The CDR candidate has 983 native price rows; 539 before the TSX transition are vendor backfill without a validated independent exchange overlap. Three point checks and consistent monthly observations are useful but insufficient for complete validation (another service may share the same upstream vendor). Close equals adjusted close in the archived data; the no-distribution assumption is based on CIBC disclosures, not independent historical event certification. The candidate is already present in the frozen repo. See [CDR provisional audit](validation/2026-11-24-tsla-cdr-provisional-audit.md) and [three-way results](validation/2026-11-24-three-way-return-results.md). These supersede any earlier implication that no complete candidate existed.

CDR vs unhedged gap: 34.6216 pp; CDR vs YTSL: 9.5117 pp. The latter corresponds to about 4.14% less terminal wealth for YTSL relative to CDR, not 9.51% less wealth. About 78.45% of the original percentage-point gap already exists between the two TSLA references. **This is arithmetic, not a causal allocation to FX or hedge costs.** CDR and YTSL hedge different exposures and use different conventions; one is market close, the other NAV.

## 3. Currency and counterfactuals

With USD equity return S and CAD-per-USD exchange return F, the unhedged CAD return is S + F + S×F. Over the common window, F = 5.2380%, interaction = 7.9292 points, sum = 13.1672 points. The USD-vs-YTSL gap is 30.9661 pp, but USD return alone is not an investable CAD hedge. CDR-vs-USD gap does not identify CDR fees.

The synthetic hedge offsets beginning-of-period USD notional and resets daily; policy-rate differential proxies carry, plus optional fixed spread assumptions. The monthly-reset zero-carry sensitivity changes reset timing, not the underlying stock. Funding is assumed on excess leverage using Canadian policy rate +100 bp (or zero in a sensitivity), not realized financing. The 60 bp spread is a scenario, not a fitted or measured actual CDR fee. The 26 policy-rate input observations were cross-checked against official Bank of Canada and Federal Reserve effective dates and levels (US midpoint). Policy rates remain proxies for actual forwards; no actual execution-level carry was observed.

| Scenario | Return |
|---|---:|
| Daily hedge, zero carry | 147.2070% |
| Monthly reset, zero carry | 146.7673% |
| Daily, policy differential | 138.0967% |
| Daily, policy differential +30 bp | 135.3199% |
| Daily, policy differential +60 bp | 132.5755% |
| 1.1x daily reset, funded, 60 bp reference | 131.3305% |
| 1.25x daily reset, funded, 60 bp reference | 123.9078% |

The USD return minus the 60 bp illustration is 18.8020 pp; the illustration differs from the CDR candidate by 2.6524 pp. A small residual does not validate the model or establish causal contributions. All models are illustrative, selected in exploratory research, and do not reproduce actual CDR forwards, YTSL option positions, funding transactions or FX hedge ratios.

Sources: [BoC policy history](https://www.bankofcanada.ca/rates/interest-rates/key-interest-rates/), [BoC bank rate](https://www.bankofcanada.ca/stats/bank_rate), [Federal Reserve target rate history](https://www.federalreserve.gov/fomc/fundsrate.htm); [synthetic hedge report](validation/2026-11-28-synthetic-hedge.md).

## 4. Risk, compounding and horizon

Against the 1x synthetic 60 bp reference, the paired OLS beta is 1.0789; positive-interval beta 1.0277 (493 intervals), negative-interval beta 1.1530 (469). Difference 0.1254. Descriptive moving-block bootstrap 95% ranges for the difference: 5-interval [0.0625, 0.1796], 20-interval [0.0583, 0.1749], 63-interval [0.0673, 0.1540], 2,000 replications each. The model conditions on the realized path, and the resampling does not model future regime change. The ratio of arithmetic average positive returns is 107.64%; negative returns 108.01%. These are descriptive conditional mean ratios, not standard annualized capture ratios. This asymmetry cannot be attributed exclusively to calls.

| Series | Approx. annualized paired log volatility | Maximum drawdown |
|---|---:|---:|
| YTSL | 63.82% | −58.31% |
| 1x hedge reference | 58.43% | −54.20% |
| 1.1x funded reference | 64.27% | −58.09% |
| 1.25x funded reference | 73.05% | −63.44% |

Exact log wealth bridge, YTSL minus 1x hedge: sum of arithmetic returns difference +0.069217; curvature difference −0.122936; total relative log wealth −0.053719. It is a mathematical identity, not proof of options or financing losses. YTSL's earlier peak recovery in the 2024–25 drawdown is one episode, not a future guarantee.

Full-window ex-post volatility matching selects 1.092312x, return +131.5334% (YTSL +120.4114%); beta matching selects 1.078846x, +131.8461%. Fitting the entire period is retrospective. Walk-forward fits use trailing data and a fixed chronological schedule, with a common out-of-sample window 2023-12-29 to 2026-11-20:

| Series | OOS return |
|---|---:|
| YTSL | 32.2633% |
| 1x synthetic hedge | 31.2133% |
| Annual volatility fit | 25.2538% |
| Annual beta fit | 25.8184% |
| Monthly volatility fit | 28.5666% |
| Monthly beta fit | 29.0083% |

The 1x model is less volatile than YTSL; walk-forward risk is not exactly equal. This is chronological simulation rather than a tradable execution guarantee (closing NAV publication timing may require a lag). The reversal from full-window comparison reflects the different period as well as the calibration. Conditional moving-block bootstrap intervals (20, 2,000 reps) for YTSL minus matched log wealth include zero: full [−0.3467, +0.2673], annual walk-forward [−0.1892, +0.3022], monthly walk-forward [−0.2162, +0.2861]. They do not incorporate refitting or model selection uncertainty.

Overlapping holding-window win counts versus fixed funded 1.1x: 3m 496/899; 6m 418/838; 12m 282/717; 24m 169/472; 36m 112/225. For 12m windows starting in 2025, 219/219 win, compared with 17/245 starting in 2023. These are not independent trials, nor a forecast. Moderate-rising-market group results are descriptive; time, volatility and path are confounded. See [exposure](validation/2026-11-29-hedged-exposure.md), [risk matching](validation/2026-11-29-risk-matched.md), [horizon robustness](validation/2026-11-29-horizon-robustness.md).

## 5. Financial-statement attribution (CAD, fund level)

| Period | Stock P&L | Option P&L | Forward P&L | Net operations |
|---|---:|---:|---:|---:|
| FY2023 (partial, audited comparative) | −6,530,264 | 7,056,510 | −1,836,783 | −2,112,972 |
| FY2024 (audited) | 35,301,156 | 11,479,738 | −4,689,457 | 39,071,900 |
| FY2025 (audited) | 148,307,508 | 44,670,768 | −10,352,666 | 177,086,159 |
| FY2026H1 (unaudited) | −102,205,346 | 35,731,955 | 8,287,886 | −58,277,353 |
| Cumulative | 74,873,054 | 98,938,971 | −8,591,020 | 155,767,734 |

P&L is realized plus change in unrealized, not merely realized premiums. Do not sum the overlapping H1/H2 breakdown with annual totals. Cumulative other components: FX −180,199; interest +499; reported dividend income +6,064 (source unspecified); financing −6,120,350; management −2,363,946; transaction costs −456,719; other net expenses −338,620. Arithmetic identity and NAV changes reconcile. Unit transactions, changing AUM and timing mean these dollars cannot be compared to per-unit compound return or interpreted as investor attribution percentages. Reported distributions of CAD 191,543,508 do not establish a cash funding share for options or a tax ROC classification.

Two holdings snapshots provide context only: October 31, 2025 (2,846 contracts, 698,723 shares; 40.73% nominal coverage), April 30, 2026 (3,632 contracts, 930,555 shares; 39.03%); assumes 100 shares per contract. Neither is delta-adjusted or an estimate of average historical exposure. The reported equity market value exceeds NAV at these dates; this does not identify daily leverage. Accounting notes describe expiry/close and exercised-put cost basis but do not resolve written-call assignment allocation. No incremental option strategy value can be established without sufficient transaction and counterfactual evidence.

FY2026H1 NAV DRIP −15.9636% matches issuer −16.0% rounded; opening NAV/unit CAD 26.67, closing CAD 19.07. MRFP financial highlights and ratios are separate from the accounting totals. Known unresolved items: FY2026H1 forward fair-value change vs unrealized P&L CAD 2; naive distribution payable/cash bridge CAD 8.1M; ambiguous financing note date and unspecified dividend source; prior FY2024/interim 2025 financing note differences. The actual financial statements were transcribed from issuer reports, not reconstructed from hypothetical hedge returns. The FY2026 full annual statement is outside this research cut.

Source records: [FY2023–25 ledger](../data/reference/fund_accounting/source_ledger.md) (historical acquisition status), [FY2026 source](../data/reference/fund_accounting/source_2026_interim.md), [2026 interim report](validation/2026-11-30-fy2026-interim-accounting.md), [MRFP addendum](validation/2026-11-30-interim-mrfp-addendum.md). The user-supplied interim PDF hash was verified again; annual FY2025 statement and FY2024 comparative visually cross-checked. Not every historical source page was independently re-acquired during the final audit; the transcription and prior source limitations are retained.

## 6. Release boundaries and reproducibility

Supported: historical reconstructed NAV return, arithmetic currency effect, observed candidate CDR comparison with caveats, descriptive risk and path sensitivity, and reported accounting P&L. Not supported: a causal decomposition of the 44.13 pp gap into actual fees/option cost, proof that writing calls enhanced or destroyed value, accurate reconstruction of daily coverage or leverage, generalizable alpha, or a tax-adjusted investor return. Stop option-position reconstruction here. Further data acquisition is not part of this consolidation.

Run from the repository root using Python 3.13 and the existing lockfile:

```sh
uv sync --locked
uv run --locked pytest -q
uv run --locked python -m yield_share_anatomy.final_audit
```

The audit checks seven SHA-256 inputs, independently generated currency/NAV paths across every shared close, the CDR endpoint, gap and log-wealth identities, issuer event checks and financial statement arithmetic. `outputs/final_audit/summary.json` and `wealth_daily.csv` are the consolidated numerical interface. Component outputs include all scenario, risk, horizon and fiscal tables. `research/evidence_ledger.csv` maps claims to reproducible evidence and caveats. Existing raw inputs and historical reports are unchanged. A passing test suite is a calculation/reproducibility check, not independent certification of all upstream market or issuer records.

The website remains unchanged. When editorial work resumes, publish only claims whose evidence class is disclosed; derive article figures from these canonical outputs instead of retyping values.
