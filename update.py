import datetime as dt, json, re, subprocess, pathlib, concurrent.futures
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
zone=dt.timezone(dt.timedelta(hours=8))
now=dt.datetime.now(zone)
def fetch(url):
    return subprocess.check_output(['curl','-fsSL','--max-time','25',url])
def read(key):
    result={}
    if key=='rss':
        for item in ET.fromstring(fetch('https://gcaptain.com/feed/')).iter('item'):
            link=item.findtext('link')
            if link.startswith('https://gcaptain.com/'):
                result[link]=[item.findtext('title'),parsedate_to_datetime(item.findtext('pubDate')).astimezone(zone).isoformat(),False]
    else:
        s=fetch('https://www.ship.sh/category/'+key).decode().replace(chr(92)+'"', '"')
        for a in s.split('/articles/')[1:]:
            slug=a.split('"')[0]
            values=re.findall(r'"children":"([^"]+)"',a)
            if not re.fullmatch('[a-zA-Z0-9_-]+',slug) or len(values)<3: continue
            title,date=values[1:3]
            m=re.fullmatch(r'(\d+)(分钟|小时|天)前',date)
            if m:
                stamp=now-dt.timedelta(minutes=int(m[1])*{'分钟':1,'小时':60,'天':1440}[m[2]])
            elif re.fullmatch(r'\d+年\d+月\d+日',date):
                stamp=dt.datetime.strptime(date,'%Y年%m月%d日').replace(tzinfo=zone)
            else: continue
            result[slug]=[title,stamp.isoformat(),True]
    if not result: raise ValueError(key)
    return result
p=pathlib.Path('index.html')
s=p.read_text()
old=json.loads(s.split('/*DATA*/')[1].split('/*END*/')[0])
archive={r[0]:r[1:] for r in old if len(r)==4}
fresh={}
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    tasks=[pool.submit(read,k) for k in ['industry','ports','market','policy','columns','rss']]
    for task in tasks:
        try: fresh.update(task.result())
        except Exception as e: print('::warning::',e)
if not fresh: raise RuntimeError('No updates available')
for k,v in fresh.items(): archive.setdefault(k,v)
unique={}
for k,v in sorted(archive.items(),key=lambda x:x[1][1],reverse=True):
    unique.setdefault(v[0].strip(),[k,*v])
rows=list(unique.values())[:1500]
print(len(rows),rows[:2])
data=json.dumps(rows,ensure_ascii=False).replace('<',r'\u003c')
p.write_text(s.split('/*DATA*/')[0]+'/*DATA*/'+data+'/*END*/'+s.split('/*END*/')[1])
