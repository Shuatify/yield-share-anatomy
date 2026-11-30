"""Risk matching and chronological walk-forward comparisons, not option attribution.

Daily synthetic hedge/funding assumptions are inherited from Phase 2C/D.
Fit only at shared closing anchors; replay leverage on ALL US sessions before
sampling shared NAV dates. The in-sample fit is explicitly retrospective.
"""
from __future__ import annotations
import argparse, hashlib, json, math, statistics as st
from pathlib import Path
from datetime import date
from .currency_attribution import read_values, make_nav_index, write_csv, SNAPSHOT, EVENTS
from .synthetic_hedge import run as hedge_run, asof, read_rows, series, RATES, START, END
from .hedged_exposure import lever_factor

PINNED_COMMIT='abeb202d1274c3ea79f35d530dcc7b61f14e63ef'

def build(stock, fx, nav, cash, ca, us):
    ni=make_nav_index(nav,cash)
    rows=[]; prev=None
    for row in hedge_run(stock,fx,ca,us):
        d=date.fromisoformat(row['date'])
        rows.append(dict(date=d,y=ni.get(d),h=1. if prev is None else row['proxy_60bp']/prev['proxy_60bp'],dt=0. if prev is None else (d-date.fromisoformat(prev['date'])).days/365.25,rc=0. if prev is None else asof(ca,date.fromisoformat(prev['date']))[0]))
        prev=row
    return rows

def simulate(rows,start,end,leverage,spread=.01,free=False):
    if start>=end or not 0<=leverage<=1.5 or spread<0:
        raise ValueError('Invalid interval, leverage or spread')
    result=[];w=h=1.
    for r in rows:
        d=r['date']
        if not start<=d<=end:continue
        if d!=start:
            w*=lever_factor(r['h'],leverage,0. if free else r['rc']+spread,r['dt'])
            h*=r['h']
        if r['y'] is not None:result.append(dict(date=d,w=w,h=h,y=r['y']))
    if len(result)<2 or result[0]['date']!=start or result[-1]['date']!=end:
        raise ValueError('Exact shared anchors required')
    return result

def beta(x,y):
    mx,my=st.mean(x),st.mean(y)
    den=sum((v-mx)**2 for v in x)
    if den<=0:raise ValueError('Degenerate benchmark')
    return sum((a-mx)*(b-my) for a,b in zip(x,y))/den

def returns(rows,key):
    return [b[key]/a[key]-1 for a,b in zip(rows,rows[1:])]

def drawdown(rows,key):
    peak=rows[0][key];dd=0.
    for r in rows:
        peak=max(peak,r[key]);dd=min(dd,r[key]/peak-1)
    return dd

def measures(rows):
    if len(rows)<3:raise ValueError('At least two return intervals required')
    h,w,y=(returns(rows,k) for k in ('h','w','y'))
    years=(rows[-1]['date']-rows[0]['date']).days/365.25
    a,b=rows[0],rows[-1];wr=b['w']/a['w'];yr=b['y']/a['y']
    return dict(n=len(w),model_return=wr-1,ytsl_return=yr-1,model_cagr=wr**(1/years)-1,ytsl_cagr=yr**(1/years)-1,model_vol=st.stdev(map(math.log1p,w))*math.sqrt(252),ytsl_vol=st.stdev(map(math.log1p,y))*math.sqrt(252),model_beta=beta(h,w),ytsl_beta=beta(h,y),model_dd=drawdown(rows,'w'),ytsl_dd=drawdown(rows,'y'),log_gap=math.log(yr/wr),wins=sum(a>b for a,b in zip(y,w)))

def fit(rows,start,end,kind,spread=.01,free=False):
    if kind not in ('vol','beta'):raise ValueError('Unknown match target')
    def diff(l):
        m=measures(simulate(rows,start,end,l,spread,free))
        return m['model_'+kind]-m['ytsl_'+kind]
    lo,hi=0.,1.5
    # For this historical study the observed risk function is increasing over
    # the bracket. Reject material nonmonotonicity rather than hiding roots.
    check=[diff(i*hi/12) for i in range(13)]
    if check[0]>0 or check[-1]<0 or any(b<a-1e-10 for a,b in zip(check,check[1:])):
        raise ValueError('Risk match not bracketed or not monotone')
    for _ in range(42):
        mid=(lo+hi)/2
        if diff(mid)<0:lo=mid
        else:hi=mid
    return (lo+hi)/2

def schedules(rows):
    months={};years={}
    for r in rows:
        if r['y'] is not None:
            d=r['date'];months[(d.year,d.month)]=d;years[d.year]=d
    m=list(months.values());a=list(years.values())
    for x,y in zip(m,m[1:]):
        if y.year*12+y.month-(x.year*12+x.month)!=1:raise ValueError('Missing month anchor')
    # December 2022 is a training anchor only; 2026 November is partial.
    return {'annual':[(a[i],a[i+1],a[i+2]) for i in range(len(a)-2)],'monthly':[(m[i],m[i+12],m[i+13]) for i in range(len(m)-13)]}

