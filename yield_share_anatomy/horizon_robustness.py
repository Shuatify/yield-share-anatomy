"""Phase 2F: overlapping calendar-horizon returns and drawdown episodes.
Descriptive, not independent trials or evidence of option P&L attribution.
"""
from __future__ import annotations
import argparse, calendar, hashlib, json, math, statistics as st
from bisect import bisect_right
from datetime import date
from pathlib import Path
from .currency_attribution import read_values, make_nav_index, write_csv, SNAPSHOT, EVENTS
from .synthetic_hedge import run as hedge_run, asof, read_rows, series, RATES, START, END
from .hedged_exposure import lever_factor
from .risk_matched import PINNED_COMMIT

HORIZONS=(3,6,12,24,36)
BENCHMARKS=('cad','h','l','retro')
RETRO_LEVERAGE=1.092312350302052 # from Phase 2E; descriptive, not OOS

def add_months(d,m):
    y,mo=divmod(d.year*12+d.month-1+m,12)
    return date(y,mo+1,min(d.day,calendar.monthrange(y,mo+1)[1]))

def quantile(a,p):
    b=sorted(a)
    if not b or not 0<=p<=1: raise ValueError('Invalid quantile')
    i=(len(b)-1)*p;lo=math.floor(i);hi=math.ceil(i)
    return b[lo]+(b[hi]-b[lo])*(i-lo)

def build(stock,fx,nav,cash,ca,us):
    ni=make_nav_index(nav,cash); out=[];prev=None;l=retro=1.;n=0
    for r in hedge_run(stock,fx,ca,us):
        d=date.fromisoformat(r['date']);h=r['proxy_60bp'];n+=1
        if prev is not None:
            dt=(d-prev[0]).days/365.25; funding=asof(ca,prev[0])[0]+.01
            g=h/prev[1];l*=lever_factor(g,1.1,funding,dt);retro*=lever_factor(g,RETRO_LEVERAGE,funding,dt)
        if d in ni:out.append(dict(date=d,y=ni[d],h=h,l=l,retro=retro,cad=r['cad']))
        prev=d,h
    return out,n

def window(rows,i,j,target,months):
    a,b=rows[i],rows[j];v=[math.log(rows[k]['h']/rows[k-1]['h']) for k in range(i+1,j+1)]
    if len(v)<2:raise ValueError('Insufficient observations')
    return dict(months=months,start=a['date'],target=target,end=b['date'],n_intervals=j-i,
                **{k:b[k]/a[k]-1 for k in ('y',*BENCHMARKS)},vol=st.stdev(v)*math.sqrt(252))

def windows(rows,months,max_gap=7):
    dates=[r['date'] for r in rows]
    if months<=0 or dates!=sorted(set(dates)):raise ValueError('Invalid horizon or calendar')
    out=[]
    for i,d in enumerate(dates):
        target=add_months(d,months)
        if target>dates[-1]:break
        j=bisect_right(dates,target)-1
        if j<=i or (target-dates[j]).days>max_gap:raise ValueError('Missing or stale end anchor')
        out.append(window(rows,i,j,target,months))
    return out

def month_windows(rows,months):
    # Last snapshot month is incomplete; December 2022 end is an anchor.
    ends={}
    for i,r in enumerate(rows):ends[(r['date'].year,r['date'].month)]=i
    keys=list(ends)
    for a,b in zip(keys,keys[1:]):
        if b[0]*12+b[1]-a[0]*12-a[1]!=1:raise ValueError('Missing month')
    ix=list(ends.values())[:-1]
    return [window(rows,ix[i],ix[i+months],date(keys[i+months][0],keys[i+months][1],calendar.monthrange(*keys[i+months])[1]),months) for i in range(len(ix)-months)]

def stats(a,k):
    if not a:return None
    g=[100*(r['y']-r[k]) for r in a];rel=[100*((1+r['y'])/(1+r[k])-1) for r in a]
    return dict(n=len(a),wins=sum(v>1e-9 for v in g),ties=sum(abs(v)<=1e-9 for v in g),
                median_pp=quantile(g,.5),p10_pp=quantile(g,.1),p90_pp=quantile(g,.9),
                median_relative=quantile(rel,.5),min_pp=min(g),max_pp=max(g))

