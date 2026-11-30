# FY2026 H1 disclosure supplement — YTSL

Research cut: 2026-11-30. Period 2025-11-01 to 2026-04-30.

## Source status

- [Issuer documents index](https://www.purposeinvest.com/funds/tesla-yield-shares-purpose-etf/documents) lists 2026-04-30 interim statements and MRFP.
- [Interim MRFP](https://documents.purposeinvest.com/Docs/YTSL/mrfp/en/Tesla%20%28TSLA%29%20Yield%20Shares%20Purpose%20ETF%20MRFP%202026-04-30.pdf): text retrieved, printed pp. 1–3; PDF screenshot attempts failed (cache miss). Original PDF bytes not obtained. The structured CSV is a transcription, not a raw report.
- Interim financial statements: expected English and French PDF paths inaccessible; SEDAR+ homepage returned 403, Stockwatch filing list cache miss. Do not interpret as non-filing. No actual 2026 stock, option, forward or financing dollar P&L extracted. Annual 2026 report not located as of research cut.
- [NI 81-106](https://www.bclaws.gov.bc.ca/civix/document/id/complete/statreg/50_218_2005), ss. 2.2/2.4: ordinary annual/interim filing deadlines 90/60 days after period end; absent exceptions annual FY2026 deadline 2027-01-29.

## Checks

- Per-weighted-average-unit operations: 3.23 - 6.69 - 0.18 = -3.64 CAD. Do not multiply by closing unit count or use these fields as a unit-level NAV bridge.
- Asset mix: 125.84 + 0.14 - 24.31 - 1.67 = 100.00% NAV. Option liability is fair value, not notional coverage, premium or option profit.
- MER 1.52% less MER before leverage 0.50% = 1.02 pp annualized leverage-related expense differential. MER + TER = FER 1.57%.
- Phase 3A frozen fiscal_return_anchors.csv gives H1 NAV DRIP -15.96361424%; issuer reports -16.0%, rounding agrees. NAV endpoints 26.67 and 19.07 agree. Source commit abeb202d1274c3ea79f35d530dcc7b61f14e63ef.
- Six cash events: issuer releases independently agree with all ex-dates, pay dates and amounts in pinned cash seed (blob 8b807a5c06cd5d9d450ebebc7a750964be719853). Total 3.60 CAD/unit.
- Notional: [final release](https://www.purposeinvest.com/thoughtful/purpose-investments-announces-2025-final-annual-notional-distributions-for-purpose-mutual-fund-trusts-with-december-15-2025-tax-year-end) gives 2.3180 CAD on 2025-12-30, matching frozen notional blob 1512c9ee6fbf2ad7e894b138a7ac5ba60445b62f. MRFP lists 2.3280, difference 0.0100. Do not overwrite either source; do not add the notional event to cash DRIP. Confirm with actual statements and tax factors.

## Scope and limitations

MRFP manager commentary indicates option income offset part of stock weakness. This is not quantitative option P&L. Aggregate realized/unrealized figures cannot isolate option gains. Missing full statements block actual accounting attribution and portfolio contract reconstruction. No changes to frozen snapshots, existing statement inputs, or website.
