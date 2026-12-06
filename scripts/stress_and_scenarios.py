# What moves VCIT's next 12 months: the AI five, the rest of the fund, or Treasuries. Linear, no convexity.
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,'..','results')
A=pd.read_csv(os.path.join(R,'ai_five_vs_rest.csv')); a=A[A.period=='2026-10-31'].set_index('ai')
w_ai=a.weight_pct['AI five']/100; w_rest=a.weight_pct['Rest of fund']/100
y=5.98; D=5.9          # Vanguard: 30-day SEC yield 3 Dec 2026, average duration 31 Oct 2026
print('weights AI %.2f%% rest %.2f%%'%(w_ai*100,w_rest*100))
print('AI five +100bp alone: %.2f%% of NAV'%(-D*w_ai*1.00))
print('AI five +200bp alone: %.2f%% of NAV'%(-D*w_ai*2.00))
print('rest +46bp (avg after tight starts): %.2f%%'%(-D*w_rest*0.46))
print('rest +28bp (median after tight starts): %.2f%%'%(-D*w_rest*0.28))
print('Treasuries +100bp: %.2f%%'%(-D*1.0))
rows=[]
for dt in [-1.0,-0.5,0,0.5,1.0]:
    r={'Treasury move':f'{dt*100:+.0f} bp'}
    for ds,lab in [(-0.15,'Spreads -15 bp'),(0,'Spreads flat'),(0.28,'Spreads +28 bp'),(0.46,'Spreads +46 bp')]:
        r[lab]=round(y-D*(dt+ds),1)
    rows.append(r)
G=pd.DataFrame(rows); print(G.to_string(index=False)); G.to_csv(os.path.join(R,'scenario_grid.csv'),index=False)
vgit_y,vgit_D=4.88,4.8
print('VGIT, Treasuries flat: %.2f%%; VCIT Treasuries flat, spreads +28: %.2f%%; +46: %.2f%%'%(vgit_y,y-D*0.28,y-D*0.46))
print('spread widening that erases VCIT yield edge over VGIT (Treasuries flat): %.0f bp'%((y-vgit_y)/D*100))
