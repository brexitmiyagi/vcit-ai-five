# How often has investment-grade credit used up VCIT's credit cushion in a year? Moody's Baa minus 10-year Treasury, FRED BAA10Y, since 1986.
# VCIT's own spread history only goes back to 2019, so I scale the threshold by how much VCIT's spread moves per 1bp of Baa-10y.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']
    x.v = pd.to_numeric(x.v, errors='coerce'); x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
baa = fred('BAA10Y') * 100                       # bp
m = baa.resample('ME').last()
ff = fred('FEDFUNDS').resample('ME').last()

# beta of VCIT's quarter-end spread to Baa-10y
h = pd.read_csv(D('results', 'vcit_spread_history.csv'), parse_dates=['period']).set_index('period')['spread_bp']
b = baa.reindex(h.index, method='ffill')
dv, db = h.diff().dropna(), b.diff().dropna()
beta = np.polyfit(db, dv, 1)[0]; corr = np.corrcoef(db, dv)[0, 1]
print(f"VCIT spread vs Baa-10y, quarterly changes 2019-2026: beta {beta:.2f}, correlation {corr:.2f}")

CUSHION = 17.0                                    # VCIT credit cushion, bp (spread over duration-matched Treasury / duration)
thr = CUSHION / beta
now = baa.iloc[-1]
print(f"Baa-10y on {baa.index[-1].date()}: {now:.0f} bp; percentile since 1986: {(baa < now).mean()*100:.0f}th; median {baa.median():.0f} bp")
print(f"VCIT cushion {CUSHION:.0f} bp = about {thr:.0f} bp of Baa-10y widening")

chg = (m.shift(-12) - m).dropna()                 # forward 12-month change, monthly starts
start = m.loc[chg.index]
hiking = (ff.reindex(chg.index) - ff.shift(12).reindex(chg.index)) >= 0.5
near = (start - now).abs() <= 25
def rate(mask, lab):
    c = chg[mask]; print(f"{lab}: {len(c)} starting months, widened more than {thr:.0f} bp in {(c>thr).mean()*100:.0f}%, median change {c.median():+.0f} bp, 90th pct {c.quantile(.9):+.0f} bp")
rate(chg.index == chg.index, 'All months since 1986')
rate(near, f'Starting within 25 bp of today ({now:.0f} bp)')
rate(hiking, 'Fed funds up 50 bp+ over the prior year')
rate(near & hiking, 'Both')

# independent calendar years
y = m[m.index.month == 12]; yc = y.diff().dropna()
print(f"\nCalendar years 1987-{yc.index[-1].year}: widened more than {thr:.0f} bp in {(yc>thr).sum()} of {len(yc)} ({(yc>thr).mean()*100:.0f}%)")
print('Those years:', ', '.join(f"{d.year} ({v:+.0f})" for d, v in yc[yc > thr].items()))
fut = chg[near & hiking]
print('\nStarting months in "both" bucket by year:', fut.groupby(fut.index.year).size().to_dict())

# what that means for VCIT's excess return over a duration-matched Treasury, scaling Baa moves by beta
CARRY, DUR = 1.03, 5.9      # VCIT SEC yield 5.98 minus ~4.95 matched Treasury, 3 Dec; Vanguard duration
for mask, lab in [(chg.index == chg.index, 'all months'), (near, 'starting near today'), (near & hiking, 'near today and hiking')]:
    ex = CARRY - DUR * beta * chg[mask] / 100
    print(f"Excess return over Treasuries, {lab}: median {ex.median():+.2f} pts, mean {ex.mean():+.2f}, negative in {(ex<0).mean()*100:.0f}%, 10th pct {ex.quantile(.1):+.2f}")

# same, counting roll-down down VCIT's own spread curve (about 6.8 bp per year of maturity, vehicle_choice.py)
ROLL = 0.068 * (DUR - 1)
thr2 = (CARRY + ROLL) / DUR * 100 / beta
print(f"\nWith roll-down (~{ROLL:.2f} pts): cushion {(CARRY+ROLL)/DUR*100:.0f} bp for VCIT = {thr2:.0f} bp of Baa")
for mask, lab in [(chg.index == chg.index, 'all months'), (near, 'starting near today'), (near & hiking, 'near today and hiking')]:
    ex = CARRY + ROLL - DUR * beta * chg[mask] / 100
    print(f"  {lab}: cushion used up {(chg[mask]>thr2).mean()*100:.0f}%; excess return median {ex.median():+.2f}, mean {ex.mean():+.2f}, 10th pct {ex.quantile(.1):+.2f}")
