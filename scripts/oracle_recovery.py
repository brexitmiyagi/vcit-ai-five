# Oracle default recovery for senior unsecured notes. $bn. Inputs: Oracle 10-Q for the quarter to 31 Aug 2026 (and the
# same quarter a year earlier), plus the $10bn of notes sold in Nov 2026. Every assumption is printed.
import os, itertools, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); R=os.path.join(HERE,'..','results')

# 1) Legacy EBITDA margin, built from Oracle's own line-of-business margins (Q1 FY27 unless noted)
apps, software, services, hardware, oci = 4.219, 5.550, 1.414, 0.774, 7.388
cs_rev_fy26q1, cs_margin_fy26q1 = 12.907, 7.691        # cloud & software, Q1 FY26, when cloud infrastructure was 3.347 of it
hw_margin, sv_margin = 0.452, 0.445                    # Q1 FY27 hardware and services margins
rnd, gna = 2.401, 0.376                                # Q1 FY27 R&D and G&A, not in segment margins
total_rev = 19.345
legacy_rev_q = apps+software+services+hardware
cs_rate = cs_margin_fy26q1/cs_rev_fy26q1               # applied to apps+software (conservative: FY26 rate includes lower-margin infra)
contrib = (apps+software)*cs_rate + hw_margin + sv_margin
lo = (contrib - rnd - gna)*4                           # all R&D and G&A charged to the legacy businesses
hi = (contrib - (rnd+gna)*legacy_rev_q/total_rev)*4    # R&D and G&A shared by revenue
legacy_rev = legacy_rev_q*4
print(f'legacy revenue run-rate {legacy_rev:.1f}bn; cloud&software margin rate used {cs_rate:.1%}')
print(f'legacy EBITDA {lo:.1f}bn ({lo/legacy_rev:.0%}) if it carries all R&D/G&A, {hi:.1f}bn ({hi/legacy_rev:.0%}) if shared by revenue; base = midpoint {(lo+hi)/2/legacy_rev:.0%}')
base_m = (lo+hi)/2/legacy_rev

# 2) Claims
notes = 117.712+7.625+10.0
lease_recorded = 34.621+9.185
trade_other = 11.063+28.183
priority = 12.060
new_leases = 288.0
def cap(total, years=17, esc=0.0, reading='rent'):
    w=np.array([(1+esc)**t for t in range(years)]); w=w/w.sum()*total
    if reading=='rent': return 0.15*total
    yrs=min(3,max(1,0.15*years)); full=int(yrs); return w[:full].sum()+w[full]*(yrs-full)
print(f"cap on $288bn: 'rent' reading {cap(288):.1f}bn; 'time' reading flat rent {cap(288,reading='time'):.1f}bn, with 3% escalators {cap(288,esc=0.03,reading='time'):.1f}bn")

def pv(total, years=17, r=0.08):  # present value of level rent, used when a lease is assumed and paid in full
    a=total/years; return a*(1-(1+r)**-years)/r

def recovery(margin, mult, salvage, case, openai_share=0.5):
    ev = legacy_rev*margin*mult + 127.845*salvage
    pri = priority; pool = notes+trade_other
    if case=='none_started':   pool += lease_recorded
    elif case=='all_capped':   pool += lease_recorded + cap(new_leases)
    elif case=='all_in_full':  pool += lease_recorded + new_leases
    elif case=='keep_nonopenai_neutral':   # kept sites earn their rent; OpenAI-linked half rejected and capped
        pool += cap(new_leases*openai_share)
    elif case=='keep_nonopenai_drag':      # kept sites (recorded + non-OpenAI half) paid in full ahead, no offsetting value
        pri += lease_recorded + pv(new_leases*(1-openai_share)); pool += cap(new_leases*openai_share)
    return max(0,min(1,(ev-pri)/pool))
cases=['none_started','all_capped','all_in_full','keep_nonopenai_neutral','keep_nonopenai_drag']
print('\nbase case (derived margin, 8x, no hardware value):')
for c in cases: print(f'  {c}: {recovery(base_m,8,0,c):.0%}')
rows=[(m,x,s,c,recovery(m,x,s,c)) for m,x,s,c in itertools.product([lo/legacy_rev,base_m,hi/legacy_rev],[6,8,10],[0,0.25],cases)]
G=pd.DataFrame(rows,columns=['margin','multiple','hw_salvage','case','recovery']); G.to_csv(os.path.join(R,'oracle_recovery_grid.csv'),index=False)
print('\nrange by case (all margins, multiples, salvage):'); print(G.groupby('case').recovery.describe()[['min','50%','max']].round(2))

# 3) The 2050 bond and CDS, for context (market-implied, not real-world, odds)
def px(c,y,yrs):
    n=int(round(yrs*2)); return sum(c/2/(1+y/2)**k for k in range(1,n+1))+100/(1+y/2)**n
p50=px(3.60,0.08729,2050.25-2026.93); print(f'\n3.60% 2050 at 8.729% (4 Dec, Tradeweb via press) = {p50:.1f}')
print(f'CDS 384.87bp with 40% recovery -> market-implied annual default intensity {0.038487/0.6:.1%}')

# What a default would cost VCIT, case by case, from its Oracle bonds on 31 Oct 2026.
# The bonds are already marked at their price, so the loss is (price - recovery) / price on that weight.
hs = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'holding_spreads.csv.gz'))
orcl = hs[(hs.period == '2026-10-31') & hs.issuer.str.upper().str.contains('ORACLE')]
w, avg_px = orcl.pctVal.sum(), (orcl.price * orcl.valUSD).sum() / orcl.valUSD.sum()
print(f'\nVCIT Oracle bonds 31 Oct: {w:.2f}% of the fund, value-weighted price {avg_px:.1f}')
for c in cases:
    r = recovery(base_m, 8, 0, c)
    print(f'  {c}: recovery {r:.0%} -> cost to VCIT {w * (avg_px / 100 - r) / (avg_px / 100):.2f}% of NAV')
