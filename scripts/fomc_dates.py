# FOMC decision dates (last day of each meeting, plus unscheduled moves) from the Fed's calendar pages, 2009-2026.
import os, re, html, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); D = lambda *p: os.path.join(HERE, '..', *p)
MON = {m: i for i, m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'], 1)}
MON.update({'Jan':1,'Feb':2,'Mar':3,'Apr':4,'Jun':6,'Jul':7,'Aug':8,'Sep':9,'Sept':9,'Oct':10,'Nov':11,'Dec':12})
def clean(f): t = html.unescape(re.sub(r'<[^>]+>', ' ', open(f, encoding='utf-8', errors='ignore').read())); return re.sub(r'\s+', ' ', t)
dates = set()
for y in range(2009, 2021):
    t = clean(D('data', 'fomc', f'hist{y}.htm'))
    M = r'(January|February|March|April|May|June|July|August|September|October|November|December)'
    for m, d1, m2, d2, kind in re.findall(M + r'\s+(\d{1,2})(?:-' + M + r'?\s*(\d{1,2}))?\s+(Meeting|\(unscheduled\))', t):
        dates.add(pd.Timestamp(y, MON[m2 or m], int(d2 or d1)))
t = clean(D('data', 'fomc', 'calendars.htm'))
for y in range(2021, 2027):
    i = t.find(f'{y} FOMC Meetings'); j = t.find(f'{y-1} FOMC Meetings'); seg = t[i:j if j > i else None]
    for m1, m2, d1, d2 in re.findall(r'\b(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*(?:/(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)?\s+(\d{1,2})(?:-(\d{1,2}))?\*?\s+(?:\(|Statement|Minutes|Press|Projection|unscheduled|notation|\*|$|\d{4} FOMC)', seg + ' '):
        mm = MON[m2] if m2 else MON[m1]; dd = int(d2 or d1)
        dates.add(pd.Timestamp(y, mm, dd))
# three meetings that span two months and slip past the pattern above (same Fed pages)
dates |= {pd.Timestamp('2017-02-01'), pd.Timestamp('2017-11-01'), pd.Timestamp('2018-08-01')}
s = pd.Series(sorted(dates), name='decision_date'); s.to_csv(D('data', 'fomc', 'decision_dates.csv'), index=False)
print(len(s)); print(s.groupby(s.dt.year).size().to_dict()); print(s[s.dt.year >= 2025].dt.date.tolist())
