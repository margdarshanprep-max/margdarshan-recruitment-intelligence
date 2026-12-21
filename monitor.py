"""Monitor official pages for changes; candidates require human review."""
import json, hashlib, re, urllib.request, urllib.parse, urllib.robotparser
from pathlib import Path
from datetime import datetime, timezone
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parent / 'data'
class Links(HTMLParser):
    def __init__(self): super().__init__(); self.links=[]; self.href=None; self.parts=[]
    def handle_starttag(self, tag, attrs):
        if tag=='a': self.href=dict(attrs).get('href'); self.parts=[]
    def handle_data(self, data):
        if self.href is not None: self.parts.append(data)
    def handle_endtag(self, tag):
        if tag=='a' and self.href is not None:
            self.links.append((self.href,' '.join(' '.join(self.parts).split()))); self.href=None

def candidates(html, base):
    p=Links(); p.feed(html); out={}
    for href,title in p.links:
        url=urllib.parse.urljoin(base,href).split('#')[0]
        if urllib.parse.urlsplit(url).scheme!='https' or not title: continue
        if not re.search(r'recruit|vacanc|advertisement|result|admit|interview|apply|shortlist|corrigendum|\.pdf',title+' '+url,re.I): continue
        key=hashlib.sha256((url+'\n'+title).encode()).hexdigest()[:20]
        out[key]={'id':key,'title':title,'url':url,'status':'Needs review'}
    return list(out.values())

def main():
    path=ROOT/'monitor.json'; old=json.loads(path.read_text()) if path.exists() else {}; output={}
    for name,url in json.loads((ROOT/'sources.json').read_text()).items():
        now=datetime.now(timezone.utc).isoformat(); previous=old.get(name,{})
        try:
            robots=urllib.robotparser.RobotFileParser(urllib.parse.urljoin(url,'/robots.txt'))
            with urllib.request.urlopen(robots.url,timeout=15) as r: robots.parse(r.read(500000).decode('utf-8','replace').splitlines())
            if not robots.can_fetch('MORI-monitor',url): raise ValueError('robots.txt disallows fetch')
            req=urllib.request.Request(url,headers={'User-Agent':'MORI-monitor/1.0'})
            with urllib.request.urlopen(req,timeout=25) as r: html=r.read(2000000).decode('utf-8','replace')
            links=candidates(html,url); digest=hashlib.sha256(json.dumps(links,sort_keys=True).encode()).hexdigest()
            output[name]={'checked_at':now,'source':url,'digest':digest,'changed':digest!=previous.get('digest'),'candidates':links,'status':'OK'}
        except Exception as exc:
            output[name]={**previous,'source':url,'checked_at':now,'status':'Fetch failed','error':str(exc)}
    path.write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__': main()
