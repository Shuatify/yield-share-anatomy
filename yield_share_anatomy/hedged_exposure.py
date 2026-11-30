"""Phase 2D: paired returns, leverage scenarios, and exact log-wealth bridge.

Not a reconstruction of CDR, YTSL holdings, option P&L, or realized financing.
Run from repository root. All outputs are derived; frozen inputs are read-only.
"""
from __future__ import annotations
import argparse, hashlib, json, math, statistics as st
from datetime import date
from pathlib import Path
from .synthetic_hedge import run as hedge_run, asof, read_rows, series, START, END, RATES
from .currency_attribution import read_values, make_nav_index, write_csv, SNAPSHOT, EVENTS

LEVELS=(1.,1.1,1.2,1.25)
BENCHMARKS=('cad','usd','zero_carry','policy_proxy','proxy_60bp')

def lever_factor(gross, leverage, annual_funding, years):
    g=1+leverage*(gross-1)-(leverage-1)*annual_funding*years
    if not math.isfinite(g) or g<=0: raise ValueError('Nonpositive/nonfinite leveraged wealth factor')
    return g

def build(stock,fx,nav,cash,ca,us,start=START,end=END):
    rows=hedge_run(stock,fx,ca,us,start,end)
    nav_index=make_nav_index(nav,cash)
    weights={(l,c):1. for l in LEVELS for c in ('free','funded')}
    prev=None; out=[]
    for row in rows:
        d=date.fromisoformat(row['date'])
        if prev is not None:
            pd=date.fromisoformat(prev['date']); dt=(d-pd).days/365.25
            g=row['proxy_60bp']/prev['proxy_60bp']; rc=asof(ca,pd)[0]
            for l,c in weights:
                weights[l,c]*=lever_factor(g,l,0. if c=='free' else rc+.01,dt)
        if d in nav_index:
            out.append(dict(row, date=d,ytsl=nav_index[d],**{f'{c}_{l:g}':v for (l,c),v in weights.items()}))
        prev=row
    if not out or out[0]['date']!=start or out[-1]['date']!=end: raise ValueError('Missing shared endpoints')
    base=out[0]['ytsl']
    for r in out:r['ytsl']/=base
    return rows,out

def paired(rows,key):
    return [dict(date=b['date'],gap=(b['date']-a['date']).days,x=b[key]/a[key]-1,y=b['ytsl']/a['ytsl']-1) for a,b in zip(rows,rows[1:])]

def ols(rows):
    x=[r['x'] for r in rows]; y=[r['y'] for r in rows]; mx=st.mean(x);my=st.mean(y)
    vx=sum((v-mx)**2 for v in x);vy=sum((v-my)**2 for v in y)
    if not vx or not vy: raise ValueError('Degenerate regression')
    cov=sum((a-mx)*(b-my) for a,b in zip(x,y)); beta=cov/vx
    return dict(n=len(x),beta=beta,alpha=my-beta*mx,r2=cov**2/(vx*vy),mean_x=mx,mean_y=my,capture=my/mx if mx else None)

def conditional(rows):
    return dict(all=ols(rows),up=ols([r for r in rows if r['x']>0]),down=ols([r for r in rows if r['x']<0]),wins=sum(r['y']>r['x'] for r in rows))

def asym(rows):
    return ols([r for r in rows if r['x']<0])['beta']-ols([r for r in rows if r['x']>0])['beta']

def bootstrap(rows,n=2000,blocks=(5,20,63),seed=20261129):
    # Deterministic LCG matches independent connector computation.
    result={}
    for b in blocks:
        if not 1<=b<=len(rows):raise ValueError('Invalid block length')
        values=[]
        for _ in range(n):
            sample=[]
            while len(sample)<len(rows):
                seed=(1664525*seed+1013904223)&0xffffffff
                i=int(seed/4294967296*(len(rows)-b+1))
                sample.extend(rows[i:i+b])
            values.append(asym(sample[:len(rows)]))
        values.sort()
        result[str(b)]=dict(lo=values[max(0,math.ceil(.025*n)-1)],hi=values[math.ceil(.975*n)-1],median=values[math.ceil(.5*n)-1],nonpositive=sum(v<=0 for v in values))
    return result

def log_bridge(rows):
    arithmetic=sum(r['y']-r['x'] for r in rows)
    exact=sum(math.log1p(r['y'])-math.log1p(r['x']) for r in rows)
    return dict(arithmetic=arithmetic,log=exact,curvature=exact-arithmetic,second_order=-sum(r['y']**2-r['x']**2 for r in rows)/2)

