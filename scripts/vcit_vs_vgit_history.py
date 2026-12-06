# VCIT minus VGIT total return at NAV over rolling 12-month windows, from monthly returns each fund reports in N-PORT.
# Used to calibrate the band in call 1.
import os, glob, re, numpy as np, pandas as pd
import xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
def monthly(files, cls):
    out = {}
    for f in files:
        t = ET.parse(f).getroot()
        pe = next((e.text for e in t.iter() if e.tag.endswith('repPdDate')), None)
        if pe is None: continue
        pe = pd.Timestamp(pe)
        for e in t.iter():
            if e.tag.endswith('monthlyTotReturn') and e.attrib.get('classId') == cls:
                for i in (1, 2, 3):
                    out[(pe - pd.offsets.MonthEnd(3 - i)).to_period('M') if i < 3 else pe.to_period('M')] = float(e.attrib[f'rtn{i}'])
    return pd.Series(out).sort_index()
vcit = monthly(glob.glob(D('data', 'nport', '*.xml')), 'C000080855')
vgit = monthly(glob.glob(D('data', 'nport_vgit', '*.xml')), 'C000080846')
m = pd.concat({'VCIT': vcit, 'VGIT': vgit}, axis=1).dropna()
print(f"{len(m)} months, {m.index[0]} to {m.index[-1]}")
g = (1 + m / 100).rolling(12).apply(np.prod, raw=True) - 1
diff = ((g.VCIT - g.VGIT) * 100).dropna()
print(f"{len(diff)} overlapping 12-month windows; median VCIT minus VGIT {diff.median():+.2f} pts")
for band in (0.75, 1.0, 1.25, 1.5, 2.0, 2.5):
    print(f"  within +/-{band:.2f} pts: {(diff.abs() <= band).mean()*100:.0f}%")
# non-overlapping (calendar years) for reference
y = m.groupby(m.index.year).apply(lambda x: ((1 + x / 100).prod() - 1) * 100)
y = y[m.groupby(m.index.year).size() == 12]
print('Calendar years, VCIT minus VGIT:', (y.VCIT - y.VGIT).round(2).to_dict())
diff.round(3).to_csv(D('results', 'vcit_minus_vgit_12m.csv'))

# The call centres the band on my expectation (about zero excess return), so calibrate on the spread around the centre
dev = diff - diff.median()
print(f"\nStd dev of 12-month VCIT minus VGIT: {diff.std():.2f} pts; min {diff.min():+.2f}, max {diff.max():+.2f}")
for band in (1.5, 2.0, 2.5, 3.0):
    print(f"  |deviation from median| within {band:.1f}: {(dev.abs() <= band).mean()*100:.0f}%")
