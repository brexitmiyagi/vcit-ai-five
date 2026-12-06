# Who owns Oracle's bonds among US mutual funds and ETFs, mid-2025 vs mid-2026.
# Input: SEC's quarterly Form N-PORT data sets (every registered fund's holdings), filtered to bonds
# with CUSIPs from the AI five. 2025q3 and 2026q3 are the sets SEC published for filings made Jul-Sep of
# each year, so most funds are as of June. One row per holding, latest report per fund series.
# Get the raw zips here: https://www.sec.gov/data-research/sec-markets-data/form-n-port-data-sets
import os, numpy as np, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
ORACLE_NOTES={'2025q3':85.297+7.271,'2026q3':122.342+7.199}  # $bn, long-term + current notes, 31 May 2025 and 31 May 2026 10-Ks
CAPGROUP=r'AMERICAN FUNDS|AMERICAN BALANCED|FUND OF AMERICA|CAPITAL GROUP|AMERICAN HIGH.INCOME|CAPITAL WORLD|CAPITAL INCOME BUILDER'
def load(s):
    X=pd.read_csv(os.path.join(D,f'nport_bulk_ai_five_{s}.csv')); X=X[X.PAYOFF_PROFILE=='Long']
    n=X.SERIES_NAME.fillna('').str.upper()
    passive=n.str.contains('INDEX')|(n.str.contains('ETF')&n.str.contains('ISHARES|SPDR|SCHWAB|VANGUARD'))
    X['type']=np.select([n.str.contains('HIGH YIELD|HIGH INCOME'),passive],['high-yield funds','index funds and ETFs'],'active funds')
    X['capgroup']=X.REGISTRANT_NAME.fillna('').str.upper().str.contains(CAPGROUP)|n.str.contains(CAPGROUP)
    return X
out=[]
for s in ['2025q3','2026q3']:
    X=load(s); O=X[X.iss=='Oracle']; tot=O.bal.sum()/1e9
    print(f'\n{s}: Oracle bonds held by US funds ${tot:.2f}bn par, {O.SERIES_NAME.nunique()} funds, {tot/ORACLE_NOTES[s]*100:.1f}% of Oracle notes')
    print('  by type $bn:',(O.groupby('type').bal.sum()/1e9).round(2).to_dict())
    hy=O[O.type=='high-yield funds']; print(f'  high-yield funds holding Oracle: {hy.SERIES_NAME.nunique()}')
    print(f'  Capital Group funds: ${O[O.capgroup].bal.sum()/1e9:.2f}bn')
    print(f'  all AI five bonds held by US funds: ${X.bal.sum()/1e9:.2f}bn')
    out.append(O.groupby('SERIES_NAME').bal.sum().rename(s))
d=pd.concat(out,axis=1).fillna(0); d['change']=d['2026q3']-d['2025q3']
inc=d.change.sum()/1e9; notes_inc=ORACLE_NOTES['2026q3']-ORACLE_NOTES['2025q3']
print(f'\nincrease ${inc:.2f}bn vs Oracle notes up ${notes_inc:.2f}bn: funds took {inc/notes_inc*100:.1f}% of the net new notes')
cg=load('2026q3'); cg=cg[(cg.iss=='Oracle')&cg.capgroup].bal.sum()/1e9; cg0=load('2025q3'); cg0=cg0[(cg0.iss=='Oracle')&cg0.capgroup].bal.sum()/1e9
print(f'Capital Group +${cg-cg0:.2f}bn = {(cg-cg0)/inc*100:.1f}% of the fund increase')
top=d.sort_values('change',ascending=False).head(12)/1e6; print(top.round(0).to_string())
top.round(1).to_csv(os.path.join(HERE,'..','results','oracle_biggest_fund_buyers.csv'))
