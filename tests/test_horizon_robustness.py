from datetime import date,timedelta
from pathlib import Path
import pytest
from yield_share_anatomy.horizon_robustness import add_months, windows, stats, drawdown, run

def fixture():
    a=date(2024,1,1);out=[]
    for i in range(400):
        d=a+timedelta(days=i)
        if d.weekday()>=5:continue
        out.append(dict(date=d,y=1.002**i,h=1.001**i,l=1.0011**i,retro=1.00109**i,cad=1.0012**i))
    return out

def test_month_clamping():
    assert add_months(date(2024,1,31),1)==date(2024,2,29)
    assert add_months(date(2024,2,29),12)==date(2025,2,28)

def test_no_future_and_no_partial():
    rows=fixture();a=windows(rows,3)
    assert all(r['end']<=r['target']<=rows[-1]['date'] for r in a)
    assert all((r['target']-r['end']).days<=7 for r in a)
    assert add_months(a[-1]['start'],3)<=rows[-1]['date']
    i=next(i for i,r in enumerate(rows) if r['date']==a[-1]['start'])
    assert add_months(rows[i+1]['date'],3)>rows[-1]['date']
    assert stats(a,'l')['wins']==len(a)

def test_drawdown_recovery_and_censoring():
    rows=[dict(date=date(2024,1,1)+timedelta(days=i),y=v) for i,v in enumerate([1,2,1,1.5,2,1.9])]
    d=drawdown(rows,'y');assert d['dd']==-.5 and d['underwater_days']==3 and not d['censored']
    d=drawdown(rows[:4],'y');assert d['recovery'] is None and d['censored'] and d['underwater_days']==2

def test_gap_quantiles_and_ties():
    a=[dict(y=x,h=0.) for x in [-.1,0.,.1]];s=stats(a,'h')
    assert s['wins']==1 and s['ties']==1 and s['median_pp']==0
    assert s['p10_pp']==pytest.approx(-8) and s['p90_pp']==pytest.approx(8)

@pytest.mark.skipif(not Path('data/snapshots/2026-11-20/fetch_status.json').exists(),reason='Requires original frozen snapshot')
def test_real_snapshot(tmp_path):
    r=run(out=tmp_path)
    for m,n,w in [(3,899,496),(6,838,418),(12,717,282),(24,472,169),(36,225,112)]:
        assert r['horizons'][m]['stats']['l']['n']==n
        assert r['horizons'][m]['stats']['l']['wins']==w
    assert r['horizons'][36]['stats']['cad']['wins']==0
    assert r['start_year'][2025]['wins']==219
    assert r['horizons'][12]['stats']['l']['median_pp']==pytest.approx(-2.3261992628,abs=1e-7)
    assert r['drawdowns']['y']['recovery']==date(2025,11,3)
    assert r['drawdowns']['l']['recovery'] is None
