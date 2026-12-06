# One pass after a Fed meeting with projections: refresh FRED, fetch the new SEP page, rerun the scorecard,
# and print the numbers the "Today the gap..." paragraph needs.
import os, subprocess, sys, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
for s in ['DGS1MO', 'DGS3MO', 'DGS6MO', 'DGS1', 'DGS2', 'DGS3', 'DGS5', 'DGS7', 'DGS10', 'DFF', 'DFEDTARU', 'DFEDTARL', 'SOFR', 'BAA10Y', 'THREEFYTP10']:
    subprocess.run(['curl', '-s', '-m', '40', '-o', D('data', 'fred2', s + '.csv'), f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=2000-01-01'])
for script in ['fetch_sep_tables.py', 'fomc_dates.py', 'dots_vs_market.py', 'scorecard_test.py']:
    subprocess.run([sys.executable, '-W', 'ignore', os.path.join(HERE, script)], capture_output=True)
S = pd.read_csv(D('results', 'dots_vs_market.csv'), parse_dates=['sep'])
last = S.iloc[-1]
print(f"Latest SEP in the data: {last.sep.date()}  (if this isn't 2026-12-09, the Fed page isn't up yet or FRED hasn't posted that day)")
print(f"  median dot for end-{last.sep.year + 1}: {last.dots:.3f}%")
print(f"  curve-implied for that date on the SEP day: {last.market:.2f}%  (raw gap {last.market - last.dots:+.2f})")
t = open(D('results', 'scorecard_test.txt')).read()
for line in t.splitlines():
    if line.startswith(('Clean bill premium', 'Sep 2026 SEP', 'Premium-adjusted curve, all years', 'Outcome outside')): print('  ' + line)
r = S[S.sep.dt.year == 2026]; print('\n2026 rounds (dot, raw curve):'); print(r[['sep', 'dots', 'market']].round(2).to_string(index=False))
