# Download the Fed's Summary of Economic Projections pages (accessible HTML versions) for every SEP since 2012.
import os, subprocess, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'data', 'sep')
DATES = """20120125 20120425 20120620 20120913 20121212 20130320 20130619 20130918 20131218 20140319 20140618 20140917 20141217
20150318 20150617 20150917 20151216 20160316 20160615 20160921 20161214 20170315 20170614 20170920 20171213 20180321 20180613
20180926 20181219 20190320 20190619 20190918 20191211 20200610 20200916 20201216 20210317 20210616 20210922 20211215 20220316
20220615 20220921 20221214 20230322 20230614 20230920 20231213 20240320 20240612 20240918 20241218 20250319 20250618 20250917
20251210 20260318 20260617 20260916 20261209""".split()
for d in DATES:
    f = os.path.join(OUT, d + '.htm')
    if os.path.exists(f) and os.path.getsize(f) > 5000: continue
    for k in (0, 1, -1):
        dd = (dt.datetime.strptime(d, '%Y%m%d') + dt.timedelta(days=k)).strftime('%Y%m%d')
        r = subprocess.run(['curl', '-s', '-m', '40', '-A', 'Mozilla/5.0', '-o', f, '-w', '%{http_code}',
                            f'https://www.federalreserve.gov/monetarypolicy/fomcprojtabl{dd}.htm'], capture_output=True, text=True).stdout
        if r == '200' and os.path.getsize(f) > 5000:
            if dd != d: os.rename(f, os.path.join(OUT, dd + '.htm'))
            break
    else: print('missing', d)
print(len(os.listdir(OUT)), 'files')
