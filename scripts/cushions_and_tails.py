# The two cushions, the market-wide spread tail, and what past hiking years cost VCIT.
import os, glob, numpy as np, pandas as pd
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__))
D = lambda *p: os.path.join(HERE, '..', *p)

VCIT_YLD, VCIT_DUR, VGIT_YLD = 5.98, 5.9, 4.88   # Vanguard pages, 3 Dec 2026
def fred(s):
    x = pd.read_csv(D('data', 'fred2', s + '.csv'))
    x.columns = ['date', 'v']; x['v'] = pd.to_numeric(x['v'], errors='coerce')
    x['date'] = pd.to_datetime(x['date']); return x.dropna().set_index('date')['v']
def on(s, d): return fred(s)[:d].iloc[-1]

bill1, bill6 = on('DGS1', '2026-12-03'), on('DGS6MO', '2026-12-03')
print(f"1-year bill {bill1:.2f}%, 6-month {bill6:.2f}% on 3 Dec")
print(f"Rates cushion: {VCIT_YLD/VCIT_DUR*100:.0f} bp (VGIT about the same)")
print(f"VCIT over 1-year bill: {VCIT_YLD-bill1:.2f} pts -> covers {(VCIT_YLD-bill1)/VCIT_DUR*100:.0f} bp of yield rise")
print(f"VCIT over VGIT: {VCIT_YLD-VGIT_YLD:.2f} pts -> covers {(VCIT_YLD-VGIT_YLD)/VCIT_DUR*100:.0f} bp of spread widening")
print(f"VGIT over 1-year bill: {VGIT_YLD-bill1:.2f} pts")

# market-wide spread tail from VCIT's own quarter-ends
h = pd.read_csv(D('results', 'vcit_spread_history.csv'), parse_dates=['period']).set_index('period')['spread_bp']
q = h[h.index <= '2026-08-31']            # regular quarter-ends
chg = (q.shift(-4) - q).dropna()          # 12-month changes
print(f"\n{len(chg)} overlapping 12-month windows since Nov 2019")
print(f"widened more than 19 bp in {(chg>18.6).sum()} ({(chg>18.6).mean()*100:.0f}%); median change {chg.median():+.1f} bp; worst {chg.max():+.1f} bp")
print(chg.round(1).to_string())
now = h.iloc[-1]; carry_m = VCIT_YLD/12
for lab, lvl in [('back to the Aug 2022 level', h['2022-08-31']), ('back to the May 2020 high', h['2020-05-31']),
                 ('worst 12-month widening in the series', now + chg.max())]:
    loss = (lvl-now)/100*VCIT_DUR
    print(f"{lab}: {lvl:.1f} bp (+{lvl-now:.0f}), price hit ~{loss:.1f}% = {loss/carry_m:.0f} months of carry")

# hiking years: prospectus bar chart (NAV, calendar year) and an N-PORT cross-check for 2022
pros = {2018: -1.75, 2022: -14.05}   # 497K summary prospectus, 30 Jun 2026, ETF shares at NAV
rets = {}
for f in sorted(glob.glob(D('data', 'nport', '*.xml'))):
    t = ET.parse(f).getroot(); ns = {'n': t.tag.split('}')[0].strip('{')}
    pe = pd.Timestamp(os.path.basename(f)[:10])
    for e in t.iter():
        if e.tag.endswith('monthlyTotReturn') and e.attrib.get('classId') == 'C000080855':
            for i in (1, 2, 3):
                m = (pe - pd.offsets.MonthEnd(3 - i)) if i < 3 else pe
                rets[m.to_period('M')] = float(e.attrib[f'rtn{i}'])
r = pd.Series(rets).sort_index()
y22 = (1 + r[[p for p in r.index if p.year == 2022]] / 100).prod() - 1
print(f"\n2022 from N-PORT monthly returns: {y22*100:.2f}% ({sum(p.year==2022 for p in r.index)} months); prospectus {pros[2022]}%")
for y in (2018, 2022):
    s, e = f'{y-1}-12-31', f'{y}-12-31'
    print(f"{y}: VCIT {pros[y]:+.2f}% | Fed upper bound {on('DFEDTARU', s):.2f}->{on('DFEDTARU', e):.2f} | "
          f"7-year Treasury {on('DGS7', s):.2f}->{on('DGS7', e):.2f} | 1-year bill at start {on('DGS1', s):.2f}%")
# VCIT's own yield going into 2022, value-weighted from the Nov 2021 N-PORT marks
hs = pd.read_csv(D('data', 'holding_spreads.csv.gz'))
for per in ['2021-11-30', '2026-08-31', '2026-10-31']:
    x = hs[hs.period == per]; print(f"VCIT book yield {per}: {(x.ytm*x.valUSD).sum()/x.valUSD.sum():.2f}% (value-weighted YTM)")
print(f"Now: ICE 5-7y corp effective yield {on('BAMLC3A0C57YEY','2026-12-03'):.2f}%, 7-10y {on('BAMLC4A0C710YEY','2026-12-03'):.2f}%")
