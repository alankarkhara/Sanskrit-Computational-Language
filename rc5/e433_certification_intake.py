"""Freeze independent comparative inputs without exposing private reference labels.
No participant recruitment, model inference or certification performed here.
"""
import hashlib,json,random
from copy import deepcopy
ARMS=('typed_json','independent_json_solver','native_scl','json_shared_scl')
CATEGORIES=('grammar','reference','implicit','temporal','quantified','subordinate','continuity','authority')
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
def freeze(cases,settings,development_hashes):
    if type(cases) is not list or not cases:raise ValueError('independent cases required')
    if set(settings)!={'seed','question_budget','token_budget','model_revision','adapter_hashes','rubric_hash'} or type(settings['seed']) is not int or any(type(settings[k]) is not int or settings[k]<0 for k in ('question_budget','token_budget')) or not settings['model_revision'] or set(settings['adapter_hashes'])!=set(ARMS):raise ValueError('settings')
    for h in [settings['rubric_hash'],*settings['adapter_hashes'].values()]:
        if type(h) is not str or len(h)!=64 or any(c not in '0123456789abcdef' for c in h):raise ValueError('unpinned artifact')
    ids=set();sources=set();counts={k:0 for k in CATEGORIES}
    for c in cases:
        if set(c)!={'id','category','source','context','author_group','template_group','origin','consent_ref','reference','answers'} or c['category'] not in counts or c['origin'] not in ('human','ai') or not all(type(c[k]) is str and c[k].strip() for k in ('id','source','author_group','template_group')) or type(c['context']) is not dict or type(c['reference']) is not dict or type(c['answers']) is not dict:raise ValueError('case contract')
        if c['origin']=='human' and not c['consent_ref']:raise ValueError('consent reference required')
        h=digest(c['source']);
        if c['id'] in ids or h in sources or h in development_hashes:raise ValueError('duplicate or development source')
        ids.add(c['id']);sources.add(h);counts[c['category']]+=1
    if len({c['origin'] for c in cases})!=1:raise ValueError('separate human and AI datasets')
    body=dict(cases=deepcopy(cases),settings=deepcopy(settings),categories=counts,development_hashes=sorted(set(development_hashes)));return dict(body=body,sha256=digest(body))
def packets(frozen):
    b=frozen['body'];
    if digest(b)!=frozen['sha256']:raise ValueError('manifest tampered')
    rng=random.Random(b['settings']['seed']);out=[];route={}
    for c in b['cases']:
        arms=list(ARMS);rng.shuffle(arms)
        for arm in arms:
            oid=digest([frozen['sha256'],c['id'],arm])[:24];route[oid]={'case':c['id'],'arm':arm};out.append(dict(id=oid,source=c['source'],context=deepcopy(c['context']),question_budget=b['settings']['question_budget'],token_budget=b['settings']['token_budget']))
    return out,route

def coverage(frozen,records):
    """Retain all planned slots; review status is not inferred from absent data."""
    _,route=packets(frozen);seen={}
    for r in records:
        k=r['id']
        if k not in route or k in seen:raise ValueError('unknown/duplicate slot')
        if r.get('status') not in ('valid','invalid','unavailable'):raise ValueError('status')
        seen[k]=deepcopy(r)
    return [dict(id=k,**v,record=seen.get(k),status=seen.get(k,{}).get('status','missing')) for k,v in route.items()]
