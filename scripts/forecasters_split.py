# Is the "curve well above forecasters -> forecasters closer" result just the 40-year bond rally?
# Split the 25bp+ surveys by period and by whether the bill rate rose or fell over the following year.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
X = pd.read_csv(D('results', 'forecasters_vs_curve.csv'))
x = pd.read_csv(D('data', 'fred2', 'TB3MS.csv')); x.columns = ['d', 'v']; x.d = pd.to_datetime(x.d)
tb = x.set_index('d').v; q = tb.groupby(tb.index.to_period('Q')).mean()
X['q'] = pd.PeriodIndex(X.survey_quarter, freq='Q')
X['start_rate'] = [q.get(p, np.nan) for p in X.q]          # bill average in the survey quarter
X['rates_rose'] = X.realised > X.start_rate
X['spf_closer'] = X.spf_miss.abs() < X.curve_miss.abs()
W = X[(X.curve - X.spf) >= 0.25].copy()
W['period'] = np.where(W.q.dt.year <= 2007, '1981-2007', '2008-2025')
def show(df, lab):
    yrs = df.q.dt.year.nunique()
    print(f"{lab:38s} {len(df):3d} surveys (~{max(1, round(len(df)/4))} independent), forecasters closer {df.spf_closer.mean()*100:3.0f}%, "
          f"mean (outcome - curve) {(df.realised - df.curve).mean():+.2f}")
print("Surveys where the curve sat 25 bp+ above the forecasters\n")
show(W, 'All')
for p, g in W.groupby('period'): show(g, p)
show(W[W.rates_rose], 'Bill rate rose over the year')
show(W[~W.rates_rose], 'Bill rate fell over the year')
for p, g in W.groupby('period'):
    show(g[g.rates_rose], f'{p}, rates rose')
print('\nRising-rate cases:'); print(W[W.rates_rose][['survey_quarter', 'spf', 'curve', 'realised', 'start_rate']].round(2).to_string(index=False))
W.round(3).to_csv(D('results', 'forecasters_split.csv'), index=False)

# The split above uses what happened afterwards. The fair version uses what was known at survey time:
# was the Fed in a hiking cycle (bill rate up 50 bp+ over the prior four quarters)?
W['hiking_then'] = [(q.get(p, np.nan) - q.get(p - 4, np.nan)) >= 0.5 for p in W.q]
print()
show(W[W.hiking_then], 'Known at survey time: hiking cycle')
show(W[~W.hiking_then], 'Known at survey time: not hiking')
print('Hiking-cycle cases:', ', '.join(W[W.hiking_then].survey_quarter))
