# Can a holder actually earn the term premium? One-year return on a 7-year Treasury (held a year, sold as a 6-year)
# minus the 1-year Treasury yield at purchase, since 1981. Then the same at SPF survey dates, split by the curve-vs-forecaster gap.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(f):
    x = pd.read_csv(D('data', 'fred2', f + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
y1, y5, y7 = [fred(s).resample('ME').mean() for s in ('DGS1_long', 'DGS5_long', 'DGS7_long')]
df = pd.concat({'y1': y1, 'y5': y5, 'y7': y7}, axis=1).dropna()
def price(c, y, n):   # semiannual par-style bond, coupon c, yield y (percent), n years
    c, y = c / 200, y / 200; k = np.arange(1, int(round(2 * n)) + 1)
    return (c * (1 + y) ** -k).sum() + (1 + y) ** -k[-1]
out = []
for i in range(len(df) - 12):
    t, t1 = df.index[i], df.index[i + 12]
    c = df.y7.iloc[i]; y6 = df.y5.iloc[i + 12] + 0.5 * (df.y7.iloc[i + 12] - df.y5.iloc[i + 12])
    hpr = (price(c, y6, 6) - 1) * 100 + c
    out.append((t, hpr - df.y1.iloc[i]))
E = pd.Series(dict(out)).rename('excess'); E = E['1981-10':]
print(f"7-year Treasury held one year minus the 1-year yield, monthly starts {E.index[0]:%b %Y} to {E.index[-1]:%b %Y}:")
for lab, s in [('All', E), ('1981-2007', E[:'2007']), ('2008 on', E['2008':])]:
    print(f"  {lab:10s} mean {s.mean():+.2f} pts, median {s.median():+.2f}, positive {(s>0).mean()*100:.0f}% of the time")
# at SPF surveys, using the curve-vs-forecaster gap
X = pd.read_csv(D('results', 'forecasters_split.csv')) if os.path.exists(D('results', 'forecasters_split.csv')) else None
F = pd.read_csv(D('results', 'forecasters_vs_curve.csv'))
F['month'] = [pd.Period(q, freq='Q').start_time + pd.DateOffset(months=1) for q in F.survey_quarter]
F['excess'] = [E.get(m + pd.offsets.MonthEnd(0), np.nan) for m in F.month]
F = F.dropna(subset=['excess']); gap = F.curve - F.spf
tb = fred('TB3MS'); q = tb.groupby(tb.index.to_period('Q')).mean()
F['hiking'] = [(q.get(pd.Period(s, freq='Q'), np.nan) - q.get(pd.Period(s, freq='Q') - 4, np.nan)) >= 0.5 for s in F.survey_quarter]
for lab, m in [('curve 25bp+ above forecasters', gap >= 0.25), ('...and in a hiking cycle', (gap >= 0.25) & F.hiking), ('curve not above', gap < 0.25)]:
    s = F[m].excess; print(f"  at surveys, {lab:30s} {len(s):3d}: mean {s.mean():+.2f}, positive {(s>0).mean()*100:.0f}%")
E.round(3).to_csv(D('results', 'term_premium_harvest.csv'))
