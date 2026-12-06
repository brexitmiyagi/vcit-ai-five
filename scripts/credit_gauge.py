# Monthly VCIT credit gauge: one row per run, appended to results/credit_gauge.csv.
# Inputs: VCIT's bond-by-bond spread (vcit_spread_history.py), FRED Baa spreads, and the long-history base rate.
import os, datetime as dt, pandas as pd, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
h = pd.read_csv(D('results', 'vcit_spread_history.csv'))
baa10 = fred('BAA10Y') * 100; baa = fred('DBAA'); long = fred('DGS20').combine_first(fred('DGS30'))
baa20 = ((baa - long.reindex(baa.index)) * 100).dropna()
out = open(D('results', 'long_history_base_rate.txt')).read()
row = {'run_date': dt.date.today().isoformat(), 'vcit_spread_date': h.period.iloc[-1], 'vcit_spread_bp': h.spread_bp.iloc[-1],
       'vcit_spread_pct_since_2019': round((h.spread_bp < h.spread_bp.iloc[-1]).mean() * 100),
       'baa10y_date': baa10.index[-1].date().isoformat(), 'baa10y_bp': round(baa10.iloc[-1]), 'baa10y_pct_since_1986': round((baa10 < baa10.iloc[-1]).mean() * 100),
       'baa20y_bp': round(baa20.iloc[-1]), 'baa20y_pct_since_1986': round((baa20 < baa20.iloc[-1]).mean() * 100)}
print(row)
f = D('results', 'credit_gauge.csv')
pd.DataFrame([row]).to_csv(f, mode='a', header=not os.path.exists(f), index=False)
