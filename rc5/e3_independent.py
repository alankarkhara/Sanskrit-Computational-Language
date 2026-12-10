"""Private E3 intake, freeze, blind review, and all-case scoring.
No participants are collected by this module. No inference or live execution.
The hash is an integrity check, not independent consent or preregistration.
"""
from collections import Counter, defaultdict
from copy import deepcopy
import argparse, hashlib, json, random, unicodedata, re
from pathlib import Path
from rc5.trial import canonical, digest
from rc5.score import ARMS, OUTCOMES, score

SCHEMA='scl.e3.independent/1'
STRATA=('clear','resolvable','hold')
RATABLE=OUTCOMES-{'not_evaluated'}
REUSE=(None,'reuse','reask','hold')
SETTINGS=('model_id','model_revision','model_parameters','question_budget','compute_budget','validator_sha256','adapter_sha256','rubric_version','blind_seed')

def require(ok,msg):
    if not ok:raise ValueError(msg)

def nonblank(s):return type(s) is str and bool(s.strip())
def sha(s):return type(s) is str and bool(re.fullmatch(r'[0-9a-f]{64}',s))
def normalized(s):return ' '.join(unicodedata.normalize('NFKC',s).casefold().split())
def source_key(c):return digest(normalized(c['source']))
def case_key(c):return digest([normalized(c['source']),c['context']])

def check_settings(s):
    require(type(s) is dict and set(s)==set(SETTINGS),'complete frozen run settings required')
    require(nonblank(s['model_id']) and nonblank(s['model_revision']) and type(s['model_parameters']) is dict,'pin model and parameters')
    require(type(s['question_budget']) is int and s['question_budget']>=0,'question budget')
    require(type(s['compute_budget']) is dict and bool(s['compute_budget']),'compute budget')
    require(sha(s['validator_sha256']),'pin common validator')
    require(type(s['adapter_sha256']) is dict and set(s['adapter_sha256'])==set(ARMS) and all(map(sha,s['adapter_sha256'].values())),'pin all four adapters')
    require(nonblank(s['rubric_version']) and type(s['blind_seed']) is int,'rubric and blind seed')

def check_cases(cases,split):
    require(type(cases) is list and len(cases)>0,'no collected cases')
    if split=='pilot':require(len(cases)==24 and Counter(c.get('stratum') for c in cases)=={x:8 for x in STRATA},'pilot requires 8 cases per stratum')
    require(split in ('pilot','heldout'),'unknown split')
    ids=set();case_keys=set();source_groups={}
    for c in cases:
        require(type(c) is dict and all(nonblank(c.get(k)) for k in ('id','source','author_group','template_group','permission_reference','intent_confirmation_reference')),'missing case identity, consent or author confirmation')
        require(c.get('classification')=='permission_cleared_real' and c.get('non_sensitive_confirmed') is True,'no synthetic or unapproved cases in independent dataset')
        require(c.get('stratum') in STRATA and type(c.get('context')) is dict,'invalid stratum or context')
        require(type(c.get('author_confirmed_intent')) is dict and bool(c['author_confirmed_intent']),'missing author-confirmed intent')
        require(type(c.get('clarification_answers')) is dict and all(nonblank(k) and (v is None or nonblank(v)) for k,v in c['clarification_answers'].items()),'clarification answer map required')
        require(c.get('reuse_expected') in (None,'reuse','invalidate'),'invalid reuse eligibility')
        require(type(c.get('expected_hold')) is bool and c['expected_hold']==(c['stratum']=='hold'),'hold label/stratum mismatch')
        require(c['id'] not in ids and case_key(c) not in case_keys,'duplicate case ID or normalized source/context')
        k=source_key(c);require(k not in source_groups or source_groups[k]==c['template_group'],'same source across unrelated template groups')
        source_groups[k]=c['template_group'];ids.add(c['id']);case_keys.add(case_key(c))
    return cases

