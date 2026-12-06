# Twelve-month return scenarios for VCIT and peers: carry (SEC yield) minus duration x (change in Treasury yield + change in spread).
# AI-stress spread move scales with each fund's AI-five weight. Probabilities and moves are my assumptions; edit and rerun.
import os, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); P=pd.read_csv(os.path.join(HERE,'..','data','peer_etfs.csv'))
S=[  # name, probability, Treasury move (pp), base spread move (pp), extra spread per 1% AI-five weight (pp)
 ('Base: Fed hikes as priced, spreads flat',0.40, 0.00,0.00,0.000),
 ('Fed delivers less than priced, soft landing',0.20,-0.50,-0.10,0.000),
 ('Inflation sticks, Fed hikes beyond the strip',0.20, 0.50,0.10,0.000),
 ('AI credit stress: Oracle to junk at two agencies',0.10,-0.25,0.30,0.020),
 ('Recession',0.10,-1.00,1.00,0.010)]
out=[]
for _,e in P.iterrows():
    credit = e.etf!='VGIT'
    rets=[e.sec_yield - e.duration*(dt + (ds + k*e.ai_five_weight if credit else 0)) for _,p,dt,ds,k in S]
    out.append([e.etf]+[round(r,2) for r in rets]+[round(sum(r*s[1] for r,s in zip(rets,S)),2)])
T=pd.DataFrame(out,columns=['etf']+[s[0] for s in S]+['probability-weighted'])
print('probabilities:',[s[1] for s in S]); print(T.set_index('etf').T.to_string())
T.to_csv(os.path.join(HERE,'..','results','scenarios.csv'),index=False)
