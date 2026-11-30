"""Reproduce the consolidated study offline; no new data or causal attribution."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from . import (currency_attribution as currency, three_way, synthetic_hedge as hedge,
               hedged_exposure as exposure, risk_matched as risk,
               horizon_robustness as horizon, fund_accounting as accounting,
               fund_accounting_2026 as interim)

PINNED = {
    'data/snapshots/2026-11-20/tsla_yahoo_daily.csv': '925076d6d488413b3c8246d206654d719186f3c73bd2bd5007ede1f9acd7c48b',
    'data/snapshots/2026-11-20/usdcad_boc_daily.csv': 'ffaca3a83de376bf4b47cc32a5b73015b1a1767933903c0f12a0ab8a119f0fbf',
    'data/snapshots/2026-11-20/ytsl_purpose_daily.csv': 'a0a6c90c3d804c354bc53ef384630f8b0abff6d5fdb5d318cb75ca65ea6e76f7',
    'data/events/ytsl_cash_distributions.csv': '7142c89fa4e15efeef67b87d6d11e32a914863caee47b2b72dfa2422d226108e',
    'data/events/ytsl_notional_events.csv': '8f7e748c15a03a5bd8b272afef251f0cf6be13d505dde039faca0eb71783f01e',
    'data/snapshots/2026-11-20-cdr-yahoo/tsla_cdr_yahoo_daily.csv': '03b06d6239297c87cbf0f08d09f75fff02c751ebfcb0c17cfd7873b1ddccfb3e',
    'data/reference/policy_rate_proxy_2026-11-20.csv': 'a3c5d846e8c5a754c9d486dd1f7fc03a2eea58f769d551fadfc9b73c6eda24af',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify_frozen_inputs(root=Path('.')):
    actual = {p: hashlib.sha256((root / p).read_bytes()).hexdigest() for p in PINNED}
    require(actual == PINNED, 'Frozen input SHA-256 mismatch')
    return actual


def check_close(a, b, label, tol=1e-9):
    require(math.isclose(float(a), float(b), rel_tol=0, abs_tol=tol), f'{label}: {a} != {b}')


def reconcile_paths(currency_rows, three_rows, hedge_rows):
    """Check independently computed daily paths, not just terminal returns."""
    dates = [r['date'] for r in currency_rows]
    require(len(dates) == 963 and len(set(dates)) == len(dates), 'Shared calendar mismatch')
    require(dates == [r['date'] for r in three_rows] == [r['date'] for r in hedge_rows], 'Shared dates disagree')
    result = []
    for a, b, h in zip(currency_rows, three_rows, hedge_rows):
        for c, d, label in [(a['cad_wealth'], float(b['tsla_cad_wealth'])/100, 'CAD'),
                            (a['nav_wealth'], float(b['ytsl_nav_drip_wealth'])/100, 'NAV'),
                            (a['cad_wealth'], h['cad'], 'hedge CAD'),
                            (a['nav_wealth'], h['ytsl'], 'hedge NAV'),
                            (a['usd_wealth'], h['usd'], 'USD'),
                            (a['cad_wealth'], float(a['usd_wealth'])*float(a['fx_wealth']), 'currency identity')]:
            check_close(c, d, f"{a['date']} {label}")
        result.append({'date': a['date'], 'tsla_usd_wealth': a['usd_wealth'],
                       'tsla_cad_wealth': a['cad_wealth'], 'ytsl_nav_drip_wealth': a['nav_wealth'],
                       'cdr_candidate_wealth': float(b['tsla_cdr_wealth'])/100,
                       'illustrative_hedge_60bp_wealth': h['proxy_60bp'],
                       'illustrative_hedge_1_1x_funded_wealth': h['funded_1.1']})
    return result


def run(out=Path('outputs/final_audit')):
    hashes = verify_frozen_inputs()
    s, e = currency.SNAPSHOT, currency.EVENTS
    c = currency.run(out=out/'currency')
    t = three_way.run(three_way.CDR_FILE, s/'ytsl_purpose_daily.csv', e,
                      s/'tsla_yahoo_daily.csv', s/'usdcad_boc_daily.csv', out/'three_way')
    h = exposure.run(out=out/'hedged_exposure')
    r = risk.run(out=out/'risk_matched')
    z = horizon.run(out=out/'horizon')
    a = accounting.run(out=out/'accounting', snapshot=s, events=e)
    i = interim.run(out=out/'accounting_2026')
    paths = reconcile_paths(hedge.read_rows(out/'currency/daily.csv'),
                            hedge.read_rows(out/'three_way/three_way_daily.csv'),
                            hedge.read_rows(out/'hedged_exposure/shared_wealth.csv'))
    currency.write_csv(out/'wealth_daily.csv', paths)
    b = c['baseline']; totals = t['total_return_pct']
    check_close(totals['TSLA CDR (CAD hedged)'], 129.9230722280649, 'CDR candidate return', 1e-7)
    check_close(b['cad_pct'] - b['usd_pct'], b['currency_conversion_pp'], 'FX contribution')
    check_close(t['gap_pp']['YTSL_minus_TSLA_unhedged'], t['gap_pp']['YTSL_minus_TSLA_CDR'] + t['gap_pp']['TSLA_CDR_minus_TSLA_unhedged'], 'observed gap bridge')
    check_close(h['log_bridge']['log'], math.log(float(paths[-1]['ytsl_nav_drip_wealth'])/float(paths[-1]['illustrative_hedge_60bp_wealth'])), 'log wealth bridge')
    cash = {x['ex_date']: x for x in accounting.read_csv(e)}
    verified = accounting.read_csv(accounting.DEFAULT_DATA/'ytsl_fy2026h1_cash_crosscheck.csv')
    require(len(verified)==6 and len({x['ex_date'] for x in verified})==6, 'Unexpected H1 distribution count')
    for v in verified:
        f = cash[v['ex_date']]
        require(all(v[k] == f[k] for k in ('pay_date','kind')) and float(v['amount_cad'])==float(f['amount_cad']), 'Issuer cash event mismatch')
    m = {x['metric']: float(x['value']) for x in accounting.read_csv(accounting.DEFAULT_DATA/'ytsl_2026-04-30_mrfp.csv')}
    check_close(sum(float(v['amount_cad']) for v in verified), m['monthly_distributions_total_per_unit'], 'H1 cash total')
    anchors = {x['date']: x for x in accounting.read_csv(accounting.DEFAULT_DATA/'fiscal_return_anchors.csv')}
    actual_h1 = 100*(float(anchors['2026-04-30']['nav_drip_index'])/float(anchors['2025-10-31']['nav_drip_index'])-1)
    check_close(round(actual_h1,1), m['issuer_total_return'], 'MRFP H1 rounded return')
    check_close(anchors['2026-04-30']['nav_cad'], m['end_nav_per_unit'], 'MRFP NAV')
    require(abs(i['period']['closing_nav']-m['net_assets_end']) <= 500, 'MRFP rounded assets')
    require(verify_frozen_inputs()==hashes, 'Inputs modified during audit')
    result = {'status':'arithmetic_and_regression_reconciled_not_source_certified',
              'input_sha256':hashes,'market_window':[paths[0]['date'],paths[-1]['date']],
              'shared_closes':len(paths),'wealth_base':1,'three_way':t,'currency':b,
              'hedge_metrics':h['metrics'],'hedged_beta':h['daily']['proxy_60bp'],
              'asymmetry_bootstrap':h['bootstrap'],'log_bridge':h['log_bridge'],
              'risk_matched':r,'horizons':z['horizons'],'accounting_coverage_end':i['coverage_end'],
              'accounting_totals_cad':i['cumulative'],'accounting_interim':i['period'],
              'issuer_crosscheck':{'h1_return_pct':actual_h1,'issuer_return_pct_rounded':m['issuer_total_return'],'cash_events_matched':len(verified)},
              'limitations':['Provisional legacy CDR vendor backfill and assumed no cash flows.', 'Provisional distribution seed outside documented issuer checks.', 'Synthetic hedge and funding proxies; no actual daily option positions or realized strategy attribution.', 'Fiscal accounting ends 2026-04-30; not a per-investor time-weighted return.']}
    (out/'summary.json').write_text(json.dumps(result,indent=2,default=str)+'\n',encoding='utf-8')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,default=Path('outputs/final_audit'))
    a=p.parse_args(); result=run(a.out)
    print(json.dumps({k:result[k] for k in ('status','market_window','shared_closes','accounting_coverage_end','issuer_crosscheck')},indent=2))


if __name__=='__main__':
    main()