def drawdown(rows,k):
    peak=record_peak=trough=rows[0];dd=0.
    for r in rows:
        if r[k]>peak[k]:peak=r
        v=r[k]/peak[k]-1
        if v<dd:dd=v;record_peak=peak;trough=r
    recovery=next((r for r in rows if r['date']>trough['date'] and r[k]>=record_peak[k]),None)
    return dict(dd=dd,peak=record_peak['date'],trough=trough['date'],recovery=recovery['date'] if recovery else None,
                underwater_days=((recovery or rows[-1])['date']-record_peak['date']).days,censored=recovery is None)

def run(snapshot=SNAPSHOT,events=EVENTS,rates=RATES,out=Path('outputs/horizon_robustness')):
    status=json.loads((snapshot/'fetch_status.json').read_text())
    if status.get('status')!='ok' or status.get('data_type')=='SYNTHETIC_TEST_FIXTURE':raise ValueError('Real frozen snapshot required')
    files=[snapshot/'tsla_yahoo_daily.csv',snapshot/'usdcad_boc_daily.csv',snapshot/'ytsl_purpose_daily.csv',events,rates]
    stock,fx,nav,cash=(read_values(files[0],'date','adj_close_usd'),read_values(files[1],'date','usd_cad'),read_values(files[2],'date','nav'),read_values(files[3],'ex_date','amount_cad',cash=True))
    rr=read_rows(rates);ca={d:v/100 for d,v in series((r for r in rr if r['country']=='CA'),'rate_pct').items()};us={d:v/100 for d,v in series((r for r in rr if r['country']=='US'),'rate_pct').items()}
    rows,n=build(stock,fx,nav,cash,ca,us)
    if (rows[0]['date'],rows[-1]['date'],n,len(rows))!=(START,END,983,963):raise ValueError('Unexpected baseline')
    out.mkdir(parents=True,exist_ok=True)
    report=dict(status='descriptive_counterfactual_provisional_cash_and_policy_proxy',expected_source_commit=PINNED_COMMIT,input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},full_observations=n,shared_observations=len(rows),horizons={},month_anchors={},groups={},start_year={},drawdowns={},oos={})
    for m in HORIZONS:
        a=windows(rows,m);b=month_windows(rows,m)
        write_csv(out/f'windows_{m}m.csv',a);write_csv(out/f'month_anchors_{m}m.csv',b)
        report['horizons'][m]=dict(first=a[0]['start'],last=a[-1]['start'],stats={k:stats(a,k) for k in BENCHMARKS})
        report['month_anchors'][m]={k:stats(b,k) for k in BENCHMARKS}
        report['groups'][m]={key:stats([r for r in a if f(r)],'l') for key,f in [('down',lambda r:r['h']<0),('0_to_25',lambda r:0<=r['h']<.25),('25_plus',lambda r:r['h']>=.25)]}
        if m==12:
            lo=quantile([r['vol'] for r in a],1/3);hi=quantile([r['vol'] for r in a],2/3)
            report['vol_groups']=dict(lo=lo,hi=hi,stats=[stats([r for r in a if f(r)],'l') for f in (lambda r:r['vol']<lo,lambda r:lo<=r['vol']<hi,lambda r:r['vol']>=hi)])
            report['start_year']={y:stats([r for r in a if r['start'].year==y],'l') for y in sorted({r['start'].year for r in a})}
    report['drawdowns']={k:drawdown(rows,k) for k in ('h','l','y')}
    annual={r['date'].year:r for r in rows};b=rows[-1]
    report['oos']={str(a['date']):{k:b[k]/a[k]-1 for k in ('y','h','l')} for a in list(annual.values())[:-1]}
    (out/'summary.json').write_text(json.dumps(report,indent=2,default=str)+'\n')
    return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,default=SNAPSHOT);p.add_argument('--events',type=Path,default=EVENTS);p.add_argument('--rates',type=Path,default=RATES);p.add_argument('--out',type=Path,default=Path('outputs/horizon_robustness'));a=p.parse_args();print(json.dumps(run(a.snapshot,a.events,a.rates,a.out),indent=2,default=str))
if __name__=='__main__':main()
