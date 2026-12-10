"""Bounded joint review over G5.1 parses and explicit typed workflow domains.
No extraction of unrestricted prose, no authorization or execution. Context is
caller-supplied; unknown evidence does not eliminate a semantic candidate.
"""
from itertools import product
from functools import lru_cache
from datetime import datetime
from rc5.e210_morphology import compile_generated
from rc5.canonical import canonical

MAX_ROWS=256
FIELDS=('actor','object','role','scope','trigger','deadline')

def instant(s):
    if type(s) is not str: raise ValueError('timestamp must be explicit')
    d=datetime.fromisoformat(s)
    if d.tzinfo is None: raise ValueError('timezone required')
    return d

def solve(source, objects, scopes, triggers, deadlines, *, role_required=None, actor_required=None, object_required=None, scope_required=None, trigger_required=None, deadline_required=None, completed=None, permission=None, now=None):
    """Objects are typed identity/version records: id, lemma, version, approved.
    Scopes: share/read/both; triggers: after_success/after_request. Deadline
    values are ISO offset timestamps or None (explicit no deadline).
    Required fields are trusted explicit semantic constraints, not guesses.
    """
    out=dict(profile='J5.1',status='unsupported',candidates=[],authorized=False,executed=False)
    try:
        g=compile_generated(source)
        if g['status']=='unsupported': return dict(out,reason=g.get('reason','grammar unsupported'))
        if g['status']=='hold': return dict(out,status='hold',reason=g.get('reason','grammar hold'))
        if type(objects) is not list or not objects or len(objects)>16: raise ValueError('bounded object domain')
        if any(type(o) is not dict or set(o)!={'id','lemma','version','approved'} or any(type(o[k]) is not str or not o[k] for k in ('id','lemma','version')) or (o['approved'] is not None and type(o['approved']) is not bool) for o in objects): raise ValueError('object contract')
        if len({(o['id'],o['version']) for o in objects})!=len(objects): raise ValueError('duplicate object identity/version')
        for seq,allowed in ((scopes,{'share','read','both'}),(triggers,{'after_success','after_request'})):
            if type(seq) is not list or not seq or any(x not in allowed for x in seq): raise ValueError('workflow domain')
        if type(deadlines) is not list or not deadlines: raise ValueError('deadline domain')
        for d in deadlines:
            if d is not None: instant(d)
        if now is not None: instant(now)
        for flag in (completed,permission):
            if flag is not None and type(flag) is not bool: raise ValueError('three-valued evidence required')
        if len(g['candidates'])*len(objects)*len(scopes)*len(triggers)*len(deadlines)>MAX_ROWS: raise ValueError('candidate budget exceeded')
        rows={}; rejected=0
        for parse,o,scope,trigger,deadline in product(g['candidates'],objects,scopes,triggers,deadlines):
            roles=parse['base']['roles']; actor=roles.get('kartā',{}).get('lemma')
            matches=[r for r in ('karma','adhikaraṇa') if roles.get(r,{}).get('lemma')==o['lemma']]
            if not matches: rejected+=1; continue
            for role in matches:
                row=dict(actor=actor,object=[o['id'],o['version']],role=role,scope=scope,trigger=trigger,deadline=deadline,grammar=parse)
                checks=((actor_required,actor),(object_required,row['object']),(role_required,role),(scope_required,scope),(trigger_required,trigger),(deadline_required,deadline))
                if any(req is not None and req!=val for req,val in checks): rejected+=1;continue
                # Disposition is separate from meaning. Expiry applies to the
                # reviewed read step only when that step is within the scope.
                blockers=[]
                if o['approved'] is not True: blockers.append('approval_unknown' if o['approved'] is None else 'not_approved')
                if trigger=='after_success' and completed is not True: blockers.append('completion_unknown' if completed is None else 'not_completed')
                if permission is not True: blockers.append('permission_unknown' if permission is None else 'permission_denied')
                if deadline is not None and scope in ('read','both'):
                    if now is None: blockers.append('clock_unknown')
                    elif instant(now)>instant(deadline): blockers.append('deadline_expired')
                row['blockers']=blockers;row['disposition']='denied' if permission is False else 'hold' if blockers else 'review_ready'
                rows[canonical(row)]=row
        result=[rows[k] for k in sorted(rows)]
        if len(result)>MAX_ROWS: raise ValueError('candidate budget exceeded')
        return dict(out,status='conflict' if not result else 'single' if len(result)==1 else 'ambiguous',candidates=result,rejected=rejected,rules=g['rules'])
    except (ValueError,TypeError,KeyError,OverflowError) as e:return dict(out,status='hold',reason=str(e))

def optimal_question(rows, costs=None):
    """Exact minimax decision tree over admissible field questions, <=16 rows.
    Positive integer costs. Does not infer answers or ask for authority.
    Returns unresolved if available fields cannot distinguish full parses.
    """
    costs={k:1 for k in FIELDS} if costs is None else costs
    if not 1<=len(rows)<=16 or not costs or any(k not in FIELDS or type(v) is not int or v<=0 for k,v in costs.items()):raise ValueError('bounded question contract')
    vals={k:[canonical(r[k]) for r in rows] for k in costs}
    @lru_cache(None)
    def opt(ids):
        if len(ids)<=1:return (0,None)
        best=(float('inf'),None)
        for k in sorted(costs):
            groups={}
            for i in ids:groups.setdefault(vals[k][i],[]).append(i)
            if len(groups)<2:continue
            score=costs[k]+max(opt(tuple(v))[0] for v in groups.values())
            if score<best[0]:best=(score,k)
        return best
    cost,k=opt(tuple(range(len(rows))))
    return dict(question=k,worst_cost=None if cost==float('inf') else cost,status='resolved' if len(rows)==1 else 'ask' if k else 'unresolved')
