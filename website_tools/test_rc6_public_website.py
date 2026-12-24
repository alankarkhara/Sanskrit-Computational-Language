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
    for name in ('index.html','rc6/index.html','rc6/catalog.html','simulator/rc6/index.html','rc6/videos/index.html'):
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
    videos=(DOCS/'rc6/videos/index.html').read_text()
    episodes=['SRy7NPachiw','n62M0L5O0WY','RTfd56I5-SY','yW5fPFF6dfA','J3IXMKPJAHQ','CTIiLukRSPU']
    posts=['Ugkx-Vh_JNpwt0ZHt5i3wf_zK76IdgtrLueY','UgkxhsoGSRzWOUQqP-wfRUpAtRMLTF4E-GBm','UgkxM7q5Ynve2hYSLzUmET-4zutLIf_3HTPa','UgkxTAap1N-re4sSCzM7y0mMNzW3drmFWoEK','Ugkx_bcxDmJeNf4D4ss8SVk82i_jMyQ7qLCo','UgkxhQ109l98qDr7-xFEko0fNhWVoXupsJ1E']
    for i,(v,post) in enumerate(zip(episodes,posts),1):
        assert f'id="episode-{i}"' in videos
        assert f'youtube-nocookie.com/embed/{v}' in videos
        assert f'https://youtu.be/{v}' in videos
        assert f'/discussions/{i+16}"' in videos
        assert f'youtube.com/post/{post}' in videos
    assert videos.count('<iframe ')==6
    assert 'PLduf0rOYVUs4' in videos and 'PLduf0rOYVUs4' in home
    assert 'PLSVPJ7y5eV2A' in home and 'id="rc4-video"' in home
    assert home.index('id="rc6-videos"')<home.index('id="rc4-video"')
    assert 'rc6/videos/' in (DOCS/'sitemap.xml').read_text()
    print('Exact record totals, historical anchors, and six RC6 video and discussion links: verified')
if __name__=='__main__':check()
