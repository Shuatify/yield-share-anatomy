from yield_share_anatomy.cdr_monthly_probe import run
import pytest

def test_exploratory_fixture():
    r=run()
    assert r['status']=='exploratory_unverified_cdr_month_labels'
    assert r['monthly_count']==46
    assert r['ytsl_beats_cdr_months']==27
    assert r['cdr_beats_usd_months']==5
    assert r['full']['cdr_reported_price']==pytest.approx(195.20547945205476)
    assert r['full']['nav_index']==pytest.approx(193.0801,abs=0.0001)
