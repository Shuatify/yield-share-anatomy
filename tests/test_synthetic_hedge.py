import math
from datetime import date
import pytest
from yield_share_anatomy.synthetic_hedge import hedge_factor,run,asof

def test_hedge_identity():
    assert hedge_factor(1,1.2)==pytest.approx(1)
    assert hedge_factor(1.1,1.2)==pytest.approx(1.12)
    assert hedge_factor(1.1,1.0,.99)==pytest.approx(1.09)

def test_calendar_and_monthly_reset():
    d=[date(2024,1,30),date(2024,1,31),date(2024,2,1),date(2024,2,2)]
    stock=dict(zip(d,[100,110,120,100]));fx=dict(zip(d,[1,1.1,.9,1]))
    rows=run(stock,fx,{d[0]:.02},{d[0]:.03},d[0],d[-1])
    expected=hedge_factor(1.1,1.1)*hedge_factor(120/110,.9/1.1)*hedge_factor(100/120,1/.9)
    assert rows[-1]['zero_carry']==pytest.approx(expected)
    assert rows[-1]['monthly_zero_carry']==pytest.approx(hedge_factor(1.1,1.1)*hedge_factor(100/110,1/1.1))
    assert rows[-1]['proxy_60bp'] < rows[-1]['policy_proxy'] < rows[-1]['zero_carry']

def test_stale_and_invalid():
    with pytest.raises(ValueError):asof({date(2024,1,1):1},date(2024,1,8),5)
    with pytest.raises(ValueError):hedge_factor(.1,2)
