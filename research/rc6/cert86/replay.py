"""Fresh native integration checks, synthetic inputs, not corpus score."""
import argparse
import json
import sys
from pathlib import Path
from dataclasses import asdict
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from rc6 import runtime as r
from rc6.vedic_inflection82 import Request

def main():
    p=argparse.ArgumentParser();p.add_argument('--binary',required=True);a=p.parse_args()
    f=dict(asdict(Request('paca','thematic',3,1,'active')),kind='finite',prefix=None)
    n=dict(kind='nonfinite',stem='pac',construction='infinitive_ase')
    cases=[
        ('pacāti.',[f],'candidate_review',1),
        ('pacāti.',[f,dict(f,profile='metrical_subjunctive')],'clarification_required',2),
        ('pacase.',[n],'candidate_review',1),
        ('pacāti.',[n,f],'candidate_review',1),
        ('pacase.',[f],'no_match',0),
        ('paca\u0304ti.',[f],'unsupported_source',None),
    ]
    for s,hs,expected,count in cases:
        out=r.analyze_historical_token(s,0,len(s)-1,hs,binary=a.binary)
        assert out['status']==expected and out.get('match_count')==count,out
        assert not out['authorized'] and not out['selected_candidates'],out
        if count is not None:
            assert r.verify_historical_token(out,s,0,len(s)-1,hs,binary=a.binary)
    packet=dict(language='sanskrit',source='pacāti pacase.',context={})
    annotations=[dict(start=0,end=6,hypotheses=[f]),dict(start=7,end=13,hypotheses=[n])]
    ctx=dict(session='research',snapshot='synthetic')
    out=r.analyze_historical_document(packet,annotations,binary=a.binary,**ctx)
    assert out['status']=='historical_review_only' and out['wire'] is None,out
    assert [t['match_count'] for t in out['tokens']]==[1,1],out
    assert r.verify_historical_document(out,packet,annotations,binary=a.binary,**ctx)
    print(json.dumps(dict(checkpoint='CERT86',live_cases=len(cases)+1,passed=len(cases)+1,
        native_verified=True,authorized=False,strict_corpus_score_promoted=False)))
if __name__=='__main__':main()
