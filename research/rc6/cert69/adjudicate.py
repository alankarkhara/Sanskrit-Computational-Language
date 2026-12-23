"""Source-linked developer review of historical diagnostics. Does not approve norms."""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'cert68'))
from reconcile import check_sources, parse, reconcile

def load_rows(path):
    with Path(path).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def key(id):
    return id.split('::',1)[1].removeprefix('sutra_')

def selected_rule(key):
    key = re.sub(r'^cert\d+_(?:review_)?', '', key)
    m = re.search(r'(\d+)_(\d+)_(\d+)', key)
    if not m: raise ValueError('unrecognized historical rule '+key)
    return '.'.join(m.groups())

# Page URLs are not edition-independent rule identifiers.
CROSSWALK = {'1.4.61':'1.4.60', '1.4.63':'1.4.62'}
SECONDARY = {'4.3.15':['4.3.15-vasu'], '6.1.109':['1.1.16'],
             '6.2.179':['5.4.154'], '8.2.37':['3.1.8'], '8.2.47':['6.1.25'],
             '8.2.66':['6.3.78'], '8.3.6':['8.3.6-commentary'],
             '8.4.63':['8.4.40']}
NUMBER_NOTES = {
 '1.4.61':'Local selected register and Kāśikā heading 1.4.61; website primary heading 1.4.60.',
 '1.4.63':'Local selected register and Kāśikā heading 1.4.63; website primary heading 1.4.62.',
 '4.2.92':'Local selected register and Kāśikā heading 4.2.92; website primary heading 4.2.91.',
 '4.2.115':'Local selected register and commentary both identify bhavat ṭhak/chas as 4.2.115; prior CERT64 alias note 4.2.114 is not supported by these texts. Preserve historical ID.'}

def build(register, assessment, sources, selected, replay):
    source_map = {r['page']:r for r in sources}
    if len(source_map)!=len(sources): raise ValueError('duplicate source page')
    a = {r['historical_key']:r for r in assessment}
    keys = {key(r['id']) for r in register['rows']}
    if len(a)!=len(assessment) or set(a)!=keys: raise ValueError('review inventory mismatch')
    if {r['id'] for r in replay['rows']} != {r['id'] for r in register['rows']}:
        raise ValueError('replay identity mismatch')
    if any(not r['developer_diagnostic_pass'] or r['independently_approved'] for r in replay['rows']):
        raise ValueError('unexpected replay authorization or failure')
    out=[]
    for r in register['rows']:
        k=key(r['id']); item=a[k]; rule=selected_rule(k)
        if rule not in selected: raise ValueError('selected rule missing: '+rule)
        if item['source_page'] != CROSSWALK.get(rule,rule):
            raise ValueError('unjustified source identifier crosswalk: '+rule)
        if item['disposition'] not in ('supported_bounded','open_scope'):
            raise ValueError('unsupported approval/disposition')
        if not all(item.get(field,'').strip() for field in ('source_scope','fixture_assessment','remaining_question')):
            raise ValueError('incomplete developer assessment')
        ids=[item['source_page'],*SECONDARY.get(rule,[])]
        records=[]
        for i,page in enumerate(ids):
            source=source_map.get(page)
            if not source or source['retrieval_status'] not in ('read','search_excerpt_only') or not source['url'].startswith('https://'):
                raise ValueError('missing source provenance: '+page)
            if i==0 and (source['retrieval_status']!='read' or not source['commentary_location']):
                raise ValueError('primary commentary not read: '+page)
            records.append(source)
        out.append({'historical_id':r['id'],'selected_rule':rule,'selected_rule_slp1':selected[rule],
                    'numbering_note':NUMBER_NOTES.get(rule),'sources':records,
                    'developer_disposition':item['disposition'],'source_scope':item['source_scope'],
                    'fixture_assessment':item['fixture_assessment'],'remaining_question':item['remaining_question'],
                    'passing_diagnostics':r['replacement_tests'],'independent_approval':False,
                    'normative_status':'pending_independent_review'})
    return {'developer_source_reviewed':len(out),
            'supported_bounded':sum(r['developer_disposition']=='supported_bounded' for r in out),
            'open_scope':sum(r['developer_disposition']=='open_scope' for r in out),
            'direct_primary_pages':len({r['sources'][0]['page'] for r in out}),
            'independent_approvals':0,'normative_gate_authorized':False,
            'historical_score_adjusted':False,'release_authorized':False,'rows':out}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root',type=Path,default=HERE.parents[2])
    for flag in ('manifest','enabled','forced'):
        p.add_argument('--'+flag,type=Path,required=True)
    args=p.parse_args()
    register=json.loads((HERE.parent/'cert68/reconciliation-register.json').read_text())
    manifest=args.manifest.read_bytes()
    if hashlib.sha256(manifest).hexdigest()!=register['manifest_sha256']:
        raise ValueError('CERT67 manifest mismatch')
    check_sources(args.source_root,register,json.loads(manifest))
    e=args.enabled.read_bytes(); f=args.forced.read_bytes()
    replay=reconcile(register,parse(e.decode()),parse(f.decode()))
    selected_path=args.source_root/'rc6-native/vidyut-prakriya/data/sutrapatha.tsv'
    selected={r['code']:r['text'] for r in load_rows(selected_path)}
    out=build(register,load_rows(HERE/'source-assessments.tsv'),json.loads((HERE/'source-index.json').read_text()),selected,replay)
    out['forced_replay']={k:v for k,v in replay.items() if k!='rows'}
    out['selected_sutrapatha_sha256']=hashlib.sha256(selected_path.read_bytes()).hexdigest()
    out['enabled_transcript_sha256']=hashlib.sha256(e).hexdigest()
    out['forced_transcript_sha256']=hashlib.sha256(f).hexdigest()
    print(json.dumps(out,indent=2,ensure_ascii=False))

if __name__=='__main__': main()
