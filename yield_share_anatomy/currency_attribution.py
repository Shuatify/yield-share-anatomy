"""Phase 2A independent audit of the frozen TSLA/FX/YTSL snapshot.

Stdlib-only implementation intentionally independent of Phase 1. Never writes
inputs. CDR is excluded until its dated observations pass independent QC.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
import math
from bisect import bisect_right
from datetime import date
from pathlib import Path

START = date(2022, 12, 21)
END = date(2026, 11, 20)
SNAPSHOT = Path('data/snapshots/2026-11-20')
EVENTS = Path('data/events/ytsl_cash_distributions.csv')


def read_values(path, date_col, value_col, *, cash=False):
    out = {}
    with Path(path).open(newline='', encoding='utf-8-sig') as stream:
        for row in csv.DictReader(stream):
            d = date.fromisoformat(row[date_col])
            v = float(row[value_col])
            if d in out or not math.isfinite(v) or v <= 0:
                raise ValueError(f'Invalid or duplicate value: {path}: {d}')
            if cash and row['kind'] != 'cash':
                raise ValueError(f'Noncash event in cash input: {d}')
            out[d] = v
    if not out:
        raise ValueError(f'Empty input: {path}')
    return out


def make_nav_index(nav, cash):
    dates = sorted(nav)
    missing = [d for d in cash if dates[0] < d <= dates[-1] and d not in nav]
    if missing:
        raise ValueError(f'Cash ex-date lacks NAV: {missing}')
    out = {dates[0]: 1.0}
    for a, b in zip(dates, dates[1:]):
        out[b] = out[a] * (nav[b] + cash.get(b, 0.0)) / nav[a]
    return out


def align(tsla, fx, nav_index, start=START, end=END, max_fx_age=5):
    if start >= end or max_fx_age < 0:
        raise ValueError('Invalid interval or FX tolerance')
    fx_dates = sorted(fx)
    rows = []
    for d in sorted(tsla.keys() & nav_index.keys()):
        if not start <= d <= end:
            continue
        i = bisect_right(fx_dates, d) - 1
        if i < 0 or (d - fx_dates[i]).days > max_fx_age:
            raise ValueError(f'Missing or stale backward FX at {d}')
        f = fx_dates[i]
        rows.append(dict(date=d, usd=tsla[d], fx=fx[f], cad=tsla[d]*fx[f],
                         nav=nav_index[d], fx_date=f, fx_age_days=(d-f).days))
    if len(rows) < 2 or rows[0]['date'] != start or rows[-1]['date'] != end:
        raise ValueError('Exact comparison endpoints absent')
    return rows


def bridge(a, b):
    u, f, c, n = (b[k]/a[k] for k in ('usd','fx','cad','nav'))
    if not math.isclose(c, u*f, rel_tol=1e-12):
        raise ValueError('Multiplicative identity failed')
    if not math.isclose(c-1, (u-1)+(f-1)+(u-1)*(f-1), abs_tol=1e-12):
        raise ValueError('Simple-return identity failed')
    lg, lf, lu = math.log(c/n), math.log(f), math.log(u/n)
    if not math.isclose(lg, lf+lu, abs_tol=1e-12):
        raise ValueError('Log gap identity failed')
    return dict(start=a['date'], end=b['date'], usd_pct=100*(u-1), fx_pct=100*(f-1),
                interaction_pp=100*(u-1)*(f-1), currency_conversion_pp=100*(c-u),
                cad_pct=100*(c-1), ytsl_pct=100*(n-1), cad_minus_ytsl_pp=100*(c-n),
                usd_minus_ytsl_pp=100*(u-n), log_fx=lf, log_cad_ytsl_gap=lg,
                log_usd_ytsl_gap=lu)


def periods(rows):
    by_year, by_month = {}, {}
    for row in rows:
        d = row['date']
        by_year[d.year] = row
        by_month[(d.year, d.month)] = row
    years = []
    a = rows[0]
    for y, b in by_year.items():
        if b['date'] > a['date']:
            years.append(dict(year=y, **bridge(a,b)))
        a = b
    # Fixed research window ends mid-month. Exclude the final incomplete month.
    # First month is only an anchor, not a monthly return.
    months = list(by_month.items())[:-1]
    for (y,m), (y2,m2) in zip([k for k,_ in months], [k for k,_ in months][1:]):
        if y2*12+m2 - (y*12+m) != 1:
            raise ValueError('Missing month in common calendar')
    monthly = [dict(month=f'{k[0]}-{k[1]:02}', **bridge(a,b))
               for (_,a),(k,b) in zip(months,months[1:])]
    rolling = [bridge(months[i-12][1], months[i][1]) for i in range(12,len(months))]
    return years, monthly, rolling


def write_csv(path, rows):
    if not rows:
        return
    with path.open('w', newline='', encoding='utf-8') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)


def run(data_dir=SNAPSHOT, events=EVENTS, out=Path('outputs/currency_attribution')):
    data_dir, events, out = Path(data_dir), Path(events), Path(out)
    status_path = data_dir/'fetch_status.json'
    status = json.loads(status_path.read_text(encoding='utf-8'))
    if status.get('status') != 'ok' or status.get('data_type') == 'SYNTHETIC_TEST_FIXTURE':
        raise ValueError('Real, valid frozen snapshot required')
    paths = [data_dir/'tsla_yahoo_daily.csv',data_dir/'usdcad_boc_daily.csv',
             data_dir/'ytsl_purpose_daily.csv',events]
    tsla, fx, nav, cash = (read_values(paths[0],'date','adj_close_usd'),
                          read_values(paths[1],'date','usd_cad'),read_values(paths[2],'date','nav'),
                          read_values(paths[3],'ex_date','amount_cad',cash=True))
    rows = align(tsla,fx,make_nav_index(nav,cash))
    years, monthly, rolling = periods(rows)
    base = rows[0]
    daily = [dict(**r, **{k+'_wealth':r[k]/base[k] for k in ('usd','fx','cad','nav')}) for r in rows]
    out.mkdir(parents=True,exist_ok=True)
    for name, data in [('daily',daily),('annual',years),('monthly',monthly),('rolling_12m',rolling)]:
        write_csv(out/(name+'.csv'),data)
    report = dict(status='provisional_distribution_seed', baseline=bridge(rows[0],rows[-1]),
                  common_days=len(rows), nav_observations=len(nav), cash_events=len(cash),
                  max_fx_age_days=max(r['fx_age_days'] for r in rows),
                  input_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
                  monthly_count=len(monthly), rolling_count=len(rolling),
                  limits=['USD original return is not an executable CAD hedge.',
                          'Currency conversion identity is accounting, not strategy attribution.',
                          'Cash distributions retain existing provisional provenance.',
                          'No CDR result is included until dated data are validated.'])
    (out/'summary.json').write_text(json.dumps(report,indent=2,default=str)+'\n',encoding='utf-8')
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir',type=Path,default=SNAPSHOT)
    p.add_argument('--events',type=Path,default=EVENTS)
    p.add_argument('--out',type=Path,default=Path('outputs/currency_attribution'))
    a=p.parse_args()
    print(json.dumps(run(a.data_dir,a.events,a.out),indent=2,default=str))

if __name__=='__main__':
    main()
