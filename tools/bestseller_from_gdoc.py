# 구글 문서(주간 베스트셀러 조사) documents.get JSON → bestsellers.json + img/bs/ 표지
# 사용: python3 -I tools/bestseller_from_gdoc.py 문서.json bestsellers.json img/bs
import json,sys,re
_r=json.load(open(sys.argv[1])); x=_r.get("content",_r)
STORES={'알라딘':'알라딘','예스24':'예스24','교보문고':'교보문고','영풍문고':'영풍문고'}
def ptext(p):
    s='';links=[];imgs=[]
    for e in p.get('elements',[]):
        tr=e.get('textRun')
        if tr:
            s+=tr['content']
            l=tr.get('textStyle',{}).get('link',{}).get('url')
            if l: links.append(l)
        io=e.get('inlineObjectElement')
        if io: imgs.append(io['inlineObjectId'])
    return s,links,imgs
weeks=[]
for t in x['tabs']:
    dt=t['documentTab']; objs=dt.get('inlineObjects',{})
    src=lambda i:objs[i]['inlineObjectProperties']['embeddedObject']['imageProperties'].get('sourceUri')
    w={'date':t['tabProperties']['title'],'title':'','sub':'','note':[],'summary':{},'books':[],'sections':{}}
    h1=h2=h3=None; cat=None; store=None
    for el in dt['body']['content']:
        if 'paragraph' in el:
            st=el['paragraph'].get('paragraphStyle',{}).get('namedStyleType')
            s,_,_=ptext(el['paragraph']); s=s.strip()
            if not s: continue
            if st=='TITLE': w['title']=s
            elif st=='SUBTITLE': w['sub']=s
            elif st=='HEADING_1': h1=s; h2=None; cat=s if s in ('소설','에세이','역사','인문') else None
            elif st=='HEADING_2': h2=s
            elif st=='HEADING_3':
                store=next(v for k,v in STORES.items() if s.startswith(k))
                w['sections'][cat+'|'+store]=s
            elif h1=='이번 주 요약' and h2: w['summary'].setdefault(h2,[]).append(s)
            elif cat is None and h1 is None: w['note'].append(s)
            else: w['note'].append(s)
        elif 'table' in el:
            for r in el['table']['tableRows']:
                cs=r['tableCells']
                for j in range(0,len(cs),2):
                    im=[i for p in cs[j]['content'] if 'paragraph' in p for i in ptext(p['paragraph'])[2]]
                    lines=[];links=[]
                    for p in cs[j+1]['content']:
                        if 'paragraph' in p:
                            s,l,_=ptext(p['paragraph']); links+=l
                            if s.strip(): lines.append(s.strip())
                    if not lines: continue
                    m=re.match(r'(\d+)위\s+(.*)',lines[0]); 
                    au,_,pub=lines[1].rpartition(' | ')
                    d={ln.split(': ',1)[0]:ln.split(': ',1)[1] for ln in lines[2:] if ': ' in ln}
                    w['books'].append({'cat':cat,'store':store,'rank':int(m.group(1)),'title':m.group(2).strip(),'author':au,'pub':pub,
                        'font':d.get('서체',''),'color':d.get('색상',''),'graphic':d.get('그래픽',''),'url':links[-1] if links else '','cover':src(im[0]) if im else ''})
    weeks.append(w)
import hashlib,io,urllib.request,os
from PIL import Image
out,imgdir=sys.argv[2],sys.argv[3]
old=json.load(open(out)) if os.path.exists(out) else []
UA={'User-Agent':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36'}
for w in weeks:
    for b in w['books']:
        u=b.pop('cover'); k=hashlib.sha1(u.encode()).hexdigest()[:12]+'.jpg' if u else ''
        if k and not os.path.exists(f'{imgdir}/{k}'):
            try:
                im=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read())).convert('RGB')
                im.thumbnail((360,540)); im.save(f'{imgdir}/{k}','JPEG',quality=74,optimize=True)
            except Exception as e: print('ERR',b['title'],u,repr(e)[:80]); k=''
        b['img']=k
prev={w['date']:w for w in old}
for w in weeks:
    if 'change' in prev.get(w['date'],{}): w['change']=prev[w['date']]['change']
keep={w['date'] for w in weeks}
allw=sorted([w for w in old if w['date'] not in keep]+weeks,key=lambda w:w['date'],reverse=True)
open(out,'w').write(json.dumps(allw,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+'\n')
print({w['date']:len(w['books']) for w in allw})
