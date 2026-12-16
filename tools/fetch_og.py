import json,sys,re,hashlib,io,urllib.request,html
from urllib.parse import urljoin
from PIL import Image
rows=json.load(open(sys.argv[1])); out=sys.argv[2]
import os
old=json.load(open(out+'/map.json')) if os.path.exists(out+'/map.json') else {}
rows=[r for r in rows if not old.get(r[3])]
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36','Accept-Language':'ko,en;q=0.8'}
def get(u,t=25):
    b=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
    if b[:2]==b'\x1f\x8b':
        import gzip; b=gzip.decompress(b)
    return b
def find(page,base):
    for p in [r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)',r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image',r'<meta[^>]+name=["\']twitter:image["\'][^>]+content=["\']([^"\']+)']:
        m=re.search(p,page,re.I)
        if m: return urljoin(base,html.unescape(m.group(1)))
    m=re.search(r'<img[^>]+src=["\']([^"\']+\.(?:jpe?g|png|webp)[^"\']*)',page,re.I)
    return urljoin(base,html.unescape(m.group(1))) if m else None
res=dict(old)
for r in rows:
    u=r[3]; k=hashlib.sha1(u.encode()).hexdigest()[:12]
    try:
        page=get(u).decode('utf-8','ignore'); iu=find(page,u)
        if not iu: res[u]=None; print('NOIMG',u); continue
        im=Image.open(io.BytesIO(get(iu))).convert('RGB')
        if im.width<200: res[u]=None; print('SMALL',u,iu); continue
        im.thumbnail((720,720)); im.save(f'{out}/{k}.jpg','JPEG',quality=72,optimize=True)
        res[u]=k+'.jpg'; print('OK',u,im.size)
    except Exception as e:
        res[u]=None; print('ERR',u,repr(e)[:100])
json.dump({k:v for k,v in res.items() if v},open(out+'/map.json','w'),ensure_ascii=False)
