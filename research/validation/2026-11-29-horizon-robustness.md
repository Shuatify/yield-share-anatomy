# Phase 2F — Start-Date & Horizon Robustness

## Evidence and methods

- Frozen source commit: `abeb202d1274c3ea79f35d530dcc7b61f14e63ef` in `Shuatify/yield-share-anatomy`.
- Git blobs: TSLA `19de8e23253654880dec7f76e5fd7ade53d2135b`; BoC `62ee28b45a1ad74a771769e4c15dac4e9e339b89`; YTSL NAV `a1abcbefa0c0446476723f0b9ac5bb2ddfd0a0d1`; cash `8b807a5c06cd5d9d450ebebc7a750964be719853`. Paths as documented in Phase 2E. The frozen cash distribution seed remains provisional.
- 2022-12-21–2026-11-20, 983 US sessions, 963 exact shared observations. Construct NAV DRIP on its own calendar; reconstruct hedged and levered wealth on all US sessions before sampling shared dates. FX carried backward at most 5 calendar days. Reuse Phase 2C manually transcribed policy-rate proxy, not a newly verified forward-rate series. 60 bp annual assumed forward spread; financing on extra leverage is CA policy + 100 bp. No additional costs or taxes. Not actual YTSL or CDR implementation.
- Every eligible shared starting close, with calendar-month anniversary clamped to valid month day; final shared close on/before anniversary, maximum seven calendar days earlier. Exclude targets past snapshot end. Compare simple cumulative return differences in percentage points; win if difference exceeds 1e-9 pp, ties separate. Quantiles use linear interpolation (type 7). Relative wealth difference also generated. Fixed 1.1x is a previously selected approximate risk match, not pre-registered or guaranteed equal risk. 1.092312350302052x is the retrospective full-sample volatility fit from Phase 2E. Monthly sensitivity uses last shared close of each completed month; incomplete November 2026 excluded. Overlapping windows are descriptive, not independent trials. Volatility is sample stdev of shared-interval log returns times sqrt(252), approximate because intervals may span multiple sessions. Volatility groups use full-sample 12-month terciles, not forecast signals. Return groups use the realized 1x hedged benchmark return, not ex-ante classification.
- Numerical results independently computed via JavaScript on the four pinned GitHub CSVs. New Python implementation is included for reproduction; actual Python snapshot regression not executed in this environment (no DNS access to clone). New synthetic tests pass; no claim that whole repo tests passed. No remote write, no website modification, no actual CDR series included.

## Rolling calendar horizons

| Months | N | Last eligible start | CAD wins | 1x wins | 1.1x wins | Retrospective wins | 1.1x P10 pp | Median pp | P90 pp |
|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|
|3|899|2026-08-20|341|413|496|482|-7.330825|0.382040|3.916094|
|6|838|2026-05-20|273|320|418|407|-9.284091|-0.010033|7.336399|
|12|717|2025-11-20|259|278|282|281|-15.784789|-2.326199|13.129587|
|24|472|2024-11-20|45|204|169|179|-18.734467|-4.508494|9.288563|
|36|225|2023-11-20|0|60|112|112|-16.218314|-0.661862|7.053897|

All horizons start no earlier than 2022-12-21; no ties observed. Different horizons use different cohorts. Three-year windows are especially overlapping and begin within only 11 months. Do not interpret observed win rates as forward probabilities. Quantiles are empirical descriptions, not confidence intervals.

## Twelve-month groups versus 1.1x benchmark

| Start year | N | Wins | Median pp |
|---|---:|---:|---:|
|2022 partial|6|0|-17.676423|
|2023|245|17|-2.936732|
|2024|247|46|-9.797212|
|2025 through Nov 20|219|219|9.940550|

| Realized 1x hedge return | N | Wins | Median pp |
|---|---:|---:|---:|
|Negative|228|89|-1.503024|
|0 to <25%|157|116|8.351382|
|>=25%|332|77|-10.794800|

| Realized 1x annualized volatility | N | Wins | Median pp |
|---|---:|---:|---:|
|Below 51.4048%|239|170|7.692208|
|51.4048% to <64.0930%|239|70|-2.230020|
|>=64.0930%|239|42|-9.797212|

The groups are not independent; volatility, market return, time period and path are confounded. No causal effect of option premium or volatility inferred. In particular negative one-year return is not sufficient to make YTSL outperform; the earlier daily downside beta asymmetry remains relevant.

## Month-end sensitivity

| Months | N | CAD wins | 1x wins | 1.1x wins | 1.1x median pp |
|---:|---:|---:|---:|---:|---:|
|3|44|15|21|22|0.019237|
|6|41|14|14|19|-0.221807|
|12|35|13|13|14|-2.375325|
|24|23|2|10|8|-3.563874|
|36|11|0|2|5|-3.237228|

Monthly anchors give directionally similar results, but still overlap. No independent statistical significance claimed.

## Maximum drawdown episode (shared observation calendar)

| Series | Maximum DD | Peak | Trough | First recovery of that peak | Peak-to-recovery or censoring days |
|---|---:|---|---|---|---:|
|YTSL|-58.311614%|2024-12-17|2025-03-10|2025-11-03|321|
|1x hedge|-54.202924%|2024-12-17|2025-04-08|Not recovered by end|703 (right censored)|
|1.1x hedge|-58.093921%|2024-12-17|2025-04-08|Not recovered by end|703 (right censored)|

YTSL recovered its peak earlier in this episode despite its deeper maximum drawdown versus 1x; it is not a guarantee of faster recovery in future. Recovery of this historical peak is not necessarily recovery of the most recent peak.

## Same end date, different starting close

| Start | YTSL | 1x hedge | 1.1x hedge |
|---|---:|---:|---:|
|2022-12-30|151.0161%|159.8955%|161.8852%|
|2023-12-29|32.2633%|31.2133%|26.1835%|
|2024-12-31|-9.2042%|-18.0277%|-22.7458%|
|2025-12-31|-22.2860%|-24.5840%|-27.6980%|

All end on 2026-11-20. These comparisons show why the Phase 2E reversal is not attributable solely to risk calibration. They do not prove a permanent structural change in YTSL.

## Evidence gate for further work

The original 44.13 pp gap is not a measure of covered-call drag. FX conversion is identified arithmetically; synthetic hedge, financing, and leverage scenarios are counterfactuals, not realized P&L. The historical risk asymmetry and horizon sensitivity are strong descriptive findings, but covered-call contribution is not identified. Do not add more curve fitting to manufacture an attribution. Next obtain independently validated CDR price/ratio/forward series and historical YTSL financial statements, holdings and actual option exposures/realized/unrealized option results, debt and FX hedge disclosures, and verify individual distribution events. If data granularity permits only accounting-period attribution, report that limitation rather than reconstruct daily trades. Keep website unchanged until evidence is reviewed.
