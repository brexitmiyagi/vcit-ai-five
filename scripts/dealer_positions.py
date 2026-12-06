# Primary dealers' net positions (long minus short) in investment-grade corporate bonds, NY Fed weekly data.
# Note: the series ending in "C" are week-on-week changes, not levels.
import os, json, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def s(k):
    df = pd.DataFrame(json.load(open(D('data', 'nyfed', k + '.json')))['pd']['timeseries']); df['v'] = pd.to_numeric(df.value, errors='coerce') / 1000
    return df.assign(d=pd.to_datetime(df.asofdate)).sort_values('d').set_index('d').v
for k, lab in [('PDPOSCSBND-G13', '1-5 years'), ('PDPOSCSBND-G5L10', '5-10 years')]:
    x = s(k); h = x['2019':]
    print(f"{lab}: latest {x.index[-1].date()} ${x.iloc[-1]:.1f}bn ({(h < x.iloc[-1]).mean()*100:.0f}th pct since 2019, median ${h.median():.1f}bn); "
          f"peak ${h.max():.1f}bn on {h.idxmax().date()}")
    print('   ', ', '.join(f"{d:%d %b} {v:.1f}" for d, v in x['2026-09-02':].items()))
t = s('PDTRCSIND-G13'); print(f"1-5y IG dealer transactions week to 23 Sep: ${t.get(pd.Timestamp('2026-09-23')):.1f}bn ({(t['2019':] < t.get(pd.Timestamp('2026-09-23'))).mean()*100:.0f}th pct since 2019)")
