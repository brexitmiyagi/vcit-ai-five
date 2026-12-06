# Who lends their balance sheet to the AI build, and what US funds do with the guarantors' credit.
import os, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data')
C=pd.read_csv(os.path.join(D,'credit_support.csv')).set_index(['provider','item']).amount_bn
g=C['Nvidia'].filter(like='max').sum(); b=C[('Nvidia','Senior notes net carrying amount')]
print(f'Nvidia max guarantees {g:.1f}bn vs its own notes {b:.2f}bn = {g/b:.2f}x; cash plus marketable debt {C[("Nvidia","Cash and cash equivalents")]+C[("Nvidia","Marketable debt securities")]:.1f}bn')
print(f'CoreWeave recourse debt {C[("CoreWeave","Recourse debt net (prior)")]:.2f}bn -> {C[("CoreWeave","Recourse debt net")]:.2f}bn')
for name in ['Oracle','Meta_Platforms','Alphabet','Amazon','Microsoft','Nvidia']:
    row=[]
    for s in ['2025q3','2026q3']:
        f=os.path.join(D,f'nport_bulk_cds_{name}_{s}.csv') if name!='Oracle' else os.path.join(D,f'nport_bulk_oracle_cds_{s}.csv')
        try: X=pd.read_csv(f)
        except Exception: row.append(0); continue
        X=X[X.ASSET_CAT=='DCR'].drop_duplicates(['ACCESSION_NUMBER','HOLDING_ID']) if 'ASSET_CAT' in X else X.drop_duplicates(['ACCESSION_NUMBER','HOLDING_ID'])
        n=pd.to_numeric(X.NOTIONAL_AMOUNT,errors='coerce').abs(); row.append(n[X.FIXED_OR_FLOATING_RECEIPT=='Fixed'].sum()/1e6)
    print(f'{name}: protection sold by US funds ${row[0]:.0f}m mid-2025 -> ${row[1]:.0f}m mid-2026')
