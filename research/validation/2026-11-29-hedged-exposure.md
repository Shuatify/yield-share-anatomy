# Phase 2D — Hedged exposure and leverage (2026-11-29)

## Scope and evidence

Input commit: https://github.com/Shuatify/yield-share-anatomy/tree/abeb202d1274c3ea79f35d530dcc7b61f14e63ef. Git blob IDs in input order: TSLA `19de8e23253654880dec7f76e5fd7ade53d2135b`, BoC FX `62ee28b45a1ad74a771769e4c15dac4e9e339b89`, NAV `a1abcbefa0c0446476723f0b9ac5bb2ddfd0a0d1`, cash `8b807a5c06cd5d9d450ebebc7a750964be719853`. Policy proxy inputs are identical to Phase 2C. The 47 cash distribution records remain provisional. No CDR series is assumed or used. No actual option holdings or financing records are available.

Full frozen inputs read through GitHub connector; independently computed in JavaScript. Python module implements equivalent formulas; 3 synthetic tests passed, one real-snapshot regression skipped because the full repo could not be mounted or cloned. No remote or website changes. The module includes existing Phase 2A/2C dependencies unchanged for convenience.

## Method

Window 2022-12-21 to 2026-11-20. Form NAV DRIP on its complete NAV calendar and hedge/leveraged wealth on all 983 US observations before intersecting 963 common observations; use 962 consecutive common intervals and 46 complete calendar-month returns. Four-day maximum FX age on US calendar. BoC reference rates not synchronized executable closing FX. Hedge formula and rate proxy as in Phase 2C; 60 bp spread is an assumption, not measured CDR/YTSL expense. Daily rebalanced leverage L: `1 + L*(H-1) - (L-1)*(CA_policy_rate+0.01)*ACT/365.25`; zero funding scenario omits last term. Assumes CAD financing and hedge on all equity exposure. Not actual YTSL. Drawdown sampled at common dates; annualized volatility is sample standard deviation of common-interval log returns times sqrt(252), approximate because intervals vary. OLS with intercept, conditional on benchmark sign. Capture = ratio of conditional arithmetic means (not geometric institutional capture definition). Volatility regime defined by prior 20 common intervals' sample standard deviation split at full-sample median (descriptive only, not a tradable signal).

## Results

| Benchmark | Beta | Up | Down | R2 |
|---|---:|---:|---:|---:|
| CAD | 1.084061 | 1.027610 | 1.157911 | .979430 |
| USD | 1.079048 | 1.026873 | 1.154661 | .986426 |
| zero carry | 1.078851 | 1.027413 | 1.152979 | .986494 |
| policy proxy | 1.078883 | 1.027463 | 1.152944 | .986483 |
| proxy 60bp | 1.078912 | 1.027658 | 1.153026 | .986485 |

Proxy 60bp up capture 107.644%, down capture 108.015%; monthly up 104.801%, down 106.921%. YTSL wins 581/962 shared intervals and 27/46 complete months against proxy. 63-interval rolling beta min .969758, max 1.181307, last 1.093562. Down-minus-up beta .125368; one calendar-day subset 746 intervals .120508. Yearly difference 2023 .144918, 2024 .146607, 2025 .069198, 2026 partial .109420. Noncircular moving-block bootstrap, paired observations, 2000 replicates per block, deterministic LCG seed 20261129, nearest-rank quantiles: block 5 [.062509,.179611], 20 [.058326,.174914], 63 [.067263,.154018]; none nonpositive in each run. Conditional historical evidence, not a guarantee or causal attribution.

| Leverage | Zero funding total return % | Funded total return % | Funded common-date drawdown % | Funded approximate vol % |
|---|---:|---:|---:|---:|
| 1 | 132.575459 | 132.575459 | -54.202924 | 58.430725 |
| 1.1 | 135.537602 | 131.330468 | -58.093921 | 64.272688 |
| 1.2 | 135.435150 | 127.098965 | -61.722587 | 70.119937 |
| 1.25 | 134.228892 | 123.907805 | -63.441983 | 73.045955 |
| YTSL | n/a | 120.411395 | -58.311614 | 63.823408 |

Annual anchor returns (2022 and 2026 partial):

| Year | Hedge | Funded 1.25x | YTSL |
|---|---:|---:|---:|
|2022|-10.511947|-13.427546|-12.192325|
|2023|98.070962|121.399019|89.785097|
|2024|60.070439|67.160928|45.671142|
|2025|8.693448|3.366751|16.833266|
|2026|-24.583996|-32.391987|-22.285972|

Exact log gap YTSL minus hedge: sum simple return differences +.069217286869; exact curvature difference -.122936236785; sum log differences -.053718949916. Second-order curvature approximation -.118542902553. This is an accounting identity on observed returns, not actual option attribution. YTSL's arithmetic advantage is more than offset by compounding curvature. Funded leverage counterfactual end wealth closeness does not identify strategy P&L, and its risk is materially higher than YTSL. Historical returns do not establish whether covered calls net added value. Next phase: compare matched volatility/exposure and seek actual time-varying equity/option/hedge/borrowing records; reconcile issuer distribution history and verify CDR price/ratio/forward data. Avoid overfitting any leverage to observed end wealth.

## Reproduction

Copy new files into repo; dependencies from prior packages are included, compare rather than overwrite modified versions. `uv run --locked python -m yield_share_anatomy.hedged_exposure` and `uv run --locked pytest -q`. Outputs `outputs/hedged_exposure/` are derived. Real-data pytest is not optional for merge readiness. Original snapshots and baselines must remain unchanged.
