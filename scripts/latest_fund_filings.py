# Pulls the latest N-PORT for a fund series straight from EDGAR and counts its Oracle bonds, Beignet (Meta Hyperion SPV) bonds and Oracle CDS.
# Usage: python latest_fund_filings.py S000016548:PIMCO_Income ...  (set K=2 for the last two filings). Put your own name and email in UA.
import re,sys,subprocess,time,os
UA='IMB-research research@example.org'
def get(u):
    time.sleep(0.15); return subprocess.run(['curl','-s','-A',UA,u],capture_output=True,text=True).stdout
def filings(sid,n=10):
    a=get(f'https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={sid}&type=NPORT-P&dateb=&owner=include&count={n}&output=atom')
    return re.findall(r'<filing-href>(.*?)</filing-href>',a)
def primary(href):
    base=href.rsplit('/',1)[0]
    p=f'{base}/primary_doc.xml'; return get(p),base
def parse(x):
    per=re.search(r'<repPdDate>(.*?)<',x); per=per.group(1) if per else '?'
    na=re.search(r'<netAssets>(.*?)<',x); na=float(na.group(1)) if na else 0
    orc=bei=0; cds_sold=cds_bought=0
    for blk in re.findall(r'<invstOrSec>(.*?)</invstOrSec>',x,re.S):
        c=re.search(r'<cusip>(.*?)<',blk); c=c.group(1) if c else ''
        bal=re.search(r'<balance>(.*?)<',blk); bal=float(bal.group(1)) if bal else 0
        if c.startswith('68389X') and '<assetCat>DBT' in blk: orc+=bal
        if c=='076912AA2': bei+=bal
        if '<assetCat>DCR' in blk and re.search(r'<issuerName>Oracle',blk,re.I):
            nt=re.search(r'<notionalAmt>(.*?)<',blk); nt=abs(float(nt.group(1))) if nt else 0
            if '<fixedRecDesc' in blk or 'sell protection' in blk.lower(): cds_sold+=nt
            elif '<fixedPmntDesc' in blk or 'buy protection' in blk.lower(): cds_bought+=nt
    return per,na,orc,bei,cds_sold,cds_bought
for sid,name in [l.split(':',1) for l in sys.argv[1:]]:
    for h in filings(sid)[:int(os.environ.get('K','2'))]:
        x,base=primary(h)
        if not x: continue
        if sid not in x: continue
        per,na,orc,bei,cs,cb=parse(x)
        print(f'{name} | {per} | NA ${na/1e9:.1f}bn | Oracle bonds ${orc/1e6:.0f}m | Beignet ${bei/1e6:.0f}m | ORCL CDS sold ${cs/1e6:.1f}m bought ${cb/1e6:.1f}m | {base}')
