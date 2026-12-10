"""Bounded balanced fallback for signed clarification."""
from rc5.e436_semantics import clarify as exact
from rc5.e433_certification_intake import canonical,digest

def clarify(candidates,fields):
    """Exact minimax <=16; deterministic balanced partition up to 256.
    Larger sets: guarantee strict reduction, not optimal question count.
    """
    rows={digest(c):c for c in candidates};ids=sorted(rows)
    if len(ids)<=16:return exact(candidates,fields)
    if len(ids)>256:return dict(status='hold',reason='candidate budget',remaining=ids)
    keys=sorted(set(fields).intersection(*(set(c) for c in rows.values())))
    options=[]
    for k in keys:
        groups={}
        for i in ids:groups.setdefault(canonical(rows[i][k]),[]).append(i)
        if len(groups)>1:options.append((max(map(len,groups.values())),k,groups))
    # Check that available fields can distinguish every candidate before asking.
    if len({canonical([rows[i][k] for k in keys]) for i in ids})!=len(ids) or not options:return dict(status='hold',reason='no separating question',remaining=ids)
    _,k,groups=min(options,key=lambda t:t[:2]);return dict(status='question',field=k,questions=None,strategy='balanced_partition',options=[dict(answer=a,candidates=v) for a,v in sorted(groups.items())])
