# The AI debt below the bonds. Three things:
# 1) bonds vs leases signed but not yet started, from each company's latest 10-Q (data/hyperscaler_obligations.csv)
# 2) who in US funds holds the off-balance-sheet layer: Meta's Hyperion SPV (Beignet Investor LLC), data-centre ABS, neocloud debt
# 3) US funds writing Oracle credit protection (CDS), mid-2025 vs mid-2026
# 2 and 3 come from SEC's quarterly N-PORT bulk data sets, pre-filtered (see README).
import os, re, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
H=pd.read_csv(os.path.join(D,'hyperscaler_obligations.csv'))
print(H[['company','bonds_bn','leases_not_commenced_bn']].to_string(index=False))
b,l=H.bonds_bn.sum(),H.leases_not_commenced_bn.sum(); print(f'total bonds {b:.2f}bn, leases not yet started {l:.2f}bn, {l/b:.2f}x')
o=H.set_index('company').loc['Oracle']; rent=o.leases_not_commenced_bn/17  # midpoint of 15-19 year terms
print(f'Oracle: ~{rent:.1f}bn a year of rent if spread evenly over 17 years; a 15% cap on remaining rent is ~{0.15*o.leases_not_commenced_bn:.0f}bn of claim')
def grp(n):
    n=n.upper()
    if 'BEIGNET' in n: return 'Meta Hyperion SPV (Beignet)'
    if re.search(r'COREWEAVE|NEBIUS|IREN|TERAWULF|APPLIED DIGITAL|CIPHER|GALAXY DIGITAL|XAI|CRUSOE|LAMBDA',n): return 'Neocloud and AI-miner debt'
    if re.search(r'ISSUER|ABS|FAYETTEV|YONDR|VANTAGE|SWITCH|STACK|ALIGNED|DATABANK|FLEXENTIAL|SABEY|COMPASS|CYRUSONE|QTS',n): return 'Data-centre ABS and SPV debt'
    return None
for s in ['2025q3','2026q3']:
    X=pd.read_csv(os.path.join(D,f'nport_bulk_datacentre_debt_{s}.tsv'),sep='\t',header=None,names=['acc','name','cusip','bal','val','cat'],dtype={'cusip':str})
    X=X[X.cat.astype(str).str.match('DBT|ABS')]; X['g']=X.name.map(grp); X=X.dropna(subset=['g'])
    print(s,(X.groupby('g').val.sum()/1e9).round(2).to_dict())
X=pd.read_csv(os.path.join(D,'nport_bulk_datacentre_debt_2026q3.tsv'),sep='\t',header=None,names=['acc','name','cusip','bal','val','cat'],dtype={'cusip':str})
F=pd.read_csv(os.path.join(D,'nport_bulk_fund_names_2026q3.csv'))
B=X[X.name.str.upper().str.contains('BEIGNET')].merge(F,left_on='acc',right_on='ACCESSION_NUMBER')
print(f'Beignet: ${B.bal.sum()/1e9:.2f}bn par in {B.SERIES_NAME.nunique()} US funds; PIMCO funds ${B[B.SERIES_NAME.str.startswith("PIMCO")].bal.sum()/1e9:.2f}bn; PIMCO Income Fund ${B[B.SERIES_NAME=="PIMCO Income Fund"].bal.sum()/1e9:.2f}bn')
for s in ['2025q3','2026q3']:
    C=pd.read_csv(os.path.join(D,f'nport_bulk_oracle_cds_{s}.csv')).drop_duplicates(['ACCESSION_NUMBER','HOLDING_ID'])
    C['n']=pd.to_numeric(C.NOTIONAL_AMOUNT,errors='coerce').abs()
    sold=C[C.FIXED_OR_FLOATING_RECEIPT=='Fixed']; bought=C[C.FIXED_OR_FLOATING_PAYMENT=='Fixed']
    print(f'{s}: Oracle CDS protection sold ${sold.n.sum()/1e6:.0f}m by {sold.SERIES_NAME.nunique()} funds, bought ${bought.n.sum()/1e6:.0f}m by {bought.SERIES_NAME.nunique()} funds, sold-side market value ${pd.to_numeric(sold.CURRENCY_VALUE).sum()/1e6:.1f}m')
