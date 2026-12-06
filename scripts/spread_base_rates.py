# Moody's Baa minus 10y Treasury since 2000: where today sits, and what happened 12 months after tight starts.
import os, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R=os.path.join(HERE,'..','results')
def L(s):
    x=pd.read_csv(os.path.join(D,s+'.csv')); x.columns=['d','v']; x['d']=pd.to_datetime(x['d']); x['v']=pd.to_numeric(x['v'],errors='coerce'); return x.dropna().set_index('d')['v']
baa,t10=L('DBAA'),L('DGS10'); sp=(baa-t10).dropna()['2000':]
now=sp.iloc[-1]; print('latest',sp.index[-1].date(),'Baa',baa.iloc[-1],'10y',t10.iloc[-1],'spread',round(now,2))
print('share of days since 2000 tighter than now: %.1f%%'%((sp<now).mean()*100), '| median since 2000: %.2f'%sp.median())
pre=t10[:'2025-12-31']; print('10y last at or above %.2f before 2026: %s'%(t10.iloc[-1],pre[pre>=t10.iloc[-1]].index[-1].date()))
m=sp.resample('ME').last(); fwd=(m.shift(-12)-m)*100; q=m.quantile(0.10)
f=fwd[m<=q].dropna()
print('bottom-decile month-ends (<= %.2f): %d starts, years %s'%(q,len(f),sorted(set(f.index.year))))
print('12m later: mean %+.0f bp, median %+.0f bp, widened >=20bp %.0f%%, tightened %.0f%%'%(f.mean(),f.median(),(f>=20).mean()*100,(f<0).mean()*100))
a=fwd.dropna(); print('all starts: mean %+.0f bp, tightened %.0f%%'%(a.mean(),(a<0).mean()*100))
out=pd.DataFrame({'baa_minus_10y':sp}); out.resample('ME').last().to_csv(os.path.join(R,'baa_10y_monthly.csv'))
