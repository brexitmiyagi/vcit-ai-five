# Oracle's trailing 12-month operating cash flow and capex to 31 Aug 2026, from its own XBRL (SEC companyconcept API).
# Fiscal year ends 31 May, so TTM = FY26 + Q1 FY27 - Q1 FY26.
import os, pandas as pd
HERE=os.path.dirname(os.path.abspath(__file__)); x=pd.read_csv(os.path.join(HERE,'..','data','oracle_xbrl.csv'))
v=lambda i,e,s='': float(x[(x['item']==i)&(x['end']==e)&((x['start']==s) if s else True)].usd_bn.iloc[0])
ocf=v('operating_cash_flow','2026-05-31')+v('operating_cash_flow','2026-08-31')-v('operating_cash_flow','2025-08-31')
cap=v('capex','2026-05-31')+v('capex','2026-08-31')-v('capex','2025-08-31')
notes=v('notes_long_term','2026-08-31')+v('notes_current','2026-08-31')
before=v('notes_long_term','2025-05-31')+v('notes_current','2025-05-31')
print(f'TTM to Aug 2026: operating cash {ocf:.2f}bn, capex {cap:.2f}bn, gap {ocf-cap:.2f}bn')
print(f'notes (long-term plus current) 31 May 2025 {before:.2f}bn, 31 Aug 2026 {notes:.2f}bn, up {notes-before:.2f}bn')
