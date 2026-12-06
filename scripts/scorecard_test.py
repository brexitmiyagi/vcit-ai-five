# Does the curve-minus-dot gap predict where the rate ends up? One observation per target year.
# realised - dot = a + b * (curve - dot). b near 1: the curve was right. b near 0: the dots were right.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
S = pd.read_csv(D('results', 'dots_vs_market.csv'), parse_dates=['sep', 'target_date'])
prem = (fred('DGS1MO') - fred('DFF')).dropna()
# bill premium, cleaned: 1-month bill minus effective funds rate, averaged only over days when no Fed decision falls
# inside the bill's life (next 31 days), in the 90 days before each SEP. On other days the bill also prices the next move.
dec = pd.to_datetime(pd.read_csv(D('data', 'fomc', 'decision_dates.csv')).decision_date)
def clean_premium(d, look=90):
    w = prem[d - pd.Timedelta(days=look):d]
    ok = [not ((dec > x) & (dec <= x + pd.Timedelta(days=31))).any() for x in w.index]
    return w[ok].mean() if any(ok) else np.nan
S['bill_premium'] = [clean_premium(d) for d in S.sep]
now = pd.Timestamp('2026-12-03'); print(f"Clean bill premium before 3 Dec 2026: {clean_premium(now):.2f} pts; before 16 Sep 2026: {clean_premium(pd.Timestamp('2026-09-16')):.2f}")
S['curve_adj'] = S.market - S.bill_premium
def ols(x, y):
    X = np.column_stack([np.ones(len(x)), x]); b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b; s2 = e @ e / (len(x) - 2); se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X))); return b, se
done = S.dropna(subset=['realised']).copy()
def run(df, curve, lab):
    g = df.groupby(df.target_date.dt.year).agg(dotm=('dots', 'mean'), curve=(curve, 'mean'), real=('realised', 'first'))
    x, y = (g.curve - g.dotm).values, (g.real - g.dotm).values
    b, se = ols(x, y)
    closer = (abs(g.real - g.curve) < abs(g.real - g.dotm)).sum()
    print(f"{lab}: {len(g)} target years; slope {b[1]:.2f} (95% band {b[1]-2*se[1]:.2f} to {b[1]+2*se[1]:.2f}); "
          f"curve closer in {closer} of {len(g)}; mean miss dots {abs(g.real-g.dotm).mean():.2f}, curve {abs(g.real-g.curve).mean():.2f}")
    return g
g = run(done, 'market', 'Raw curve, all years')
run(done, 'curve_adj', 'Premium-adjusted curve, all years')
run(done[done.target_date.dt.year >= 2017], 'market', 'Raw curve, targets 2017+ (drops zero-rate years)')
ga = run(done[done.target_date.dt.year >= 2017], 'curve_adj', 'Premium-adjusted, targets 2017+')
dec = done[done.sep.dt.month == 12]
run(dec, 'curve_adj', 'December rounds only, premium-adjusted')
print('\nBy target year (round averages, premium-adjusted):')
gy = done.groupby(done.target_date.dt.year).agg(dotm=('dots','mean'), curve=('curve_adj','mean'), realised=('realised','first'))
gy['dot_miss'] = gy.dotm - gy.realised; gy['curve_miss'] = gy.curve - gy.realised
print(gy.round(2).to_string()); gy.round(2).to_csv(D('results', 'scorecard_by_target_year.csv'))
print('\nRecent rounds:')
print(S[S.sep >= '2024-01-01'][['sep', 'dots', 'market', 'bill_premium', 'curve_adj']].round(2).to_string(index=False))

# how often the outcome landed outside the range spanned by the two forecasts (both wrong in the same direction)
lo, hi = gy[['dotm', 'curve']].min(axis=1), gy[['dotm', 'curve']].max(axis=1)
outside = (gy.realised < lo) | (gy.realised > hi)
print(f"\nOutcome outside the dot-to-curve range: {outside.sum()} of {len(gy)} year-ends ({', '.join(str(y) for y in gy.index[~outside])} inside)")
print(f"Sep 2026 SEP: dot 4.125, premium-adjusted curve {S.curve_adj.iloc[-1]:.2f}, gap {S.curve_adj.iloc[-1]-4.125:.2f}; raw gap {S.market.iloc[-1]-4.125:.2f}")
