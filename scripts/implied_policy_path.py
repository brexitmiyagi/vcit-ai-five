# The policy path the Treasury bill and 2-year curve implied on 3 Dec 2026, from FRED, instead of press reports of futures.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
TEN = [(1/12, 'DGS1MO'), (0.25, 'DGS3MO'), (0.5, 'DGS6MO'), (1, 'DGS1'), (2, 'DGS2'), (3, 'DGS3')]
d = pd.Timestamp('2026-12-03'); tn = np.array([k for k, _ in TEN]); y = np.array([fred(s)[:d].iloc[-1] for _, s in TEN])
yat = lambda h: np.interp(h, tn, y)
def fwd(T, w=0.25):
    h = (pd.Timestamp(T) - d).days / 365.25; a = max(h - w, 1/12); return (h*yat(h) - a*yat(a)) / (h - a)
effr = fred('DFF')[:d].iloc[-1]
print('Curve on 3 Dec: ' + ', '.join(f'{s} {v:.2f}' for (_, s), v in zip(TEN, y)) + f'; effective funds rate {effr:.2f}')
for T in ['2027-03-31', '2027-06-30', '2027-09-30', '2027-12-31']:
    print(f'Implied average rate, 3 months to {T}: {fwd(T):.2f}%  ({(fwd(T)-effr)*100:+.0f} bp vs today)')
b1 = (fred('DGS1MO') - fred('DFF')).dropna() * 100
print(f"\n1-month bill minus effective funds rate: {b1.iloc[-1]:.0f} bp on {b1.index[-1].date()}, "
      f"{(b1['2009':] < b1.iloc[-1]).mean()*100:.0f}th percentile since 2009 (median {b1['2009':].median():.0f} bp); "
      f"monthly averages Sep-Nov 2026: {', '.join(f'{v:.0f}' for v in b1['2026-09':'2026-11'].resample('ME').mean())} bp")
print("Read: part of what the bill curve 'prices' is a supply premium on bills, not expected hikes.")
