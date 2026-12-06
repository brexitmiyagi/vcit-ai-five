# Same five scenarios as scenarios.py, but as ranges: draw probabilities around my base weights (Dirichlet) and scale each
# scenario's rate and spread moves by 0.5x to 1.5x, 20,000 times. Reports 10th-90th percentile outcomes. Judgement, not a forecast.
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); P=pd.read_csv(os.path.join(HERE,'..','data','peer_etfs.csv')).set_index('etf')
base=np.array([0.40,0.20,0.20,0.10,0.10]); dT=np.array([0,-0.50,0.50,-0.25,-1.00]); dS=np.array([0,-0.10,0.10,0.30,1.00]); kAI=np.array([0,0,0,0.02,0.01])
rng=np.random.default_rng(11); N=20000
w=rng.dirichlet(base*30,N); sc=rng.uniform(0.5,1.5,(N,5))
def ret(e):
    y,d,ai=P.loc[e,'sec_yield'],P.loc[e,'duration'],P.loc[e,'ai_five_weight']
    credit=e!='VGIT'
    r=y-d*(dT*sc+((dS+kAI*ai)*sc if credit else 0)); return (w*r).sum(axis=1)
R={e:ret(e) for e in P.index}
for e in ['VCIT','VGIT','LQD','IGIB','SPIB']: print(f'{e}: 10th-90th pct {np.percentile(R[e],10):.1f}% to {np.percentile(R[e],90):.1f}%')
d=R['VCIT']-R['VGIT']; print(f'VCIT minus VGIT: 10th-90th {np.percentile(d,10):+.1f} to {np.percentile(d,90):+.1f} pp; VCIT ahead in {np.mean(d>0)*100:.0f}% of draws')
print(f"breakeven yield rise over 12 months: {P.loc['VCIT','sec_yield']/P.loc['VCIT','duration']*100:.0f} bp (VGIT {P.loc['VGIT','sec_yield']/P.loc['VGIT','duration']*100:.0f} bp)")
# against cash: a one-year bill bought on 3 Dec locks in its yield
BILL = 4.71
print(f"VCIT beat a {BILL}% one-year bill in {np.mean(R['VCIT']>BILL)*100:.0f}% of draws; 10th pct VCIT minus bill {np.percentile(R['VCIT']-BILL,10):+.1f} pp")
