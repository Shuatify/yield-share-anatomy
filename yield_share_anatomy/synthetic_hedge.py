"""Illustrative beginning-of-period USD-notional hedge; NOT a CDR reconstruction.

Run from repository root: python -m yield_share_anatomy.synthetic_hedge
Uses standard library; no network. Source policy rates are manually transcribed
proxies, not actual forward rates. Read the accompanying validation report.
"""
import argparse
import csv
import hashlib
import json
import math
from bisect import bisect_right
from datetime import date
from pathlib import Path

START, END = date(2022,12,21), date(2026,11,20)
SNAPSHOT = Path('data/snapshots/2026-11-20')
RATES = Path('data/reference/policy_rate_proxy_2026-11-20.csv')
MODELS = ('zero_carry', 'policy_proxy', 'proxy_30bp', 'proxy_60bp')
SPREADS = (0., 0., .003, .006)


def read_rows(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def series(rows, field):
    out = {}
    for row in rows:
        d, v = date.fromisoformat(row['date']), float(row[field])
        if d in out or not math.isfinite(v) or v <= 0:
            raise ValueError(f'duplicate/invalid {field}: {d}')
        out[d] = v
    if not out:
        raise ValueError(f'empty {field}')
    return out


def asof(values, d, max_age=None):
    keys = sorted(values)
    i = bisect_right(keys, d) - 1
    if i < 0 or (max_age is not None and (d-keys[i]).days > max_age):
        raise ValueError(f'missing or stale as-of data: {d}')
    return values[keys[i]], (d-keys[i]).days


def hedge_factor(stock_factor, fx_factor, forward_factor=1.):
    """Long equity plus short USD forward equal to beginning equity notional.
    Forward_factor = contracted forward USD/CAD / beginning spot USD/CAD.
    """
    v = stock_factor * fx_factor + forward_factor - fx_factor
    if not math.isfinite(v) or v <= 0:
        raise ValueError('nonpositive/nonfinite hedge wealth factor')
    return v


def run(stock, fx, ca, us, start=START, end=END):
    days = [d for d in sorted(stock) if start <= d <= end]
    if len(days) < 2 or days[0] != start or days[-1] != end:
        raise ValueError('missing exact endpoints')
    w = dict.fromkeys(MODELS, 1.)
    result = []
    prev = None
    cum_carry = 0.
    month_base = None
    for d in days:
        p, s = stock[d], asof(fx,d,5)[0]
        fx_age = asof(fx,d,5)[1]
        if prev is None:
            base_p, base_s = p,s
            month_base = (p,s,1.)
        else:
            prev_d, prev_p, prev_s = prev
            dt = (d-prev_d).days / 365.25
            rc, _ = asof(ca,prev_d)
            ru, _ = asof(us,prev_d)
            ff = (1+rc*dt)/(1+ru*dt)
            cum_carry += (rc-ru)*dt
            for k, spread in zip(MODELS, SPREADS):
                forward = 1. if k == 'zero_carry' else ff*math.exp(-spread*dt)
                w[k] *= hedge_factor(p/prev_p, s/prev_s, forward)
            if d.month != prev_d.month:
                month_base = (prev_p,prev_s,result[-1]['monthly_zero_carry'])
        mp,ms,mw = month_base
        row = {'date':d.isoformat(), 'fx_age_days':fx_age, 'usd':p/base_p,
               'cad':(p/base_p)*(s/base_s), **w,
               'monthly_zero_carry':mw*hedge_factor(p/mp,s/ms),
               'cumulative_policy_diff_integral':cum_carry}
        result.append(row)
        prev = d,p,s
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,default=SNAPSHOT)
    parser.add_argument('--rates',type=Path,default=RATES)
    parser.add_argument('--out',type=Path,default=Path('outputs/synthetic_hedge'))
    args=parser.parse_args()
    sf=args.snapshot/'tsla_yahoo_daily.csv'
    xf=args.snapshot/'usdcad_boc_daily.csv'
    rates=read_rows(args.rates)
    ca=series((r for r in rates if r['country']=='CA'),'rate_pct')
    us=series((r for r in rates if r['country']=='US'),'rate_pct')
    rows=run(series(read_rows(sf),'adj_close_usd'),series(read_rows(xf),'usd_cad'),
             {d:r/100 for d,r in ca.items()},{d:r/100 for d,r in us.items()})
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'daily.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    models=('usd','cad',*MODELS,'monthly_zero_carry')
    summary={'start':rows[0]['date'],'end':rows[-1]['date'],'observations':len(rows),
             'max_fx_age_days':max(r['fx_age_days'] for r in rows),
             'returns_pct':{k:100*(rows[-1][k]-1) for k in models},
             'policy_diff_integral':rows[-1]['cumulative_policy_diff_integral'],
             'input_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (sf,xf,args.rates)},
             'scope':'illustrative hedge scenarios, not CDR or YTSL realized attribution'}
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
