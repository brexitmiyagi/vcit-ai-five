# Non-overlapping version of the credit base rate: calendar years since 1987, grouped by what the Fed and the economy did.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
BETA = 0.65                      # VCIT spread change per 1 bp of Baa-10y, long_history_base_rate.py
CARRY = 1.05                     # VCIT yield to maturity 5.8% (Vanguard, 31 Oct 2026) minus a 5.9-year Treasury, 4.75% (FRED, 30 Oct)
ROLL = 0.040 * (5.9 - 1)         # within-issuer spread slope, rolldown_same_issuer.py
DUR = 5.9
baa = (fred('BAA10Y') * 100).resample('YE').last()
ff = fred('FEDFUNDS').resample('YE').last(); rec = fred('USREC').resample('YE').max()
df = pd.DataFrame({'baa_start': baa.shift(1), 'chg': baa.diff(), 'ff_chg': ff.diff(), 'rec': rec}).dropna()
df = df[df.index.year >= 1987]
df['excess'] = CARRY + ROLL - DUR * BETA * df.chg / 100
df['regime'] = np.where(df.rec > 0, 'recession', np.where(df.ff_chg >= 0.5, 'hiking', np.where(df.ff_chg <= -0.5, 'easing', 'on hold')))
thr = (CARRY + ROLL) / DUR * 100 / BETA
print(f"Cushion {(CARRY+ROLL)/DUR*100:.0f} bp for VCIT (carry {CARRY:.2f} + roll {ROLL:.2f} pts) = {thr:.0f} bp of Baa-10y\n")
def show(m, lab):
    s = df[m]; print(f"{lab:32s} {len(s):2d} years; used up in {(s.chg>thr).sum():2d}; excess return median {s.excess.median():+.2f}, mean {s.excess.mean():+.2f}, worst {s.excess.min():+.2f}")
show(df.index == df.index, 'All years 1987-2026')
for r in ['hiking', 'on hold', 'easing', 'recession']: show(df.regime == r, r)
show((df.baa_start - 152).abs() <= 30, 'Starting within 30 bp of today')
print('\n' + df.assign(year=df.index.year).set_index('year')[['baa_start', 'chg', 'regime', 'excess']].round(2).to_string())
df.round(3).to_csv(D('results', 'base_rate_by_regime.csv'))
