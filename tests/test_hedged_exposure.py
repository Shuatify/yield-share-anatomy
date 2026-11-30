from datetime import date
import math
import pytest
from yield_share_anatomy.hedged_exposure import lever_factor, build, paired, ols, log_bridge, run, SNAPSHOT

def test_leverage():
    assert lever_factor(1.1,1,.08,.1)==pytest.approx(1.1)
    assert lever_factor(1.1,1.25,.08,.1)==pytest.approx(1.123)
    with pytest.raises(ValueError):lever_factor(.1,2,0,0)

def test_alignment_after_full_path():
    a,b,c=[date(2024,1,i) for i in [2,3,4]]
    full,common=build({a:100,b:110,c:100},{a:1,b:1,c:1},{a:100,c:100},{},{a:.03},{a:.03},a,c)
    assert len(full)==3 and len(common)==2
    assert common[-1]['free_1.25']==pytest.approx((1+1.25*(full[1]['proxy_60bp']-1))*(1+1.25*(full[2]['proxy_60bp']/full[1]['proxy_60bp']-1)))
    assert common[-1]['funded_1.25']<common[-1]['free_1.25']
    assert common[-1]['ytsl']==1

def test_beta_and_log():
    a=[dict(x=x,y=1.2*x+.001) for x in [-.05,-.03,-.01,.02,.03,.06]]
    assert ols(a)['beta']==pytest.approx(1.2)
    b=log_bridge(a)
    assert b['arithmetic']+b['curvature']==pytest.approx(b['log'])
    assert b['log']==pytest.approx(math.log(math.prod(1+r['y'] for r in a)/math.prod(1+r['x'] for r in a)))

@pytest.mark.skipif(not (SNAPSHOT/'fetch_status.json').exists(),reason='requires frozen repo inputs')
def test_real_snapshot(tmp_path):
    r=run(out=tmp_path)
    assert r['common_observations']==963 and r['us_observations']==983
    assert r['metrics']['ytsl']['ret']==pytest.approx(120.4113949222)
    assert r['metrics']['proxy_60bp']['ret']==pytest.approx(132.5754589414)
    assert r['metrics']['funded_1.25']['ret']==pytest.approx(123.9078051715)
    assert r['asymmetry']==pytest.approx(.1253681565556)
