"""Check the public RC6 website against the versioned source registers."""
from pathlib import Path
import json,csv
from html.parser import HTMLParser
import re
ROOT=Path(__file__).resolve().parents[1];DOCS=ROOT/'docs'
class Parser(HTMLParser):
    def __init__(self):super().__init__();self.ids=[];self.links=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if d.get('id'):self.ids.append(d['id'])
        if d.get('href'):self.links.append(d['href'])
        if d.get('src') and tag in ('script','img'):self.links.append(d['src'])
def check():
    for name in ('index.html','rc6/index.html','rc6/catalog.html','simulator/rc6/index.html'):
        p=DOCS/name;a=Parser();a.feed(p.read_text())
        assert len(a.ids)==len(set(a.ids)),name
        for href in a.links:
            if href.startswith(('https:','http:','mailto:','tel:','data:','//')):continue
            path,_,fragment=href.partition('#');path=path.split('?')[0]
            if not path:
                if fragment: assert fragment in a.ids,(name,href)
                continue
            target=(p.parent/path).resolve()
            assert target.exists(),(name,href)
        print('HTML links and unique anchors:',name)
    p=list(csv.DictReader((DOCS/'rc6/RC6_PANINIAN_REGISTER.csv').open()))
    a=json.loads((DOCS/'rc6/RC6_ALANKAR_REGISTER.json').read_text())
    api=json.loads((DOCS/'rc6/RC6_PUBLIC_API.json').read_text())
    assert len(p)==len({r['rule_id'] for r in p})==3983
    assert len(a)==len({r['taxonomy_id'] for r in a})==172
    assert len(api)==len({r['name'] for r in api})==60
    assert sum(r['rc5_identity_preserved'] for r in api)==22
    assert all(len(x.split(','))==7 for x in (DOCS/'rc6/RC6_PANINIAN_REGISTER.csv').read_text().splitlines())
    home=(DOCS/'index.html').read_text()
    assert all(f'id="{s}"' in home for s in ['rc6','architecture-rc6','alankar-rc6','rc5','rc4','walkthrough','releases','cite'])
    assert 'RC5 · Archive' in home and 'RC6 · Current' in home
    print('Exact record totals and historical anchors: verified')
if __name__=='__main__':check()
