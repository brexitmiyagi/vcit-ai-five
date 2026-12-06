# Who's right when the Fed's dots and the Treasury curve disagree?
# For every SEP since 2012: the median dot for the end of the following year, the rate the bill/2-year curve implied
# for the same date that day, and the actual midpoint of the target range at that year-end.
import os, glob, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)

def dots_median(f, year):
    for t in pd.read_html(f):
        c0 = str(t.columns[0])
        if 'Midpoint of target range' in c0 or 'Target Federal Funds Rate' in c0 or 'Target federal funds rate' in c0:
            cols = [c for c in t.columns if str(year) == str(c).strip()]
            if not cols: return None
            lv = pd.to_numeric(t.iloc[:, 0], errors='coerce'); n = pd.to_numeric(t[cols[0]], errors='coerce').fillna(0)
            ok = lv.notna() & (n > 0); vals = np.repeat(lv[ok].values, n[ok].astype(int).values)
            return float(np.median(vals)) if len(vals) else None
    return None

rows = []
for f in sorted(glob.glob(D('data', 'sep', '20*.htm'))):
    d = pd.Timestamp(os.path.basename(f)[:8]); m = dots_median(f, d.year + 1)
    rows.append((d, m))
# two SEPs without an HTML dot table
t = pd.read_html(D('data', 'sep', 'FOMC20121212SEPcompilation.htm'))[5]
ff = pd.to_numeric(t[t.Year.astype(str) == '2013']['Federal Funds Rate'], errors='coerce').dropna()
rows.append((pd.Timestamp('2012-12-12'), float(np.median(ff))))
rows.append((pd.Timestamp('2022-03-16'), 2.8))     # Table 1 median, fomcprojtabl20220316.pdf
S = pd.DataFrame(rows, columns=['sep', 'dots']).sort_values('sep').reset_index(drop=True)

def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
TEN = [(1/12, 'DGS1MO'), (0.25, 'DGS3MO'), (0.5, 'DGS6MO'), (1, 'DGS1'), (2, 'DGS2'), (3, 'DGS3')]
curve = pd.concat({k: fred(s) for k, s in TEN}, axis=1).ffill()
def implied(d, T):
    # average forward rate over the 3 months ending at T, from a linearly interpolated zero curve (CMT as zero, approx)
    row = curve[:d].iloc[-1]; h = (T - d).days / 365.25; tn = np.array([k for k, _ in TEN]); y = row.values
    y_at = lambda x: np.interp(x, tn, y); a = max(h - 0.25, 1/12)
    return (h * y_at(h) - a * y_at(a)) / (h - a)
up, lo = fred('DFEDTARU'), fred('DFEDTARL')
def actual(T): return (up[:T].iloc[-1] + lo[:T].iloc[-1]) / 2
S['target_date'] = S.sep.map(lambda d: pd.Timestamp(f'{d.year+1}-12-31'))
S['market'] = [implied(d, T) for d, T in zip(S.sep, S.target_date)]
S['realised'] = [actual(T) if T <= pd.Timestamp('2026-12-06') else np.nan for T in S.target_date]
S['gap_market_minus_dot'] = S.market - S.dots
S['dot_error'] = S.dots - S.realised; S['market_error'] = S.market - S.realised
S.round(3).to_csv(D('results', 'dots_vs_market.csv'), index=False)

done = S.dropna(subset=['realised'])
print(f"{len(S)} SEPs since Jan 2012 ({S.dots.isna().sum()} without a dot median); {len(done)} with the outcome known\n")
print(S.round(2).to_string(index=False))
mae = lambda e: e.abs().mean()
print(f"\nAll {len(done)}: mean absolute error, dots {mae(done.dot_error):.2f} pts, curve {mae(done.market_error):.2f} pts; "
      f"curve closer in {(done.market_error.abs() < done.dot_error.abs()).mean()*100:.0f}%")
for lab, msk in [('curve above dots by 25bp+', done.gap_market_minus_dot >= 0.25), ('curve below dots by 25bp+', done.gap_market_minus_dot <= -0.25)]:
    x = done[msk]
    if len(x):
        print(f"{lab}: {len(x)} SEPs; curve closer in {(x.market_error.abs() < x.dot_error.abs()).sum()}; "
              f"realised ended above the dot in {(x.realised > x.dots).sum()}; mean (realised - dot) {(x.realised-x.dots).mean():+.2f}, mean (realised - curve) {(x.realised-x.market).mean():+.2f}")
print('\nBy year of outcome (curve closer count / SEPs):', done.assign(c=done.market_error.abs() < done.dot_error.abs()).groupby(done.target_date.dt.year).c.agg(['sum','count']).to_dict('index'))
now = S.iloc[-1]; print(f"\nLatest SEP {now.sep.date()}: dot {now.dots}, curve {now.market:.2f} (that day)")

# the four 2025 SEPs resolve at the end of 2026; score them provisionally at today's midpoint and after a 9 Dec hike
p = S[S.target_date == pd.Timestamp('2026-12-31')]
for mid in (3.875, 4.125):
    print(f"2025 SEPs scored at a {mid:.3f}% year-end midpoint: curve closer in {(abs(p.market-mid) < abs(p.dots-mid)).sum()} of {len(p)}; "
          f"mean miss dots {(p.dots-mid).mean():+.2f}, curve {(p.market-mid).mean():+.2f}")
gaps = S.gap_market_minus_dot.dropna()
print(f"Largest gap of curve over dots before 2026: {gaps[S.sep < '2026-01-01'].max():+.2f} pts; 2026 SEPs: {', '.join(f'{g:+.2f}' for g in gaps[S.sep >= '2026-01-01'])}")