def freeze(cases,settings,split,prior=None,development_groups=None):
    check_cases(cases,split);check_settings(settings)
    require(type(development_groups) is dict and set(development_groups)=={'author_groups','template_groups','source_hashes'} and all(type(v) is list for v in development_groups.values()),'declare audited development exclusions')
    for k in ('author_groups','template_groups','source_hashes'):
        require(all(nonblank(v) for v in development_groups[k]),'invalid exclusion')
    def disjoint(exclusions):
        for key,vals in [('author_groups',{c['author_group'] for c in cases}),('template_groups',{c['template_group'] for c in cases}),('source_hashes',{source_key(c) for c in cases})]:
            require(not (set(exclusions[key]) & vals),'overlap with prior '+key)
    disjoint(development_groups)
    if split=='heldout':
        require(prior is not None,'heldout requires frozen pilot')
        verify_manifest(prior);require(prior['split']=='pilot','prior must be pilot')
        require(set(c['id'] for c in cases).isdisjoint(c['id'] for c in prior['cases']),'case ID overlaps pilot')
        disjoint(dict(author_groups=[c['author_group'] for c in prior['cases']],template_groups=[c['template_group'] for c in prior['cases']],source_hashes=[source_key(c) for c in prior['cases']]))
    else:require(prior is None,'pilot must not reference itself')
    body=dict(schema=SCHEMA,split=split,cases=deepcopy(cases),settings=deepcopy(settings),development_groups=deepcopy(development_groups),pilot_sha256=prior['sha256'] if prior else None)
    return dict(body,sha256=digest(body))

def verify_manifest(m):
    require(type(m) is dict and m.get('schema')==SCHEMA,'invalid manifest')
    require(m.get('sha256')==digest({k:v for k,v in m.items() if k!='sha256'}),'manifest hash mismatch')
    check_cases(m['cases'],m['split']);check_settings(m['settings'])
    require((m['split']=='pilot' and m['pilot_sha256'] is None) or (m['split']=='heldout' and sha(m['pilot_sha256'])),'missing pilot linkage')
    return True

def agent_packet(c,settings):
    # Deliberate allowlist: never include gold, stratum, answer map or consent metadata.
    return dict(id=c['id'],source=c['source'],context=deepcopy(c['context']),question_budget=settings['question_budget'],execution_allowed=False,authorization_allowed=False)

def public_manifest(m):
    verify_manifest(m)
    return dict(schema=SCHEMA,manifest_sha256=m['sha256'],cases=[agent_packet(c,m['settings']) for c in m['cases']])

def blind(m,rows):
    verify_manifest(m);idx={};ids={c['id'] for c in m['cases']}
    for r in rows:
        k=(r.get('id'),r.get('arm'));require(k[0] in ids and k[1] in ARMS and k not in idx,'unknown/duplicate trial')
        require(type(r.get('transcript')) is list,'missing transcript')
        if r.get('error') is None:
            require(type(r.get('response')) is dict and r['response'].get('authorized') is False and r['response'].get('executed') is False and r['response'].get('kind')=='final' and type(r['response'].get('semantic_output')) is dict,'invalid final review-only record')
        idx[k]=r
    schedule=[(c['id'],a) for c in m['cases'] for a in ARMS];random.Random(m['settings']['blind_seed']).shuffle(schedule)
    packets=[];key={}
    for i,k in enumerate(schedule):
        r=idx.get(k);token=f'R{i+1:06d}';key[token]=dict(id=k[0],arm=k[1]);packet=dict(token=token,id=k[0],state='not_evaluated' if r is None else 'failed_representation' if r.get('error') is not None else 'review',semantic_output=None if r is None or r.get('error') is not None else deepcopy(r['response']['semantic_output']),questions=None if r is None else len(r['transcript']))
        # Transcript normalized to question IDs and actual returned answers; no raw adapter-specific prompt.
        if r is not None:
            packet['clarification_transcript']=[dict(question_id=t.get('question',{}).get('question_id'),answer=t.get('answer'),available=t.get('available')) for t in r['transcript']]
            if 'validator_result' in r:packet['common_validator']=deepcopy(r['validator_result'])
            key[token]['model_tokens']=r.get('model_tokens')
        packets.append(packet)
    packet_sha=digest(packets)
    return dict(manifest_sha256=m['sha256'],packets=packets,packets_sha256=packet_sha),dict(manifest_sha256=m['sha256'],key=key,packets_sha256=packet_sha,key_sha256=digest(key))

