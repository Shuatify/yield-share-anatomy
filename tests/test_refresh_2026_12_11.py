"""Offline regression for the December 11 provisional article dataset."""
import json
from pathlib import Path

import pandas as pd
import pytest

from yield_share_anatomy import cdr, fetch, final_audit, nav, three_way
from yield_share_anatomy.benchmark import build_tsla_fx_reference
from yield_share_anatomy.returns import read_cash_events

ROOT = Path("data/snapshots")
SNAP = ROOT / "2026-12-11"
CDR = ROOT / "2026-12-11-cdr-yahoo"
RAW = Path("data/raw/purpose/ytsl_2026-12-10.csv")
CASH = Path("data/events/ytsl_cash_distributions_2026-12-11.csv")
RESULT = Path("research/validation/2026-12-11-provisional")
END = pd.Timestamp("2026-12-11")


def test_refresh_reproduces_committed_tables():
    final_audit.verify_frozen_inputs()
    summary = json.loads((RESULT / "summary.json").read_text())
    for path, digest in summary["inputs_sha256"].items():
        assert three_way.sha256(Path(path)) == digest
    for folder in (SNAP, CDR):
        manifest = json.loads((folder / "source_manifest.json").read_text())
        for name, digest in manifest["sha256"].items():
            assert three_way.sha256(folder / name) == digest
    official = fetch.parse_purpose(RAW.read_text())
    derived = pd.read_csv(SNAP / "ytsl_purpose_daily.csv", parse_dates=["date"])
    assert len(official) == 999 and len(derived) == 1000
    pd.testing.assert_frame_equal(derived.iloc[:-1][official.columns].reset_index(drop=True),
                                  official, check_dtype=False)
    assert derived.nav_basis.iloc[:-1].eq("issuer_nav").all()
    last = derived.iloc[-1]
    assert last.date == END and last.nav_basis == "market_close_proxy"
    assert last.nav == last.price == summary["nav_proxy_cad"] == 14.52
    bars = cdr.parse_chart(json.loads((SNAP / "yahoo_YTSL_NE_raw.json").read_text()),
                           "YTSL.NE", END.date(), END.date())
    assert len(bars) == 1 and cdr.valid_quote(bars.iloc[0])
    assert round(bars.close.iloc[0], 2) == last.nav
    events = read_cash_events(CASH)
    assert len(events) == 48 and events.ex_date.isin(derived.date).all()
    assert not events.ex_date.eq(END).any()
    index = nav.compute_nav_index(nav.load_nav(SNAP / "ytsl_purpose_daily.csv"), events)
    benchmark = build_tsla_fx_reference(pd.read_csv(SNAP / "tsla_yahoo_daily.csv"),
                                        pd.read_csv(SNAP / "usdcad_boc_daily.csv"))
    daily = three_way.align_three_way(index, benchmark,
                                      three_way.load_cdr(CDR / "tsla_cdr_yahoo_daily.csv"),
                                      end=END)
    assert len(daily) == summary["shared_closes"] == 977
    annual = three_way.period_table(daily, "year")
    monthly = three_way.period_table(daily, "month")
    for frame in (annual, monthly):
        three_way.compound_table_matches_terminal(frame, daily)
    old, _, _, _ = three_way.compute(
        three_way.CDR_FILE, ROOT / "2026-11-20/ytsl_purpose_daily.csv",
        Path("data/events/ytsl_cash_distributions.csv"),
        ROOT / "2026-11-20/tsla_yahoo_daily.csv", ROOT / "2026-11-20/usdcad_boc_daily.csv")
    pd.testing.assert_frame_equal(daily.iloc[:len(old)].reset_index(drop=True), old,
                                  check_exact=False, rtol=1e-9, atol=1e-9)
    for label, col in three_way.WEALTH.items():
        assert daily[col].iloc[-1] - 100 == pytest.approx(summary["total_return_pct"][label], abs=1e-9)
    issuer = {"1M": 4.68, "3M": 17.91, "6M": -1.66, "YTD": -5.01,
              "1Y": -0.83, "3Y_annualized": 19.00, "since_inception_annualized": 25.41}
    rec = nav.reconcile(index, as_of=pd.Timestamp("2026-11-30"), official=issuer)
    assert rec.within_tolerance.all()
    for name, frame in (("three_way_daily", daily), ("three_way_annual", annual),
                        ("three_way_monthly", monthly), ("nav_reconciliation", rec)):
        from io import StringIO
        actual = pd.read_csv(StringIO(frame.to_csv(index=False, float_format="%.12f")))
        expected = pd.read_csv(RESULT / (name + ".csv"))
        pd.testing.assert_frame_equal(actual, expected, check_exact=False, rtol=1e-10, atol=1e-10)
    final_audit.verify_frozen_inputs()
