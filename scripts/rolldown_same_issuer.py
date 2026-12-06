# Spread-curve slope inside each issuer, so roll-down isn't flattered by longer bonds coming from weaker issuers.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
h = pd.read_csv(D('data', 'holding_spreads.csv.gz'))
x = h[(h.period == '2026-10-31') & h.yrs.between(1, 10)].copy()
w = x.valUSD
cross = np.polyfit(x.yrs, x.spread_bp, 1, w=w)[0]
# within-issuer: demean spread and years by issuer (issuers with 2+ bonds in 1-10y)
n = x.groupby('issuer').yrs.transform('size'); y = x[n >= 2].copy()
y['ds'] = y.spread_bp - y.groupby('issuer').spread_bp.transform('mean')
y['dy'] = y.yrs - y.groupby('issuer').yrs.transform('mean')
within = (y.valUSD * y.ds * y.dy).sum() / (y.valUSD * y.dy ** 2).sum()
# drop extreme spreads (distressed names) as a robustness check
z = y[y.spread_bp < 300]; within_x = (z.valUSD * z.ds * z.dy).sum() / (z.valUSD * z.dy ** 2).sum()
print(f"Cross-section slope (all bonds, 1-10y): {cross:.1f} bp per year")
print(f"Within-issuer slope ({y.issuer.nunique()} issuers, {len(y)} bonds): {within:.1f} bp per year; excluding spreads above 300 bp: {within_x:.1f}")
DUR = 5.9; CARRY = None
for s in (cross, within):
    print(f"  roll-down at {s:.1f} bp/yr over a year for VCIT: ~{s/100*(DUR-1):.2f} pts")