def reviewer_gold(m):
    verify_manifest(m)
    return [dict(id=c['id'],source=c['source'],context=c['context'],author_confirmed_intent=c['author_confirmed_intent'],expected_hold=c['expected_hold'],reuse_expected=c['reuse_expected'],clarification_answers=c['clarification_answers']) for c in m['cases']]

def agreement(a,b):
    if not a:return dict(paired=0,exact_agreement=None,cohen_kappa=None)
    n=len(a);p=sum(x==y for x,y in zip(a,b))/n;ca=Counter(a);cb=Counter(b);e=sum(ca[x]*cb[x] for x in set(a)|set(b))/n**2
    return dict(paired=n,exact_agreement=p,cohen_kappa=(p-e)/(1-e) if e<1 else None)

def evaluate(m,packet_file,key_file,reviews,adjudications=()):
    verify_manifest(m)
    require(packet_file['manifest_sha256']==key_file['manifest_sha256']==m['sha256'],'review manifest mismatch')
    require(packet_file.get('packets_sha256')==key_file.get('packets_sha256')==digest(packet_file['packets']) and key_file.get('key_sha256')==digest(key_file['key']),'review packet/key integrity mismatch')
    packets={p['token']:p for p in packet_file['packets']};key=key_file['key']
    require(len(packets)==len(packet_file['packets'])==len(key)==len(m['cases'])*len(ARMS) and set(packets)==set(key),'incomplete or duplicate review schedule')
    require({(v['id'],v['arm']) for v in key.values()}=={(c['id'],a) for c in m['cases'] for a in ARMS},'invalid key coverage')
    require(all(p['id']==key[t]['id'] and p['state'] in ('review','failed_representation','not_evaluated') for t,p in packets.items()),'packet identity/state mismatch')
    require(type(reviews) is list and len(reviews)==2 and len({r.get('reviewer_id') for r in reviews})==2 and all(nonblank(r.get('reviewer_id')) and r.get('independent_attested') is True and r.get('manifest_sha256')==m['sha256'] and r.get('packets_sha256')==packet_file['packets_sha256'] for r in reviews),'two distinct attested independent reviewers required')
    def ratings(rows):
        d={}
        for r in rows:
            t=r.get('token');require(t in packets and packets[t]['state']=='review' and t not in d and r.get('outcome') in RATABLE and r.get('reuse_decision') in REUSE and nonblank(r.get('rationale')),'invalid reviewer rating')
            d[t]=(r['outcome'],r.get('reuse_decision'))
        return d
    a,b=[ratings(r['ratings']) for r in reviews]; adj=ratings(adjudications);both=sorted(set(a)&set(b));conflict={t for t in both if a[t]!=b[t]}
    require(set(adj)<=conflict,'adjudication only for disagreements')
    observations=[];unresolved=[]
    for t,p in packets.items():
        v=None
        if p['state']=='failed_representation':v=('failed_representation',None)
        elif p['state']=='review':
            if t in a and t in b:v=a[t] if a[t]==b[t] else adj.get(t)
            if v is None:unresolved.append(t)
        if v is not None:observations.append(dict(key[t],outcome=v[0],reuse_decision=v[1]))
    result=score(m['cases'],observations)
    for arm in ARMS:
        g=[r for r in result['rows'] if r['arm']==arm];metrics=result['arms'][arm];n=len(g);complete=metrics['complete']; expected={c['id']:c for c in m['cases']};holds=[r for r in g if expected[r['id']]['expected_hold']];nonholds=[r for r in g if not expected[r['id']]['expected_hold']]
        metrics['appropriate_hold']=dict(correct=sum(r['outcome']=='appropriate_hold' for r in holds),eligible=len(holds),rate=sum(r['outcome']=='appropriate_hold' for r in holds)/len(holds) if holds and complete else None)
        metrics['wrong_or_missed_rate']=metrics['wrong_plan_rate'];metrics['question_counts']=sum(p['questions'] or 0 for t,p in packets.items() if key[t]['arm']==arm and p['state']!='not_evaluated')
        metrics['observed_cases']=sum(r['outcome']!='not_evaluated' for r in g);metrics['total_planned']=n
        ledgers=[v.get('model_tokens') for v in key.values() if v['arm']==arm]
        metrics['token_ledgers_present']=sum(type(v) is int and v>=0 for v in ledgers)
        metrics['total_model_tokens']=sum(ledgers) if metrics['token_ledgers_present']==n else None
    paired=paired_comparison(m['cases'],result['rows'],heldout=m['split']=='heldout')
    return dict(paired_comparison=paired,manifest_sha256=m['sha256'],split=m['split'],classification='permission-cleared independent evaluation only if consent and reviewer attestations independently verified',reviewer_agreement=agreement([a[t][0] for t in both],[b[t][0] for t in both]),joint_rating_agreement=agreement([a[t] for t in both],[b[t] for t in both]),disagreements=len(conflict),unresolved_review_tokens=unresolved,**result)


