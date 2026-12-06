# VCIT against shorter credit (VCSH, SPIB): same credit per year of duration, so the choice is a rates call.
# Yields: SEC yields 3 Dec 2026 (Vanguard, SSGA). Durations: Vanguard 31 Oct 2026, SSGA. Treasury curve: FRED, 3 Dec.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def on(s, d='2026-12-03'):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v[:d].iloc[-1]
tn = np.array([0.5, 1, 2, 3, 5, 7, 10]); ty = np.array([on(s) for s in ['DGS6MO', 'DGS1', 'DGS2', 'DGS3', 'DGS5', 'DGS7', 'DGS10']])
T = lambda t: np.interp(t, tn, ty)
funds = {'VCSH': (5.45, 2.7), 'SPIB': (5.71, 3.99), 'VCIT': (5.98, 5.9)}
# corporate spread curve slope from VCIT's own bonds, 31 Oct 2026, 1-10 years
h = pd.read_csv(D('data', 'holding_spreads.csv.gz')); x = h[(h.period == '2026-10-31') & h.yrs.between(1, 10)]
slope = np.polyfit(x.yrs, x.spread_bp, 1, w=x.valUSD)[0]
print(f"Treasury curve 3 Dec: " + ', '.join(f'{a}y {b:.2f}' for a, b in zip(tn, ty)))
print(f"Corporate spread curve slope (VCIT bonds, 1-10y): {slope:.1f} bp per year of maturity\n")
out = {}
for f, (y, d) in funds.items():
    credit = y - T(d)
    roll_t = (T(d) - T(d - 1)) * (d - 1)          # Treasury roll-down over a year
    roll_s = slope / 100 * (d - 1)                # spread roll-down over a year
    out[f] = (y, d, credit, roll_t + roll_s)
    print(f"{f}: yield {y:.2f}%, duration {d}, matched Treasury {T(d):.2f}%, credit {credit:.2f} pts "
          f"-> credit cushion {credit/d*100:.0f} bp; roll-down ~{roll_t+roll_s:.2f} pts; rates cushion {(y+roll_t+roll_s)/d*100:.0f} bp")
for f in ['VCSH', 'SPIB']:
    a, b = out['VCIT'], out[f]
    extra = (a[0] + a[3]) - (b[0] + b[3]); dd = a[1] - b[1]
    print(f"\nVCIT vs {f}: {a[0]-b[0]:.2f} pts more yield, {a[3]-b[3]:+.2f} pts more roll-down, {dd:.1f} more years of duration "
          f"-> beats {f} unless yields rise more than ~{extra/dd*100:.0f} bp; each 10 bp rally adds ~{dd*0.1:.2f} pts to VCIT's lead")
print(f"\nVCIT over the 1-year bill: {5.98-T(1):.2f} pts = curve {T(5.9)-T(1):.2f} + credit {out['VCIT'][2]:.2f}")
