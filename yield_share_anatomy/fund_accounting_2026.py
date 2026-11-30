"""Additive FY2026 interim reconciliation. Does not alter prior inputs."""
import csv,json,hashlib
from pathlib import Path
from .fund_accounting import DEFAULT_DATA,read_csv,convert,reconcile,check_equal

def run(data=DEFAULT_DATA,out=Path('outputs/fund_accounting_2026')):
    r=convert(read_csv(data/'ytsl_fy2026h1.csv')[0]); dividend=int(r.pop('dividend_income'))
    # Adapt to old schema without mislabeling dividend income in exported results.
    p=reconcile({**r,'interest_income':r['interest_income']+dividend})
    p['interest_income']-=dividend;p['dividend_income']=dividend
    prior=next(convert(x) for x in read_csv(data/'ytsl_statement_inputs.csv') if x['period']=='FY2025H1')
    comp=convert(read_csv(data/'ytsl_fy2025h1_comparative_2026.csv')[0])
    for k,v in comp.items():check_equal('FY2025H1 comparative '+k,prior[k],v)
    old=[reconcile(convert(x)) for x in read_csv(data/'ytsl_statement_inputs.csv') if x['period'] in ('FY2023','FY2024','FY2025')]
    check_equal('period continuity',old[-1]['closing_nav'],p['opening_nav'])
    q={k:float(v) if k=='loan_rate_as_printed_pct' else int(v) for k,v in read_csv(data/'ytsl_2026-04-30_position_cash.csv')[0].items()}
    c=read_csv(data/'ytsl_2026-04-30_calls.csv');f=read_csv(data/'ytsl_2026-04-30_forwards.csv')
    ct=sum(int(x['contracts']) for x in c);prem=sum(int(x['premium_cad']) for x in c);liab=sum(int(x['liability_fair_value_cad']) for x in c)
    check_equal('calls premium',prem,5353728);check_equal('calls liability',liab,q['option_liability']);check_equal('forward gross asset',sum(max(0,int(x['unrealized_pnl_cad'])) for x in f),q['forward_asset']);check_equal('forward gross liability',sum(max(0,-int(x['unrealized_pnl_cad'])) for x in f),q['forward_liability'])
    check_equal('balance sheet',sum(q[k] for k in ('stock_fair_value','cash','receivable','forward_asset'))-sum(q[k] for k in ('loan','forward_liability','option_liability','management_payable','irc_payable','other_payable','distributions_payable')),q['nav'])
    check_equal('unit transactions',q['issuance']-q['redemptions']+q['reinvestments'],p['net_unit_transactions']);check_equal('cash flow',q['opening_cash']+q['operating_cash']+q['financing_cash']+q['fx_cash_adjustment'],q['cash']);check_equal('currency exposure',q['unhedged_currency_exposure']+q['forward_currency_exposure'],q['net_currency_exposure'])
    forward_change_residual=q['forward_asset']-q['forward_liability']-(-1897555)-r['forward_unrealized_change']
    check_equal('known reported forward change discrepancy',forward_change_residual,2)
    keys=('stock_pnl','options_pnl','forward_pnl','other_fx_pnl','interest_income','dividend_income','financing_expense','management_fees','transaction_costs','other_net_expenses','operations','distributions','net_unit_transactions')
    totals={k:sum(x.get(k,0) for x in old+[p]) for k in keys};check_equal('cumulative pnl',sum(totals[k] for k in keys[:10]),totals['operations']);check_equal('cumulative nav',old[0]['opening_nav']+totals['operations']+totals['net_unit_transactions']-totals['distributions'],q['nav'])
    summary={'comparative_fields_verified':len(comp),'coverage_end':'2026-04-30','forward_unrealized_change_residual_cad':forward_change_residual,'period':p,'cumulative':totals,'position':{'contracts':ct,'nominal_coverage':ct*100/q['shares'],'premium':prem,'liability':liab,'equity_to_nav':q['stock_fair_value']/q['nav'],'loan_to_nav':q['loan']/q['nav'],'net_fx_to_nav':q['net_currency_exposure']/q['nav'],'option_expiries':{d:sum(int(x['contracts']) for x in c if x['expiry']==d) for d in sorted(set(x['expiry'] for x in c))}},'distribution_bridge':{'gross':p['distributions'],'reinvestment':q['reinvestments'],'net_declared':p['distributions']-q['reinvestments'],'cash_paid_reported':q['cash_distributions_paid_net'],'naive_accrual_to_cash_residual':p['distributions']-q['reinvestments']+q['opening_distributions_payable']-q['distributions_payable']-q['cash_distributions_paid_net']},'input_hashes':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in sorted(data.glob('*.csv'))}}
    out.mkdir(parents=True,exist_ok=True);(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary
if __name__=='__main__':print(json.dumps(run(),indent=2))
