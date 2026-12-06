# Term premium measured the standard way: the Kim-Wright 10-year estimate (Fed Board, via FRED THREEFYTP10), since 1990.
# Does a high starting reading come before duration beating cash? Uses the 7-year one-year excess return from term_premium_harvest.py.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
x = pd.read_csv(D('data', 'fred2', 'THREEFYTP10.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce'); x.d = pd.to_datetime(x.d)
kw = x.dropna().set_index('d').v; km = kw.resample('ME').mean()
now = kw.iloc[-1]
print(f"Kim-Wright 10-year term premium {kw.index[-1].date()}: {now:.2f} pts; percentile since 1990: {(kw < now).mean()*100:.0f}th; "
      f"since 2008: {(kw['2008':] < now).mean()*100:.0f}th; median since 1990 {kw.median():.2f}, since 2008 {kw['2008':].median():.2f}")
E = pd.read_csv(D('results', 'term_premium_harvest.csv'), index_col=0, parse_dates=True).iloc[:, 0]
E.index = E.index + pd.offsets.MonthEnd(0)
df = pd.concat({'kw': km, 'excess': E}, axis=1).dropna()
df['bucket'] = pd.qcut(df.kw, 4, labels=['lowest quarter', 'second', 'third', 'highest quarter'])
print(f"\n7-year Treasury held a year minus the 1-year yield, by starting Kim-Wright reading ({df.index[0]:%Y}-{df.index[-1]:%Y}, monthly starts):")
for b, g in df.groupby('bucket', observed=True):
    print(f"  {b:16s} KW {g.kw.min():+.2f} to {g.kw.max():+.2f}: mean excess {g.excess.mean():+.2f}, positive {(g.excess>0).mean()*100:.0f}%  ({len(g)} months)")
near = df[(df.kw - now).abs() <= 0.25]
print(f"  starting within 0.25 of today ({now:.2f}): {len(near)} months, mean excess {near.excess.mean():+.2f}, positive {(near.excess>0).mean()*100:.0f}%")
y = df[df.index.month == 12]
b = np.polyfit(y.kw, y.excess, 1); print(f"December starts only ({len(y)}): excess = {b[1]:+.2f} + {b[0]:.2f} x KW")
