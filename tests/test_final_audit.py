from pathlib import Path
import pytest
from yield_share_anatomy.final_audit import verify_frozen_inputs, reconcile_paths, PINNED


def test_frozen_inputs():
    assert verify_frozen_inputs() == PINNED


def test_reconcile_rejects_wrong_calendar():
    with pytest.raises(ValueError, match='calendar'):
        reconcile_paths([], [], [])


def test_reconcile_checks_intermediate_path():
    dates = [str(i) for i in range(963)]
    c = [dict(date=d, cad_wealth=1., nav_wealth=1., usd_wealth=1., fx_wealth=1.) for d in dates]
    t = [dict(date=d, tsla_cad_wealth=100., ytsl_nav_drip_wealth=100., tsla_cdr_wealth=100.) for d in dates]
    h = [dict(date=d, cad=1., ytsl=1., usd=1., proxy_60bp=1., **{'funded_1.1':1.}) for d in dates]
    assert len(reconcile_paths(c,t,h)) == 963
    t[400]['ytsl_nav_drip_wealth'] = 101.
    with pytest.raises(ValueError, match='400 NAV'):
        reconcile_paths(c,t,h)
