# Phase 2E — Risk-matched comparison

Status: exploratory counterfactual; not realized option or CDR attribution. All results use frozen repo commit `abeb202d1274c3ea79f35d530dcc7b61f14e63ef`, 2022-12-21 to 2026-11-20. Input Git blob SHAs (not SHA-256): TSLA `19de8e23253654880dec7f76e5fd7ade53d2135b`, FX `62ee28b45a1ad74a771769e4c15dac4e9e339b89`, NAV `a1abcbefa0c0446476723f0b9ac5bb2ddfd0a0d1`, cash `8b807a5c06cd5d9d450ebebc7a750964be719853`. Source: https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef . Rates are the Phase 2C manually transcribed proxy inputs, not independently re-audited here. All cash distributions remain provisional.

## Method

Use the Phase 2C 1x hedge factor H = stock_factor * FX_factor + forward_factor - FX_factor, with the policy-rate forward proxy and 60 bp annualized hypothetical spread. For a target leverage L, each US session gross factor is 1 + L*(H-1) - (L-1)*funding_rate*elapsed_years. Funding defaults to CA policy + 100 bp; ACT/365.25 convention. Risk calculations use 963 shared closing observations (962 return intervals) after compounding the hedge and leverage on all 983 US observations. NAV DRIP constructed on independent NAV calendar before sampling. BoC FX as-of backward <=5 calendar days. Volatility is sample standard deviation of common-interval log returns times sqrt(252), an approximation because intervals have unequal length. Beta is intercept-inclusive OLS on simple common-interval returns against the same 1x hedge. Drawdown measured on common closes. No tax, actual options, turnover cost, margin friction, realized forwards, or actual lending terms modeled.

Fit L in [0,1.5] by bisection against historical realized YTSL volatility or beta. Full-period fit is retrospective. Walk-forward fits only on prior calendar year or prior 12 month-end anchors, then holds target L through next year or month; daily leverage reset. Year-end anchors: 2022-12-30, 2023-12-29, 2024-12-31, 2025-12-31, 2026-11-20. Test starts 2023-12-29; 35 monthly tests include final partial November. The final partial year/month is not a training period. Walk-forward uses past observations within the retrospective frozen dataset; it is not a prospective preregistered test or proof of executable close-time rebalancing. Fit uses same close NAV; real NAV release timing could require a lag.

## Independent connector computation

| Full window | L | Return % | CAGR % | Vol % | MDD % | Beta |
|---|---:|---:|---:|---:|---:|---:|
| 1x hedge | 1 | 132.5755 | 24.0588 | 58.4307 | -54.2029 | 1 |
| Vol match | 1.09231235 | 131.5334 | 23.9166 | 63.8234 | -57.8042 | 1.09239 |
| Beta match | 1.07884564 | 131.8461 | 23.9593 | 63.0365 | -57.2930 | 1.07891 |
| YTSL | n/a | 120.4114 | 22.3682 | 63.8234 | -58.3116 | 1.07891 |

| Test year | Vol L | Vol return % | Beta L | Beta return % | YTSL return % |
|---|---:|---:|---:|---:|---:|
| 2024 | 1.07195949 | 62.4758 | 1.05875702 | 62.0558 | 45.6711 |
| 2025 | 1.06546923 | 7.5309 | 1.05018872 | 7.8175 | 16.8333 |
| 2026 partial | 1.11952946 | -28.3083 | 1.10936022 | -27.9905 | -22.2860 |

| Walk-forward window | Return % | CAGR % | Vol % | MDD % | Beta |
|---|---:|---:|---:|---:|---:|
| YTSL | 32.2633 | 10.1448 | 64.8463 | -58.3116 | 1.08171 |
| 1x hedge | 31.2133 | 9.8418 | 59.2213 | -54.2029 | 1 |
| 1.1x hedge | 26.1835 | 8.3681 | 65.1333 | -58.0939 | 1.10008 |
| 1.25x hedge | 16.8191 | 5.5187 | 74.0096 | -63.4420 | 1.25024 |
| Annual vol | 25.2538 | 8.0916 | 63.9136 | -56.8328 | 1.07872 |
| Annual beta | 25.8184 | 8.2597 | 63.1233 | -56.2590 | 1.06529 |
| Monthly vol | 28.5666 | 9.0711 | 64.3338 | -56.8555 | 1.08679 |
| Monthly beta | 29.0083 | 9.2004 | 63.5986 | -56.2696 | 1.07430 |

Funding sensitivity, vol match: full window 135.4178%, 132.3708%, 131.5334%, 130.6990% for zero, policy, policy+100, policy+200 bp. Corresponding annual walk-forward: 26.4997%, 25.5593%, 25.2538%, 24.9492%. No scenario flips direction within each window.

## Uncertainty

Moving-block bootstrap of already-computed paired log-return differences, fixed block 20, 2,000 replicates, deterministic seed 20261129, empirical percentile bounds. This is conditional on the selected model and leverage path; it does not refit at each resample, account for specification search, or establish prospective significance. All intervals span zero.

| Vol matched | Observed log gap (YTSL minus model) | 95% percentile interval |
|---|---:|---:|
| Full | -0.04922836 | [-0.34668336, 0.26732597] |
| Annual walk-forward | 0.05445240 | [-0.18923504, 0.30220357] |
| Monthly walk-forward | 0.02834804 | [-0.21623643, 0.28611968] |

No evidence for stable positive or negative residual strategy value at this uncertainty level. Full-period versus walk-forward comparisons use different periods; the sign reversal does not prove the matching method itself caused the reversal. On the same walk-forward window, 1x hedge nearly matches YTSL with less measured risk. Equal volatility/beta is not equivalent to equal downside risk, skew, tail loss, liquidity or tax exposure.

Next step: fixed-model start/end sensitivity and rolling windows on identical dates; separately obtain YTSL historical exposure/option holdings, actual forward rates and validated CDR price/ratio series. Do not infer option P&L from the residual. Do not publish article changes yet.

## Execution status

Historical outputs independently computed in JavaScript against all four fetched frozen CSVs via GitHub connector. Packaged Python implementation passed four synthetic tests; one true-snapshot integration test skipped (container cannot resolve GitHub and original snapshot files not locally mounted). No full repo suite run. No remote writes. Python outputs must be checked against above results when applied. The code writes actual SHA-256 hashes of local inputs at run time.
