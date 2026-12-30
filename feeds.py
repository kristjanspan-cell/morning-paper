"""Print the newest headlines from every source.   python3 feeds.py"""
import urllib.request,gzip,re,html,sys
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from email.utils import parsedate_to_datetime
from datetime import datetime,timezone
F={"AI Simon Willison":"https://simonwillison.net/atom/everything/","AI Verge":"https://www.theverge.com/rss/ai-artificial-intelligence/index.xml","AI Ars":"https://arstechnica.com/ai/feed/","AI TechCrunch":"https://techcrunch.com/category/artificial-intelligence/feed/","AI MIT TR":"https://www.technologyreview.com/topic/artificial-intelligence/feed","AI HF":"https://huggingface.co/blog/feed.xml","AI OneUseful":"https://www.oneusefulthing.org/feed",
"TR SBS":"https://www.strongerbyscience.com/feed/","TR BBM":"https://www.barbellmedicine.com/feed/","TR ScienceDaily":"https://www.sciencedaily.com/rss/health_medicine/fitness.xml",
"F1 BBC":"https://feeds.bbci.co.uk/sport/formula1/rss.xml","F1 Autosport":"https://www.autosport.com/rss/f1/news/","F1 Race":"https://racer.com/f1/feed/","F1 TheRace":"https://www.the-race.com/rss/",
"AI Normal Technology":"https://www.normaltech.ai/feed","AI Understanding AI":"https://www.understandingai.org/feed","AI OpenAI (company)":"https://openai.com/news/rss.xml","AI DeepMind (company)":"https://deepmind.google/blog/rss.xml","AI Google (company)":"https://blog.google/technology/ai/rss/",
"EC VoxEU":"https://cepr.org/rss/vox-content","EC NBER":"https://www.nber.org/rss/new.xml","EC Conversable Economist":"https://conversableeconomist.com/feed/","EC Marginal Revolution":"https://marginalrevolution.com/feed","EC Microeconomic Insights":"https://microeconomicinsights.org/feed/","EC Behavioral Scientist":"https://behavioralscientist.org/feed/","EC Data Colada":"https://datacolada.org/feed",
"SI RTV":"https://img.rtvslo.si/feeds/01.xml","WORLD BBC":"https://feeds.bbci.co.uk/news/world/rss.xml"}
def get(kv):
    k,u=kv
    try:
        d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0 (Macintosh) newsreader"}),timeout=15).read()
        if d[:2]==b'\x1f\x8b': d=gzip.decompress(d)  # some sites always send compressed data
        r=ET.fromstring(d); out=[]
        for e in r.iter():
            if e.tag.split('}')[-1] not in('item','entry'):continue
            g={}
            for c in e:
                t=c.tag.split('}')[-1]
                v=c.get('href') if t=='link' and c.get('href') else ''.join(c.itertext())
                g.setdefault(t,v)
            s=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',html.unescape(g.get('description') or g.get('summary') or '')))[:190]
            out.append(f"  {(g.get('pubDate') or g.get('published') or g.get('updated') or g.get('date') or '')[:22]} | {g.get('title','').strip()[:130]} | {g.get('link','').strip()}\n      {s}")
        return k,out[:9]
    except Exception as x: return k,[f"  FAILED {x}"]
with ThreadPoolExecutor(30) as p:
    for k,o in p.map(get,F.items()): print("##",k);print("\n".join(o))
