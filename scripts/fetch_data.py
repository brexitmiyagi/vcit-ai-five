# Downloads everything the other scripts read. SEC asks for a contact in the user agent, put yours in.
import os, time, urllib.request
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'..','data'); os.makedirs(os.path.join(D,'nport'),exist_ok=True)
UA={'User-Agent':'your-name your-email@example.com'}
def get(url,path):
    req=urllib.request.Request(url,headers=UA if 'sec.gov' in url else {'User-Agent':'Mozilla/5.0'})
    with urllib.request.urlopen(req,timeout=60) as r, open(path,'wb') as f: f.write(r.read())
    time.sleep(0.3)
# VCIT is series S000026863 inside Vanguard Scottsdale Funds (CIK 1021882). Every N-PORT since Nov 2019 is listed in data/nport_index.txt (period, accession).
for line in open(os.path.join(D,'nport_index.txt')):
    p,acc=line.split()
    get(f'https://www.sec.gov/Archives/edgar/data/1021882/{acc.replace("-","")}/primary_doc.xml',os.path.join(D,'nport',p+'.xml'))
for s in ['DGS1','DGS2','DGS3','DGS5','DGS7','DGS10','DGS20','DGS30','DBAA','BAMLC0A0CM','BAMLH0A1HYBBEY']:
    get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}',os.path.join(D,s+'.csv'))
for start in [1,501,1001,1501,2001]:
    get(f'https://investor.vanguard.com/vmf/api/VCIT/portfolio-holding/bond?start={start}&count=500',os.path.join(D,f'vg_hold_{start}.json'))
print('done')
