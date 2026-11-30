"""Phase 3A: reconcile reported fund-level CAD P&L and net-asset changes.

Standard library only. Never infer investor time-weighted return from dollar P&L.
Run from repository root: python -m yield_share_anatomy.fund_accounting
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

DEFAULT_DATA = Path('data/reference/fund_accounting')
PNL = ('interest_income','fx_realized','stock_realized','forward_realized','options_realized',
       'stock_unrealized_change','forward_unrealized_change','options_unrealized_change',
       'fx_unrealized_change','fx_cash')
FLOW = PNL + ('revenue_reported','financing_expense','management_fees','transaction_costs',
       'net_expenses_reported','operations_reported','distributions','net_unit_transactions')
STOCK = ('opening_nav','closing_nav','weighted_average_units')


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def convert(row):
    return {k: int(v) if k in FLOW+STOCK and v not in ('', None) else v for k,v in row.items()}


def check_equal(label, actual, expected):
    if actual != expected:
        raise ValueError(f'{label}: {actual} != {expected}')


def reconcile(row):
    p=row['period']
    rev=sum(row[k] for k in PNL)
    check_equal(p+' revenue',rev,row['revenue_reported'])
    check_equal(p+' operations',rev-row['net_expenses_reported'],row['operations_reported'])
    check_equal(p+' NAV',row['opening_nav']+row['operations_reported']+row['net_unit_transactions']-row['distributions'],row['closing_nav'])
    return {
        'period':p,'start':row['start'],'end':row['end'],'assurance':row['assurance'],
        'stock_pnl':row['stock_realized']+row['stock_unrealized_change'],
        'options_pnl':row['options_realized']+row['options_unrealized_change'],
        'forward_pnl':row['forward_realized']+row['forward_unrealized_change'],
        'other_fx_pnl':row['fx_realized']+row['fx_unrealized_change']+row['fx_cash'],
        'interest_income':row['interest_income'],'financing_expense':-row['financing_expense'],
        'management_fees':-row['management_fees'],'transaction_costs':-row['transaction_costs'],
        'other_net_expenses':-(row['net_expenses_reported']-row['financing_expense']-row['management_fees']-row['transaction_costs']),
        'operations':row['operations_reported'],'distributions':row['distributions'],
        'net_unit_transactions':row['net_unit_transactions'],
        'opening_nav':row['opening_nav'],'closing_nav':row['closing_nav'],
        'operations_per_weighted_average_unit': (row['operations_reported']/row['weighted_average_units'] if row.get('weighted_average_units') else None),
    }


def half2(annual, half):
    if annual['period']+'H1' != half['period'] or annual['start'] != half['start'] or half['end'] >= annual['end']:
        raise ValueError('Incompatible periods')
    check_equal('opening NAV',annual['opening_nav'],half['opening_nav'])
    return {**{k:annual[k]-half[k] for k in FLOW},'period':annual['period']+'H2',
            'start':half['end'][:5]+'05-01','end':annual['end'],'assurance':'derived_annual_less_unaudited_interim',
            'opening_nav':half['closing_nav'],'closing_nav':annual['closing_nav'],'weighted_average_units':None}


def anchor_returns(rows):
    d={r['date']: {k:float(v) for k,v in r.items() if k!='date'} for r in rows}
    def compare(a,b,label):
        x,y=d[a],d[b]
        return {'period':label,'start':a,'end':b,'ytsl_nav_drip_pct':100*(y['nav_drip_index']/x['nav_drip_index']-1),
                'tsla_usd_pct':100*(y['tsla_adj_close_usd']/x['tsla_adj_close_usd']-1),
                'tsla_cad_pct':100*(y['tsla_adj_close_usd']*y['usd_cad']/(x['tsla_adj_close_usd']*x['usd_cad'])-1)}
    periods=[('2022-12-19','2023-10-31','FY2023'),('2023-10-31','2024-10-31','FY2024'),('2024-10-31','2025-10-31','FY2025'),
             ('2023-10-31','2024-04-30','FY2024H1'),('2024-04-30','2024-10-31','FY2024H2'),
             ('2024-10-31','2025-04-30','FY2025H1'),('2025-04-30','2025-10-31','FY2025H2'),
             ('2025-10-31','2026-04-30','FY2026H1_return_only'),('2026-04-30','2026-11-20','FY2026H2_plus_partial_Nov_return_only')]
    return [compare(*p) for p in periods]


def verify_anchors(anchors,snapshot,events):
    nav=read_csv(snapshot/'ytsl_purpose_daily.csv')
    cashrows=read_csv(events)
    cash={r['ex_date']:float(r['amount_cad']) for r in cashrows}
    if len(cash)!=len(cashrows) or any(r['kind']!='cash' for r in cashrows):
        raise ValueError('Invalid cash events')
    dates={r['date'] for r in nav}
    if len(dates)!=len(nav) or not set(cash)<=dates:
        raise ValueError('Duplicate NAV or unmatched cash ex-date')
    w=1.;prev=None;idx={}
    for r in sorted(nav,key=lambda r:r['date']):
        d,v=r['date'],float(r['nav'])
        if v<=0: raise ValueError('Nonpositive NAV')
        if prev is not None:w*=(v+cash.get(d,0))/prev
        idx[d]=(v,w);prev=v
    ts={r['date']:float(r['adj_close_usd']) for r in read_csv(snapshot/'tsla_yahoo_daily.csv')}
    fx={r['date']:float(r['usd_cad']) for r in read_csv(snapshot/'usdcad_boc_daily.csv')}
    for r in anchors:
        d=r['date']; actual=(*idx[d],ts[d],fx[d])
        expected=tuple(float(r[k]) for k in ('nav_cad','nav_drip_index','tsla_adj_close_usd','usd_cad'))
        if any(abs(a-b)>1e-9 for a,b in zip(actual,expected)):
            raise ValueError(f'Anchor mismatch {d}: {actual} != {expected}')


def run(data=DEFAULT_DATA,out=Path('outputs/fund_accounting'),snapshot=None,events=None):
    rows=[convert(r) for r in read_csv(data/'ytsl_statement_inputs.csv')]
    by={r['period']:r for r in rows}
    if len(by)!=len(rows): raise ValueError('Duplicate periods')
    comp=convert(read_csv(data/'ytsl_fy2024_comparative_2025.csv')[0])
    for k in FLOW+STOCK:check_equal('FY2024 comparative '+k,by['FY2024'][k],comp[k])
    h2=[half2(by[y],by[y+'H1']) for y in ('FY2024','FY2025')]
    result=[reconcile(r) for r in rows+h2]
    annual=result[:3]
    for a,b in zip(annual,annual[1:]):check_equal('annual NAV continuity',a['closing_nav'],b['opening_nav'])
    totals={k:sum(r[k] for r in annual) for k in ('stock_pnl','options_pnl','forward_pnl','other_fx_pnl','interest_income','financing_expense','management_fees','transaction_costs','other_net_expenses','operations','distributions','net_unit_transactions')}
    check_equal('cumulative operating P&L',sum(totals[k] for k in ('stock_pnl','options_pnl','forward_pnl','other_fx_pnl','interest_income','financing_expense','management_fees','transaction_costs','other_net_expenses')),totals['operations'])
    check_equal('cumulative NAV',annual[0]['opening_nav']+totals['operations']+totals['net_unit_transactions']-totals['distributions'],annual[-1]['closing_nav'])
    calls=read_csv(data/'ytsl_2025-10-31_calls.csv')
    contracts=sum(int(r['contracts']) for r in calls);premium=sum(int(r['premium_cad']) for r in calls);liability=sum(int(r['liability_fair_value_cad']) for r in calls)
    check_equal('call premium schedule',premium,8251946);check_equal('call liability schedule',liability,6163521)
    forwards=read_csv(data/'ytsl_2025-10-31_forwards.csv')
    forward_pnl=sum(int(r['unrealized_pnl_cad']) for r in forwards);check_equal('forward fair value',forward_pnl,-1897555)
    anchors=read_csv(data/'fiscal_return_anchors.csv')
    if (snapshot is None)!=(events is None):raise ValueError('Provide both --snapshot and --events')
    if snapshot is not None:verify_anchors(anchors,snapshot,events)
    summary={'status':'arithmetic_reconciled','coverage_end':'2025-10-31','currency':'CAD','annual_totals':totals,
             'annual_options_to_distributions_ratio_not_funding_share':totals['options_pnl']/totals['distributions'],
             'position_snapshot':{'date':'2025-10-31','shares':698723,'contracts':contracts,'assumed_multiplier':100,'nominal_coverage':contracts*100/698723,
                                  'open_premium':premium,'call_liability':liability,'net_forward_fair_value':forward_pnl,'equity_to_nav':447426035/358708997,'loan_to_nav':70609612/358708997},
             'anchors_verified_against_local_snapshot':snapshot is not None,
             'source_csv_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(data.glob('*.csv'))}}
    out.mkdir(parents=True,exist_ok=True)
    for name,records in [('period_accounting.csv',result),('fiscal_returns.csv',anchor_returns(anchors))]:
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]));writer.writeheader();writer.writerows(records)
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    return summary


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--data',type=Path,default=DEFAULT_DATA);p.add_argument('--out',type=Path,default=Path('outputs/fund_accounting'));p.add_argument('--snapshot',type=Path);p.add_argument('--events',type=Path)
    a=p.parse_args();print(json.dumps(run(a.data,a.out,a.snapshot,a.events),indent=2))

if __name__=='__main__':main()
