"""Deterministic local demonstration; no model inference or real authority."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from rc5.runtime import analyze_prose, interpret_prose, execute_prose
from rc5.test_integrated import packet  # explicitly fictional development registry
from core080.math_compute_rc4 import run, verify

def main():
    ordinary=dict(language='english',source='Explain whether elegance implies scientific truth.',context={})
    r=analyze_prose(ordinary);assert r['mode']=='ordinary_prose' and r['source']==ordinary['source'] and not r['authorized']
    assert interpret_prose(ordinary,lambda source,facts,annotations:{'echo':source})['advisory_status']=='unverified'
    full=packet('Have Rama read book at 2027-01-02T10:00:00Z.')
    f=analyze_prose(full);assert f['mode']=='full_scl' and f['whole_review']['review']['candidates'] and not f['authorized']
    mixed=dict(full,source=full['source']+' Reflect on its philosophical implications.')
    h=analyze_prose(mixed);assert h['mode']=='hybrid_scl' and h['source']==mixed['source'] and not h['execution_eligible']
    try:execute_prose(mixed)
    except ValueError:pass
    else:raise AssertionError('hybrid execution not refused')
    s='(gaṇanā example (upayoga gaṇita) (darśaya result (divide 7 5)))';c=run(s);assert verify(s,c)
    print(json.dumps({'ordinary':r['mode'],'full':f['mode'],'hybrid':h['mode'],'math_replay':True,'math':c,'external_effects':False},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