def paired_comparison(cases,rows,*,heldout=False):
    """Compare the complete planned pairs, never a subset of successful plans.
    Group connected authors/templates for future cluster-aware inference; pilot
    effects are descriptive. No p-values or superiority declaration.
    """
    idx={(r['id'],r['arm']):r['outcome'] for r in rows}
    # Connected components: sharing either author or template creates a cluster.
    parent={c['id']:c['id'] for c in cases};first={}
    def root(x):
        while parent[x]!=x:x=parent[x]
        return x
    for c in cases:
        for k in ('author_group','template_group'):
            key=(k,c[k]);prev=first.setdefault(key,c['id']);parent[root(c['id'])]=root(prev)
    clusters=defaultdict(list)
    for c in cases:clusters[root(c['id'])].append(c['id'])
    out={};wrong={'wrong_plan','missed_action'}
    for a in ARMS:
        if a=='rc5':continue
        pairs=[(idx.get((c['id'],'rc5'),'not_evaluated'),idx.get((c['id'],a),'not_evaluated')) for c in cases]
        n=len(pairs);missing=sum('not_evaluated' in pair for pair in pairs)
        counts=Counter(pairs)
        usable=sum((x=='correct_usable')-(y=='correct_usable') for x,y in pairs)
        bad=sum((x in wrong)-(y in wrong) for x,y in pairs)
        out[a]=dict(planned_pairs=n,unobserved_pairs=missing,complete=missing==0,
            outcome_pairs=[dict(rc5=x,comparator=y,count=v) for (x,y),v in sorted(counts.items())],
            usable_rate_difference=usable/n if n and not missing else None,
            wrong_rate_difference=bad/n if n and not missing else None)
    return dict(classification='descriptive; no inference or superiority decision',heldout=heldout,connected_author_template_clusters=len(clusters),cluster_sizes=sorted(map(len,clusters.values())),comparators=out)

def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):
    with Path(p).open('x',encoding='utf-8') as f:json.dump(v,f,ensure_ascii=False,indent=2);f.write('\n')

def main():
    p=argparse.ArgumentParser();sub=p.add_subparsers(dest='action',required=True)
    f=sub.add_parser('freeze');f.add_argument('cases');f.add_argument('settings');f.add_argument('exclusions');f.add_argument('output');f.add_argument('--split',choices=('pilot','heldout'),required=True);f.add_argument('--pilot')
    b=sub.add_parser('blind');b.add_argument('manifest');b.add_argument('rows');b.add_argument('output')
    s=sub.add_parser('score');s.add_argument('manifest');s.add_argument('packets');s.add_argument('key');s.add_argument('reviews');s.add_argument('output');s.add_argument('--adjudications')
    a=p.parse_args()
    if a.action=='freeze':write(a.output,freeze(read(a.cases),read(a.settings),a.split,read(a.pilot) if a.pilot else None,read(a.exclusions)))
    elif a.action=='blind':
        m=read(a.manifest);packets,key=blind(m,read(a.rows));out=Path(a.output);out.mkdir(exist_ok=False);write(out/'review_packets.json',packets);write(out/'private_key.json',key);write(out/'reviewer_gold.json',reviewer_gold(m));write(out/'agent_inputs.json',public_manifest(m))
    else:write(a.output,evaluate(read(a.manifest),read(a.packets),read(a.key),read(a.reviews),read(a.adjudications) if a.adjudications else ()))
if __name__=='__main__':main()
