"""Additive temporal precision and clarification utilities, review-only.
Date-only deadlines explicitly require a calendar zone; never invent a clock time.
"""
from datetime import date,datetime
from zoneinfo import ZoneInfo
from functools import lru_cache
from rc5.e433_certification_intake import canonical,digest


def instant(text):
    if type(text) is not str or 'T' not in text: raise ValueError('explicit timestamp required')
    d=datetime.fromisoformat(text.replace('Z','+00:00'))
    if d.tzinfo is None or d.utcoffset() is None: raise ValueError('offset required')
    return d


def deadline_review(declaration,now):
    """Inclusive instant or inclusive local calendar date. No inferred zone/scope."""
    if type(declaration) is not dict or set(declaration)!={'precision','value','zone','scope'}:raise ValueError('deadline contract')
    scope=declaration['scope']
    if type(scope) is not list or not scope or any(type(x) is not str or not x for x in scope) or len(set(scope))!=len(scope):raise ValueError('explicit scope required')
    p=declaration['precision']; v=declaration['value']; z=declaration['zone']
    if p=='date':
        if type(v) is not str or date.fromisoformat(v).isoformat()!=v:raise ValueError('ISO calendar date required')
        target=date.fromisoformat(v)
        if z is None:return dict(status='hold',reason='calendar zone required',scope=scope,precision=p,value=v)
        zone=ZoneInfo(z)
        passed=None if now is None else instant(now).astimezone(zone).date()<=target
    elif p=='instant':
        if z is not None:raise ValueError('instant has explicit offset; separate zone not admitted')
        target=instant(v);passed=None if now is None else instant(now)<=target
    else:raise ValueError('precision')
    return dict(status='hold' if passed is not True else 'within_deadline',reason='clock unavailable' if passed is None else 'expired' if not passed else None,scope=scope,precision=p,value=v)


def clarify(candidates,fields,budget=16):
    """Exact minimax over supplied semantic fields. No probability/intent guessing.
    Candidate identity includes the full supplied semantic record. Identical records
    are deduplicated; fields must distinguish all alternatives or hold.
    """
    if type(candidates) is not list or type(fields) is not list or not all(type(c) is dict for c in candidates) or any(type(k) is not str for k in fields):raise ValueError('candidate contract')
    rows={digest(c):c for c in candidates}; ids=tuple(sorted(rows))
    if not ids:return dict(status='hold',reason='no candidates')
    if len(ids)>budget or budget>16:return dict(status='hold',reason='candidate budget')
    keys=sorted(set(fields).intersection(*(set(c) for c in rows.values())))
    def parts(state,k):
        p={}
        for i in state:p.setdefault(canonical(rows[i][k]),[]).append(i)
        return {a:tuple(v) for a,v in sorted(p.items())}
    @lru_cache(None)
    def best(state):
        if len(state)==1:return 0,None
        options=[]
        for k in keys:
            p=parts(state,k)
            if len(p)<2:continue
            costs=[best(v)[0] for v in p.values()]
            if all(v is not None for v in costs):options.append((1+max(costs),k))
        return min(options) if options else (None,None)
    cost,k=best(ids)
    if len(ids)==1:return dict(status='unique_candidate',remaining=list(ids),questions=0)
    if k is None:return dict(status='hold',reason='no separating question',remaining=list(ids))
    return dict(status='question',field=k,questions=cost,options=[dict(answer=a,candidates=list(v)) for a,v in parts(ids,k).items()])
