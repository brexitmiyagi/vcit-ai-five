# Carry over a same-duration Treasury for VCSH, VCIT and VGIT on 31 Oct 2026 (the table in the piece).
# Yields to maturity and durations are Vanguard's own figures for 31 Oct; the Treasury is FRED's
# constant-maturity curve on 30 Oct, interpolated to each fund's duration.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
day = '2026-10-30'
pts = {1: 'DGS1', 2: 'DGS2', 3: 'DGS3', 5: 'DGS5', 7: 'DGS7', 10: 'DGS10'}
curve = {}
for yrs, s in pts.items():
    f = pd.read_csv(D('data', 'fred2', s + '.csv'), parse_dates=[0], index_col=0).iloc[:, 0]
    curve[yrs] = float(pd.to_numeric(f, errors='coerce').loc[:day].dropna().iloc[-1])
xs, ys = zip(*sorted(curve.items()))
T = lambda d: float(np.interp(d, xs, ys))
print('Treasury curve', day, ' '.join(f'{k}y {v:.2f}' for k, v in curve.items()))
funds = {'VCSH': (5.4, 2.7), 'VCIT': (5.8, 5.9), 'VGIT': (4.7, 4.8)}   # Vanguard, 31 Oct 2026
ROLL = {'VCIT': 0.040 * 4.9}   # within-issuer slope from rolldown_same_issuer.py, about 4 bp per year
for k, (y, d) in funds.items():
    c = y - T(d)
    if k == 'VGIT':
        print(f'{k}: yield {y:.1f}%, duration {d}, same-duration Treasury {T(d):.2f}%  (a Treasury fund, no credit carry)')
        continue
    per_dur = c * 100 / d
    extra = f', {per_dur + ROLL[k] * 100 / d:.0f} bp with roll-down' if k in ROLL else ''
    print(f'{k}: yield {y:.1f}%, duration {d}, same-duration Treasury {T(d):.2f}%, carry {c:.2f} pts, '
          f'= {per_dur:.0f} bp of spread widening a year before the carry is gone{extra}')
print(f"VCIT over VGIT: {funds['VCIT'][0] - funds['VGIT'][0]:.1f} pts of yield (durations differ: 5.9 vs 4.8)")
