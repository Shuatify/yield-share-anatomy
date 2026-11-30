from datetime import date,timedelta
from pathlib import Path
import pytest
from yield_share_anatomy.risk_matched import simulate,fit,walk,measures,bootstrap_gap,run

def fixture():
    d=date(2023,1,1);rows=[];y=1.
    for i in range(30):
        h=1 if i==0 else [1.02,.97,1.04,.99][i%4]
        if i:y*=1+1.1*(h-1)
        rows.append(dict(date=d+timedelta(days=i),h=h,y=y,dt=1/365.25,rc=.03))
    return rows

def test_beta_match():
    r=fixture();l=fit(r,r[0]['date'],r[-1]['date'],'beta',free=True)
    assert l==pytest.approx(1.1,abs=1e-10)
    m=measures(simulate(r,r[0]['date'],r[-1]['date'],l,free=True))
    assert m['log_gap']==pytest.approx(0,abs=1e-10)

def test_nonshared_days_compound():
    r=fixture();r[2]['y']=None
    p=simulate(r,r[0]['date'],r[3]['date'],1.,free=True)
    assert len(p)==3
    assert p[-1]['w']==pytest.approx(r[1]['h']*r[2]['h']*r[3]['h'])

def test_no_future_training_and_chaining():
    r=fixture();sch=[(r[0]['date'],r[10]['date'],r[20]['date']),(r[10]['date'],r[20]['date'],r[29]['date'])]
    a,p=walk(r,sch,'beta',free=True)
    assert len(p)==20
    assert a[0]['L']==pytest.approx(1.1)
    r[15]['y']*=1.001
    b,_=walk(r,sch,'beta',free=True)
    assert b[0]['L']==a[0]['L']
    assert p[-1]['w']==pytest.approx((1+a[0]['model_return'])*(1+a[1]['model_return']))

def test_bootstrap_constant_difference():
    r=fixture();p=simulate(r,r[0]['date'],r[-1]['date'],1.1,free=True)
    b=bootstrap_gap(p,block=5,n=100)
    assert b['lo']==pytest.approx(0,abs=1e-10)
    assert b['hi']==pytest.approx(0,abs=1e-10)

@pytest.mark.skipif(not Path('data/snapshots/2026-11-20/fetch_status.json').exists(),reason='Requires frozen repo snapshot')
def test_real_snapshot(tmp_path):
    r=run(out=tmp_path)
    assert r['in_sample']['vol']['L']==pytest.approx(1.0923123503,abs=1e-8)
    assert r['in_sample']['beta']['model_return']==pytest.approx(1.3184607492,abs=1e-8)
    assert r['walk_forward']['annual_vol']['aggregate']['model_return']==pytest.approx(.2525384974,abs=1e-8)
    assert r['walk_forward']['monthly_beta']['aggregate']['model_return']==pytest.approx(.2900831841,abs=1e-8)
    assert r['walk_forward']['monthly_vol']['aggregate']['ytsl_return']==pytest.approx(.3226333217,abs=1e-8)
