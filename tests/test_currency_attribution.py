from datetime import date
import math
from pathlib import Path
import pytest
from yield_share_anatomy.currency_attribution import align, bridge, make_nav_index, periods, run

D=lambda s:date.fromisoformat(s)

def test_drip_on_native_calendar():
    a,b,c=map(D,['2022-12-21','2022-12-22','2022-12-23'])
    idx=make_nav_index({a:10,b:9,c:10},{b:1})
    assert idx[b]==1 and idx[c]==pytest.approx(10/9)
    with pytest.raises(ValueError):make_nav_index({a:10,c:10},{b:1})

def test_alignment_and_exact_attribution():
    a,b,c=map(D,['2022-12-21','2022-12-22','2022-12-23'])
    r=align({a:100,c:120},{a:1.2,b:1.32},{a:1,c:1.1},a,c)
    assert r[-1]['fx_date']==b and r[-1]['fx_age_days']==1
    q=bridge(*r)
    assert q['usd_pct']==pytest.approx(20)
    assert q['fx_pct']==pytest.approx(10)
    assert q['interaction_pp']==pytest.approx(2)
    assert q['currency_conversion_pp']==pytest.approx(12)
    assert q['cad_pct']==pytest.approx(32)
    assert q['log_cad_ytsl_gap']==pytest.approx(q['log_fx']+q['log_usd_ytsl_gap'])
    with pytest.raises(ValueError):align({a:100,c:120},{a:1.2,b:1.32},{a:1,c:1.1},a,c,max_fx_age=0)
    with pytest.raises(ValueError):align({a:100,c:120},{b:1.32},{a:1,c:1.1},a,c)
    with pytest.raises(ValueError):align({a:100,c:120},{a:1.2,b:1.32},{a:1,c:1.1},a,b)

@pytest.mark.skipif(not Path('data/snapshots/2026-11-20/tsla_yahoo_daily.csv').exists(),reason='Frozen repository snapshot required')
def test_frozen_real_snapshot(tmp_path):
    r=run(out=tmp_path)
    assert r['common_days']==963
    assert r['nav_observations']==985
    assert r['cash_events']==47
    assert r['monthly_count']==46 and r['rolling_count']==35
    assert r['max_fx_age_days']==3
    for k,v in {'usd_pct':151.37747249602586,'cad_pct':164.54468803302754,'ytsl_pct':120.41139492221933,'currency_conversion_pp':13.167215537001686}.items():
        assert r['baseline'][k]==pytest.approx(v,abs=1e-8)