def walk(rows,schedule,kind,spread=.01,free=False):
    combined=[];records=[];cw=ch=cy=1.
    for ts,te,ee in schedule:
        if not ts<te<ee or combined and combined[-1]['date']!=te:raise ValueError('Invalid walk-forward chronology')
        # Explicitly truncate the training input. No test observations in fit.
        train=[r for r in rows if r['date']<=te]
        L=fit(train,ts,te,kind,spread,free)
        p=simulate(rows,te,ee,L,spread,free);y0=p[0]['y']
        records.append(dict(train_start=ts,train_end=te,test_end=ee,L=L,**measures(p)))
        for r in p[1 if combined else 0:]:
            combined.append(dict(date=r['date'],w=cw*r['w'],h=ch*r['h'],y=cy*r['y']/y0))
        cw*=p[-1]['w'];ch*=p[-1]['h'];cy*=p[-1]['y']/y0
    return records,combined

def bootstrap_gap(rows,block=20,n=2000,seed=20261129):
    z=[math.log(b['y']/a['y'])-math.log(b['w']/a['w']) for a,b in zip(rows,rows[1:])]
    if not 1<=block<=len(z) or n<40:raise ValueError('Invalid bootstrap settings')
    sums=[]
    for _ in range(n):
        count=0;total=0.
        while count<len(z):
            seed=(1664525*seed+1013904223)&0xffffffff
            i=int(seed/4294967296*(len(z)-block+1));chunk=z[i:i+min(block,len(z)-count)]
            total+=sum(chunk);count+=len(chunk)
        sums.append(total)
    sums.sort()
    return dict(n=len(z),block=block,replicates=n,log_gap=sum(z),lo=sums[math.ceil(.025*n)-1],hi=sums[math.ceil(.975*n)-1],positive=sum(v>0 for v in sums))

def run(snapshot=SNAPSHOT,events=EVENTS,rates=RATES,out=Path('outputs/risk_matched')):
    status=json.loads((snapshot/'fetch_status.json').read_text())
    if status.get('status')!='ok' or status.get('data_type')=='SYNTHETIC_TEST_FIXTURE':raise ValueError('Real frozen snapshot required')
    files=[snapshot/'tsla_yahoo_daily.csv',snapshot/'usdcad_boc_daily.csv',snapshot/'ytsl_purpose_daily.csv',events,rates]
    stock,fx,nav,cash=(read_values(files[0],'date','adj_close_usd'),read_values(files[1],'date','usd_cad'),read_values(files[2],'date','nav'),read_values(files[3],'ex_date','amount_cad',cash=True))
    rr=read_rows(rates);ca={d:v/100 for d,v in series((r for r in rr if r['country']=='CA'),'rate_pct').items()};us={d:v/100 for d,v in series((r for r in rr if r['country']=='US'),'rate_pct').items()}
    rows=build(stock,fx,nav,cash,ca,us);shared=[r['date'] for r in rows if r['y'] is not None];start,end=shared[0],shared[-1];sch=schedules(rows)
    if (start,end)!=(START,END) or len(rows)!=983 or len(shared)!=963:raise ValueError('Unexpected frozen baseline')
    result=dict(status='counterfactual_provisional_cash_and_policy_proxy',expected_source_commit=PINNED_COMMIT,input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},full_observations=len(rows),shared_observations=len(shared),in_sample={},walk_forward={},funding_sensitivity={},fixed_oos={},fixed_full={},bootstrap={})
    out.mkdir(parents=True,exist_ok=True)
    for kind in ('vol','beta'):
        L=fit(rows,start,end,kind);p=simulate(rows,start,end,L);result['in_sample'][kind]=dict(L=L,**measures(p))
        if kind=='vol':result['bootstrap']['full']=bootstrap_gap(p)
        for name,schedule in sch.items():
            records,combined=walk(rows,schedule,kind);key=name+'_'+kind
            result['walk_forward'][key]=dict(periods=records,aggregate=measures(combined),L_min=min(r['L'] for r in records),L_max=max(r['L'] for r in records),L_mean=st.mean(r['L'] for r in records))
            write_csv(out/(key+'_periods.csv'),records);write_csv(out/(key+'_wealth.csv'),combined)
            if kind=='vol':result['bootstrap'][key]=bootstrap_gap(combined)
    oos=sch['annual'][0][1]
    for L in (1.,1.1,1.25):
        result['fixed_oos'][str(L)]=measures(simulate(rows,oos,end,L));result['fixed_full'][str(L)]=measures(simulate(rows,start,end,L))
    for name,spread,free in [('zero',0.,True),('policy',0.,False),('plus100',.01,False),('plus200',.02,False)]:
        L=fit(rows,start,end,'vol',spread,free);_,combined=walk(rows,sch['annual'],'vol',spread,free)
        result['funding_sensitivity'][name]=dict(full=dict(L=L,**measures(simulate(rows,start,end,L,spread,free))),annual_oos=measures(combined))
    (out/'summary.json').write_text(json.dumps(result,indent=2,default=str)+'\n')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,default=SNAPSHOT);p.add_argument('--events',type=Path,default=EVENTS);p.add_argument('--rates',type=Path,default=RATES);p.add_argument('--out',type=Path,default=Path('outputs/risk_matched'));a=p.parse_args();print(json.dumps(run(a.snapshot,a.events,a.rates,a.out),indent=2,default=str))
if __name__=='__main__':main()
