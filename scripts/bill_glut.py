# Bills outstanding (Treasury Monthly Statement of the Public Debt, FiscalData) against the bill premium over fed funds.
import os, json, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
d = pd.DataFrame(json.load(open(D('data', 'treasury', 'mspd_table1.json')))['data'])
d = d[d.security_type_desc == 'Marketable'].copy(); d['v'] = pd.to_numeric(d.total_mil_amt, errors='coerce') / 1e6
d['record_date'] = pd.to_datetime(d.record_date)
p = d.pivot_table(index='record_date', columns='security_class_desc', values='v', aggfunc='sum')
p['marketable'] = p.sum(axis=1); p['bill_share'] = p.Bills / p.marketable * 100
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
prem = (fred('DGS1MO') - fred('DFF')).dropna() * 100
dec = pd.to_datetime(pd.read_csv(D('data', 'fomc', 'decision_dates.csv')).decision_date)
clean = prem[[not ((dec > x) & (dec <= x + pd.Timedelta(days=31))).any() for x in prem.index]]
cm = clean.resample('ME').mean()
M = pd.concat([p[['Bills', 'bill_share']], cm.rename('clean_premium_bp')], axis=1).dropna()
M.index = M.index.to_period('M')
print(M.tail(14).round(2).to_string())
last = p.iloc[-1]; yago = p.loc[p.index <= p.index[-1] - pd.DateOffset(years=1)].iloc[-1]
print(f"\nBills outstanding {p.index[-1].date()}: ${last.Bills:.2f}tn, {last.bill_share:.1f}% of marketable debt "
      f"(a year earlier ${yago.Bills:.2f}tn, {yago.bill_share:.1f}%); bill share percentile since 2009: {(p.bill_share < last.bill_share).mean()*100:.0f}th")
c12 = clean['2009':]
print(f"Clean premium: latest monthly avg {cm.dropna().iloc[-1]:.0f} bp; percentile of 2026 average vs monthly history since 2009: "
      f"{(cm['2009':] < cm['2026'].mean()).mean()*100:.0f}th; median since 2009 {cm['2009':].median():.0f} bp")
M2 = M['2016':]
print(f"Correlation of monthly bill share with clean premium, 2016+: {M2.bill_share.corr(M2.clean_premium_bp):.2f}")
M.round(3).to_csv(D('results', 'bill_glut.csv'))

# Better test: monthly changes, and repo pressure (SOFR minus fed funds) as the alternative explanation
sofr = fred('SOFR'); eff = fred('DFF')
rp = ((sofr - eff.reindex(sofr.index)).dropna() * 100).resample('ME').mean()
rp.index = rp.index.to_period('M')
Z = pd.concat([M, rp.rename('sofr_minus_effr_bp')], axis=1).dropna()
dZ = Z.diff().dropna()
X = np.column_stack([np.ones(len(dZ)), dZ.bill_share, dZ.sofr_minus_effr_bp]); yv = dZ.clean_premium_bp.values
b, *_ = np.linalg.lstsq(X, yv, rcond=None); e = yv - X @ b; se = np.sqrt(np.diag(e @ e / (len(yv) - 3) * np.linalg.inv(X.T @ X)))
print(f"\nMonthly changes, {dZ.index[0]} to {dZ.index[-1]} ({len(dZ)} months):")
print(f"  change in clean premium = {b[0]:+.1f} + {b[1]:.1f} x change in bill share (pts) [t {b[1]/se[1]:.1f}] + {b[2]:.2f} x change in SOFR-EFFR (bp) [t {b[2]/se[2]:.1f}]")
print(f"  simple correlations of changes: bill share {dZ.bill_share.corr(dZ.clean_premium_bp):.2f}, SOFR-EFFR {dZ.sofr_minus_effr_bp.corr(dZ.clean_premium_bp):.2f}")
print(f"  SOFR minus EFFR: latest monthly {rp.iloc[-1]:.0f} bp, 2026 average {rp['2026'].mean():.0f} bp, median since 2018 {rp.median():.0f} bp")
print(Z.tail(8).round(1).to_string())
