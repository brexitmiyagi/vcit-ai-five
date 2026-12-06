# Longer test: Survey of Professional Forecasters (Philadelphia Fed) median 3-month bill forecast four quarters ahead,
# against the forward 3-month rate the Treasury curve implied at survey time, against what the bill actually averaged.
import os, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def fred(f):
    x = pd.read_csv(D('data', 'fred2', f + '.csv')); x.columns = ['d', 'v']; x.v = pd.to_numeric(x.v, errors='coerce')
    x.d = pd.to_datetime(x.d); return x.dropna().set_index('d').v
spf = pd.read_excel(D('data', 'spf', 'Median_TBILL_Level.xlsx'))
TEN = [(0.25, 'DGS3MO_long'), (0.5, 'DGS6MO_long'), (1, 'DGS1_long'), (2, 'DGS2_long')]
curve = pd.concat({k: fred(s) for k, s in TEN}, axis=1, sort=True).ffill().dropna()
tb3 = fred('TB3MS')                                   # 3-month bill, secondary market, discount basis, monthly
n_m = tb3.groupby(tb3.index.to_period('Q')).size()
real_q = tb3.groupby(tb3.index.to_period('Q')).mean()[n_m == 3]   # complete quarters only
def bey_to_discount(b):                               # bond-equivalent to discount basis for a 91-day bill
    b = b / 100; return 100 * 360 * b / (365 + 91 * b)
rows = []
for _, r in spf.iterrows():
    if pd.isna(r.TBILL6): continue
    q = pd.Period(year=int(r.YEAR), quarter=int(r.QUARTER), freq='Q')
    survey = q.start_time + pd.DateOffset(months=1, days=14)          # surveys close mid-quarter
    if survey < curve.index[0] or survey > curve.index[-1]: continue
    target = q + 4
    if target not in real_q.index: continue
    y = curve[:survey].iloc[-1].values; tn = np.array([k for k, _ in TEN]); yat = lambda h: np.interp(h, tn, y)
    a = (target.start_time - survey).days / 365.25; b = (target.end_time - survey).days / 365.25
    fwd = (b * yat(b) - a * yat(a)) / (b - a)
    rows.append((str(q), r.TBILL6, bey_to_discount(fwd), real_q[target]))
X = pd.DataFrame(rows, columns=['survey_quarter', 'spf', 'curve', 'realised'])
X['spf_miss'] = X.spf - X.realised; X['curve_miss'] = X.curve - X.realised
X.round(3).to_csv(D('results', 'forecasters_vs_curve.csv'), index=False)
print(f"{len(X)} surveys, {X.survey_quarter.iloc[0]} to {X.survey_quarter.iloc[-1]}; outcome = 3-month bill average four quarters later")
print(f"Mean absolute miss: forecasters {X.spf_miss.abs().mean():.2f} pts, curve {X.curve_miss.abs().mean():.2f}; curve closer {(X.curve_miss.abs() < X.spf_miss.abs()).mean()*100:.0f}%")
print(f"Mean miss (bias): forecasters {X.spf_miss.mean():+.2f}, curve {X.curve_miss.mean():+.2f}")
# one survey per year (Q4) to limit overlap, and the gap regression
Y = X[X.survey_quarter.str.endswith('Q4')]
xg, yg = (Y.curve - Y.spf).values, (Y.realised - Y.spf).values
A = np.column_stack([np.ones(len(xg)), xg]); bb, *_ = np.linalg.lstsq(A, yg, rcond=None); e = yg - A @ bb
se = np.sqrt(np.diag(e @ e / (len(xg) - 2) * np.linalg.inv(A.T @ A)))
print(f"  intercept {bb[0]:+.2f} (95% band {bb[0]-2*se[0]:+.2f} to {bb[0]+2*se[0]:+.2f})")
print(f"Q4 surveys only ({len(Y)}): curve closer {(Y.curve_miss.abs() < Y.spf_miss.abs()).sum()} of {len(Y)}; "
      f"slope of (realised - forecasters) on (curve - forecasters) {bb[1]:.2f} (95% band {bb[1]-2*se[1]:.2f} to {bb[1]+2*se[1]:.2f})")
for lab, m in [('curve 25bp+ above forecasters', X.curve - X.spf >= 0.25), ('curve 25bp+ below forecasters', X.curve - X.spf <= -0.25)]:
    s = X[m]; print(f"{lab}: {len(s)} surveys; curve closer in {(s.curve_miss.abs() < s.spf_miss.abs()).mean()*100:.0f}%; mean (realised - curve) {(s.realised - s.curve).mean():+.2f}")
lo, hi = X[['spf', 'curve']].min(axis=1), X[['spf', 'curve']].max(axis=1)
print(f"Outcome outside the forecasters-to-curve range: {(((X.realised < lo) | (X.realised > hi)).mean()*100):.0f}% of surveys")

# today: the 2026Q4 survey's forecast for 2027Q4 against the curve on the survey date
r = spf[(spf.YEAR == 2026) & (spf.QUARTER == 4)].iloc[0]; q = pd.Period('2026Q4'); survey = q.start_time + pd.DateOffset(months=1, days=14)
y = curve[:survey].iloc[-1].values; tn = np.array([k for k, _ in TEN]); yat = lambda h: np.interp(h, tn, y)
tg = q + 4; a = (tg.start_time - survey).days / 365.25; b = (tg.end_time - survey).days / 365.25
fwd = bey_to_discount((b * yat(b) - a * yat(a)) / (b - a))
print(f"\n2026Q4 survey (curve as of {curve[:survey].index[-1].date()}): forecasters {r.TBILL6:.2f}% for 2027Q4, curve {fwd:.2f}%, gap {fwd - r.TBILL6:+.2f}")
print(f"Fitted outcome from the Q4 regression: {r.TBILL6 + bb[0] + bb[1]*(fwd - r.TBILL6):.2f}%")