def metrics(rows,k):
    w=[r[k] for r in rows];peak=w[0];dd=0.
    for v in w:peak=max(peak,v);dd=min(dd,v/peak-1)
    return dict(ret=100*(w[-1]/w[0]-1),dd=100*dd,vol=100*math.sqrt(252)*st.stdev(math.log(b/a) for a,b in zip(w,w[1:])))

def summarize(rows,boot_n=2000):
    d=paired(rows,'proxy_60bp'); m={}; years={}
    for r in rows:m[(r['date'].year,r['date'].month)]=r;years[r['date'].year]=r
    month=list(m.values())[:-1] # fixed study: final month partial; first month anchor only
    ks=(*BENCHMARKS,'ytsl',*(f'{c}_{l:g}' for l in LEVELS for c in ('free','funded')))
    annual=[];a=rows[0]
    for yr,b in years.items():
        annual.append(dict(year=yr,start=str(a['date']),end=str(b['date']),**{k:100*(b[k]/a[k]-1) for k in ks}));a=b
    bins=[]
    edges=[-math.inf,-.05,-.02,0,.02,.05,math.inf]
    for lo,hi in zip(edges,edges[1:]):
        r=[v for v in d if lo<=v['x']<hi]
        bins.append(dict(lo=lo if math.isfinite(lo) else None,hi=hi if math.isfinite(hi) else None,n=len(r),x=st.mean(v['x'] for v in r),y=st.mean(v['y'] for v in r),spread=st.mean(v['y']-v['x'] for v in r)))
    rolling=[ols(d[i-63:i])['beta'] for i in range(63,len(d)+1)]
    vol=[(st.stdev(v['x'] for v in d[i-20:i]),d[i]) for i in range(20,len(d))]
    med=sorted(v for v,_ in vol)[len(vol)//2]
    one=[v for v in d if v['gap']==1]
    return dict(common_observations=len(rows),metrics={k:metrics(rows,k) for k in ks},daily={k:conditional(paired(rows,k)) for k in BENCHMARKS},monthly={k:conditional(paired(month,k)) for k in ('cad','proxy_60bp')},annual=annual,bins=bins,rolling_beta=dict(min=min(rolling),max=max(rolling),last=rolling[-1]),volatility=dict(threshold=med,low=conditional([r for v,r in vol if v<med]),high=conditional([r for v,r in vol if v>=med])),asymmetry=asym(d),bootstrap=bootstrap(d,boot_n),annual_asymmetry={str(y):asym([r for r in d if r['date'].year==y]) for y in years if y!=2022},one_calendar_day=dict(n=len(one),asymmetry=asym(one)),log_bridge=log_bridge(d))

def run(snapshot=SNAPSHOT,events=EVENTS,rates=RATES,out=Path('outputs/hedged_exposure')):
    files=[snapshot/'tsla_yahoo_daily.csv',snapshot/'usdcad_boc_daily.csv',snapshot/'ytsl_purpose_daily.csv',events,rates]
    status=json.loads((snapshot/'fetch_status.json').read_text())
    if status.get('status')!='ok' or status.get('data_type')=='SYNTHETIC_TEST_FIXTURE':raise ValueError('Valid real snapshot required')
    stock,fx,nav,cash=(read_values(files[0],'date','adj_close_usd'),read_values(files[1],'date','usd_cad'),read_values(files[2],'date','nav'),read_values(files[3],'ex_date','amount_cad',cash=True))
    rr=read_rows(rates); ca={d:v/100 for d,v in series((r for r in rr if r['country']=='CA'),'rate_pct').items()};us={d:v/100 for d,v in series((r for r in rr if r['country']=='US'),'rate_pct').items()}
    full,shared=build(stock,fx,nav,cash,ca,us)
    result=summarize(shared);result.update(us_observations=len(full),max_fx_age_days=max(r['fx_age_days'] for r in full),input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},status='counterfactual_with_provisional_cash_events')
    out.mkdir(parents=True,exist_ok=True);write_csv(out/'shared_wealth.csv',shared);write_csv(out/'annual.csv',result['annual']);write_csv(out/'paired_returns.csv',paired(shared,'proxy_60bp'));(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--snapshot',type=Path,default=SNAPSHOT);p.add_argument('--events',type=Path,default=EVENTS);p.add_argument('--rates',type=Path,default=RATES);p.add_argument('--out',type=Path,default=Path('outputs/hedged_exposure'));a=p.parse_args();print(json.dumps(run(a.snapshot,a.events,a.rates,a.out),indent=2))
if __name__=='__main__':main()
