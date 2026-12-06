# Do VCIT's monthly flows respond to how much credit pays? Correlation of monthly net flows with the Baa minus 10y gap.
import os, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,'..','results')
F=pd.read_csv(os.path.join(R,'monthly_flows.csv'),parse_dates=['month']).set_index('month')
b=pd.read_csv(os.path.join(R,'baa_10y_monthly.csv'),index_col=0,parse_dates=True).iloc[:,0]
d=pd.DataFrame({'flow':F.net_bn,'gap':b}).dropna()
print(f'{len(d)} months, correlation of monthly net flow with Baa gap: {d.flow.corr(d.gap):.2f}')
