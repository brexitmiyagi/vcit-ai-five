# Telecom, cable, towers and SpaceX bonds inside VCIT, bond by bond, May / Aug / Oct 2026, plus Skydance's entry.
import os, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
h = pd.read_csv(D('data', 'holding_spreads.csv.gz'))
groups = {'Wireless carriers': 'VERIZON|^ATT INC|TMOBILE', 'Cable': 'COMCAST|CHARTER', 'Towers': 'AMERICAN TOWER|CROWN CASTLE|SBA COMM',
          'Canada telecom': 'ROGERS|BELL TEL', 'SpaceX': 'SPACE EXPLORATION', 'Skydance (Paramount)': 'SKYDANCE'}
def wavg(g, c): return (g[c] * g.valUSD).sum() / g.valUSD.sum()
rows = []
for name, pat in groups.items():
    for p in ['2026-05-31', '2026-08-31', '2026-10-31']:
        g = h[(h.period == p) & h.issuer.str.upper().str.contains(pat, regex=True)]
        if len(g): rows.append((name, p, round(g.pctVal.sum(), 2), round(wavg(g, 'spread_bp'), 1), round(wavg(g, 'price'), 2), len(g)))
T = pd.DataFrame(rows, columns=['group', 'period', 'weight_pct', 'spread_bp', 'avg_price', 'bonds'])
print(T.to_string(index=False)); T.to_csv(D('results', 'connectivity_bonds.csv'), index=False)
a, b = h[h.period == '2026-08-31'], h[h.period == '2026-10-31']
fund = wavg(b, 'spread_bp') - wavg(a, 'spread_bp')
pat = '|'.join(v for k, v in groups.items() if k != 'Skydance (Paramount)')
ga, gb = a[a.issuer.str.upper().str.contains(pat)], b[b.issuer.str.upper().str.contains(pat)]
contrib = gb.valUSD.sum() / b.valUSD.sum() * wavg(gb, 'spread_bp') - ga.valUSD.sum() / a.valUSD.sum() * wavg(ga, 'spread_bp')
print(f"\nFund spread Aug->Oct: {fund:+.1f} bp; connectivity group (ex Skydance) weight {gb.valUSD.sum()/b.valUSD.sum()*100:.1f}%, contribution about {contrib:+.1f} bp")
sk = b[b.issuer.str.upper().str.contains('SKYDANCE')]
print(f"Skydance: first held at 31 Oct, {len(sk)} bonds, {sk.pctVal.sum():.2f}% of fund, spread {wavg(sk,'spread_bp'):.0f} bp, price {wavg(sk,'price'):.2f}")

# Same bonds at both dates (matched on issuer, maturity and coupon), so new issues entering the fund don't drive the result
def key(df): return df.issuer.str.upper().str.strip() + '|' + df.maturity.astype(str) + '|' + df.coupon.round(3).astype(str)
A = a.assign(k=key(a)).groupby('k').agg(s=('spread_bp', 'mean'), v=('valUSD', 'sum'), issuer=('issuer', 'first'))
B = b.assign(k=key(b)).groupby('k').agg(s=('spread_bp', 'mean'), v=('valUSD', 'sum'))
P = A.join(B, lsuffix='_aug', rsuffix='_oct', how='inner')
print(f"\nSame-bond panel Aug->Oct: {len(P)} bonds held at both dates")
def panel(pat, lab):
    g = P[P.issuer.str.upper().str.contains(pat, regex=True)]
    if len(g): print(f"  {lab:20s} {len(g):3d} bonds: {(g.s_aug*g.v_oct).sum()/g.v_oct.sum():6.1f} -> {(g.s_oct*g.v_oct).sum()/g.v_oct.sum():6.1f} bp ({((g.s_oct-g.s_aug)*g.v_oct).sum()/g.v_oct.sum():+.1f})")
for name, pat in groups.items(): panel(pat, name)
panel('ORACLE|META PLATFORMS|ALPHABET|AMAZONCOM|MICROSOFT', 'AI five')
allpat = '|'.join(groups.values()) + '|ORACLE|META PLATFORMS|ALPHABET|AMAZONCOM|MICROSOFT|NVIDIA|BROADCOM'
rest = P[~P.issuer.str.upper().str.contains(allpat, regex=True)]
print(f"  {'Rest of fund':20s} {len(rest):3d} bonds: {(rest.s_aug*rest.v_oct).sum()/rest.v_oct.sum():6.1f} -> {(rest.s_oct*rest.v_oct).sum()/rest.v_oct.sum():6.1f} bp ({((rest.s_oct-rest.s_aug)*rest.v_oct).sum()/rest.v_oct.sum():+.1f})")
