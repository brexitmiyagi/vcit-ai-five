# How much of VCIT is lent to the five hyperscalers, and what spread those bonds pay vs the rest of the fund.
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R=os.path.join(HERE,'..','results'); os.makedirs(R,exist_ok=True)
S=pd.read_csv(os.path.join(D,'holding_spreads.csv.gz'))
five={'ORACLE':'Oracle','META PLATFORMS':'Meta','ALPHABET':'Alphabet','AMAZONCOM':'Amazon','MICROSOFT':'Microsoft'}
S['grp']=S.issuer.map(lambda n: next((v for k,v in five.items() if str(n).startswith(k)),'Rest'))
S['ai']=np.where(S.grp=='Rest','Rest of fund','AI five')
tot=S.groupby('period').valUSD.sum()
def agg(g): return pd.Series({'value_bn':g.valUSD.sum()/1e9,'spread_bp':np.average(g.spread_bp,weights=g.valUSD),'yrs':np.average(g.yrs,weights=g.valUSD),'bonds':len(g)})
A=S.groupby(['period','ai']).apply(agg).reset_index()
A['weight_pct']=A.apply(lambda r: r.value_bn*1e9/tot[r.period]*100,axis=1)
print(A.round(2).to_string())
I=S[S.grp!='Rest'].groupby(['period','grp']).apply(agg).reset_index()
I['weight_pct']=I.apply(lambda r: r.value_bn*1e9/tot[r.period]*100,axis=1)
print(I.pivot(index='period',columns='grp',values='spread_bp').round(0).to_string())
print(I.pivot(index='period',columns='grp',values='weight_pct').round(2).to_string())
A.to_csv(os.path.join(R,'ai_five_vs_rest.csv'),index=False); I.to_csv(os.path.join(R,'ai_five_by_issuer.csv'),index=False)
# contribution of the AI five to the fund's value-weighted spread
for p in ['2025-08-31','2026-08-31','2026-10-31']:
    a=A[(A.period==p)].set_index('ai')
    w=a.weight_pct/100; fund=(w*a.spread_bp).sum()/w.sum()
    print(p,'fund spread',round(fund,1),'AI five share of spread',round((w['AI five']*a.spread_bp['AI five'])/(w*a.spread_bp).sum()*100,1),'%')
