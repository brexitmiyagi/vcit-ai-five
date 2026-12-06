# From every VCIT N-PORT: monthly money in and out (sales, redemptions), monthly return, and the fund's own
# reported rate (DV01) and credit-spread (CS01) sensitivities, split investment grade vs non-investment grade.
import os, glob, xml.etree.ElementTree as ET, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); R=os.path.join(HERE,'..','results'); os.makedirs(R,exist_ok=True)
st=lambda t:t.split('}',1)[-1]
rows=[]; risk=[]
for f in sorted(glob.glob(os.path.join(D,'nport','*.xml'))):
    per=pd.Timestamp(os.path.basename(f)[:-4]); root=ET.parse(f).getroot()
    el={}
    for e in root.iter(): el.setdefault(st(e.tag),[]).append(e)
    na=float(el['netAssets'][0].text)
    def bsum(tag):
        e=el.get(tag)
        return sum(float(v) for k,v in e[0].attrib.items() if k.startswith('period')) if e else None
    risk.append({'period':per.date(),'net_assets_bn':na/1e9,'dv01_m':-bsum('intrstRtRiskdv01')/1e6 if el.get('intrstRtRiskdv01') else None,
                 'cs01_ig_m':-bsum('creditSprdRiskInvstGrade')/1e6,'cs01_nonig_m':-bsum('creditSprdRiskNonInvstGrade')/1e6})
    ret=[e for e in el['monthlyTotReturn'] if e.attrib['classId']=='C000080855'][0].attrib
    for i in (1,2,3):
        fl=el[f'mon{i}Flow'][0].attrib
        m=(per - pd.offsets.MonthEnd(3-i)).date()
        rows.append({'month':m,'sales_bn':float(fl['sales'])/1e9,'redemptions_bn':float(fl['redemption'])/1e9,'reinvest_bn':float(fl.get('reinvestment',0))/1e9,'etf_return_pct':float(ret[f'rtn{i}'])})
F=pd.DataFrame(rows).drop_duplicates('month').sort_values('month'); F['net_bn']=F.sales_bn+F.reinvest_bn-F.redemptions_bn
K=pd.DataFrame(risk).sort_values('period')
K['spread_dur_yrs']=K.cs01_ig_m/(K.net_assets_bn*1e3)*1e4/1e2  # CS01 per $ x 10,000
K['nonig_share_of_cs01_pct']=K.cs01_nonig_m/(K.cs01_ig_m+K.cs01_nonig_m)*100
F.to_csv(os.path.join(R,'monthly_flows.csv'),index=False); K.to_csv(os.path.join(R,'fund_risk.csv'),index=False)
print(K.round(3).to_string(index=False))
F['year']=pd.to_datetime(F.month).dt.year
print(F.groupby('year')[['sales_bn','redemptions_bn','net_bn']].sum().round(2).to_string())
print('months covered',F.month.min(),F.month.max(),len(F))
