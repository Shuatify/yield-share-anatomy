"""Exploratory month-labelled CDR comparison, NOT a verified daily series."""
from __future__ import annotations
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev

DEFAULT = Path('research/validation/2026-11-27-cdr-monthly-probe.csv')


def run(path=DEFAULT):
    with Path(path).open(newline='',encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    if len(rows)<3: raise ValueError('Insufficient monthly observations')
    keys=('tsla_usd','nav_index','cdr_reported_price')
    prev=None
    for row in rows:
        m=row['cdr_month_label']
        if row['repo_common_month_end'][:7]!=m: raise ValueError('Month mismatch')
        y,mo=map(int,m.split('-')); month=y*12+mo
        if not 1<=mo<=12 or (prev is not None and month!=prev+1): raise ValueError('Nonconsecutive month')
        prev=month
        for k in keys:
            row[k]=float(row[k])
            if not math.isfinite(row[k]) or row[k]<=0: raise ValueError('Invalid price')
    def ret(a,b):return {k:100*(b[k]/a[k]-1) for k in keys}
    monthly=[ret(a,b) for a,b in zip(rows,rows[1:])]
    cdr_diff=[r['cdr_reported_price']-r['tsla_usd'] for r in monthly]
    ytsl_diff=[r['nav_index']-r['cdr_reported_price'] for r in monthly]
    ends={r['cdr_month_label']:r for r in rows}
    years={str(y):ret(ends[f'{y-1}-12'],ends[f'{y}-12']) for y in range(2023,2026)
           if f'{y-1}-12' in ends and f'{y}-12' in ends}
    return dict(status='exploratory_unverified_cdr_month_labels',
                start_month=rows[0]['cdr_month_label'],end_month=rows[-1]['cdr_month_label'],
                monthly_count=len(monthly),full=ret(rows[0],rows[-1]),annual=years,
                ytsl_beats_cdr_months=sum(x>0 for x in ytsl_diff),
                cdr_beats_usd_months=sum(x>0 for x in cdr_diff),
                cdr_minus_usd_mean_monthly_pp=mean(cdr_diff),
                cdr_minus_usd_monthly_diff_stdev_pp=stdev(cdr_diff),
                ytsl_minus_cdr_mean_monthly_pp=mean(ytsl_diff),
                caveat='CDR source dates and adjustments not independently verified; differences are not causal attribution or validated tracking error.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,default=DEFAULT)
    print(json.dumps(run(p.parse_args().input),indent=2))
