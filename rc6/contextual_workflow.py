"""Source-bound, read-only direct-request review with explicit host context."""
import re
from dataclasses import asdict
from datetime import datetime
from rc6.review import Document, fingerprint, label_safe, norm
from rc6.workflow import Person

SCHEMA = 'scl.rc6.contextual-workflow/1'
PREFIX = 'SCL-CW1 '
MAX_CHARS = 4096
MAX_STEPS = 16
MAX_RECORDS = 256
_WORD = r"(?!(?:and|or|then|if|unless|except|before|after|at|to|with|from|version|now|not|only|please|when|until|once|without|approves|this|step|it)\b)[A-Za-z][A-Za-z0-9'-]*"
_NAME = rf"{_WORD}(?: {_WORD}){{0,4}}"
_TIME = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z|[+-][0-9]{2}:[0-9]{2})"
_DAY = r"Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday"
_STEP = re.compile(
    rf"(?:If (?P<approver>{_NAME}) approves this step, )?"
    rf"(?P<actor>{_NAME}), (?:please )?(?P<action>read|review|draft|update|email|share) "
    rf"(?:(?:the )(?P<object>{_NAME})(?:(?: version (?P<version>[1-9][0-9]{{0,5}}))|(?: from (?P<day>{_DAY})))?|(?P<pronoun>it))"
    rf"(?: (?P<relation>to|with) (?P<recipient>{_NAME}))?"
    rf"(?: (?P<bound>before|at) (?P<time>{_TIME}))?\.",
    re.I | re.ASCII,
)
_LINK = re.compile(r"\.[ \t\r\n]+(?:(?P<then>Then) |(?P<separate>Separately), )", re.I | re.ASCII)


def _inventory(documents, people):
    docs, persons = tuple(documents), tuple(people)
    if len(docs)+len(persons)>MAX_RECORDS:
        raise ValueError('inventory limit')
    for records, cls in ((docs, Document), (persons, Person)):
        if not all(type(r) is cls and type(r.aliases) is tuple and 0<len(r.aliases)<=32
                   and all(label_safe(v) for v in (r.key,r.label,r.provenance,*r.aliases))
                   for r in records):
            raise ValueError('invalid typed inventory')
        if len({r.key for r in records})!=len(records):
            raise ValueError('duplicate inventory identity')
    for d in docs:
        if (type(d.weekday) is not str or (d.weekday and not re.fullmatch(_DAY,d.weekday,re.I))
            or type(d.version) is not str or (d.version and not re.fullmatch(r'[1-9][0-9]{0,5}',d.version))
            or type(d.features) is not tuple or len(d.features)>32
            or not all(label_safe(v) for v in d.features)):
            raise ValueError('invalid document metadata')
    return docs,persons


def context_descriptor(documents, people, *, session, snapshot):
    """Host attests its exact scoped inventory; no context text is inferred."""
    if not label_safe(session) or not label_safe(snapshot):
        raise ValueError('invalid context boundary')
    docs,persons=_inventory(documents,people)
    digest=fingerprint([sorted((asdict(x) for x in docs),key=lambda x:x['key']),
                        sorted((asdict(x) for x in persons),key=lambda x:x['key'])])
    return {'rc6_context':dict(schema=SCHEMA,session=session,snapshot=snapshot,
                               inventory_digest=digest)}


def compile_contextual_workflow(packet, documents=(), people=(), *, session, snapshot):
    """Compile the entire supported direct request, or return no wire.

    Context must equal the descriptor for separately supplied host inventory.
    Unknown context, unresolved qualifiers, condition scope, and unsupported
    source are not discarded. No speech act is treated as a permission.
    """
    base=dict(schema=SCHEMA,status='unsupported',wire=None,steps=[],questions=[],
              authorized=False,executed=False,execution_eligible=False)
    def hold(reason):
        return dict(base,reason=reason)
    try:
        docs,persons=_inventory(documents,people)
        if (type(packet) is not dict or set(packet)!={'language','source','context'}
            or packet['language']!='english' or type(packet['source']) is not str
            or packet['context']!=context_descriptor(docs,persons,session=session,snapshot=snapshot)):
            return hold('uncompiled_or_mismatched_context')
        source=packet['source']
        if not 0<len(source)<=MAX_CHARS or not source.isascii():
            return hold('source_limit_or_profile')
        matches=[]; start=0; dependency=None; link=None
        for separator in [*_LINK.finditer(source),None]:
            end=separator.start()+1 if separator else len(source)
            m=_STEP.fullmatch(source,start,end)
            if m is None or len(matches)>=MAX_STEPS:
                return hold('unrecognized_whole_source')
            f=m.groupdict()
            if (f['relation'] or None) != {'email':'to','share':'with'}.get(f['action'].lower()):
                return hold('recipient_action_mismatch')
            if f['pronoun'] and dependency is None:
                return hold('unbound_object_antecedent')
            if f['time']:
                datetime.fromisoformat(f['time'].upper().replace('Z','+00:00'))
            matches.append((m,dependency,link))
            if not separator:break
            dependency=len(matches) if separator['then'] else None
            link=dict(kind='then' if separator['then'] else 'separately',
                      start=separator.start()+1,end=separator.end(),
                      text=source[separator.start()+1:separator.end()])
            start=separator.end()
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError):
        return hold('invalid_source_or_context')

    questions=[];steps=[]
    def bind(m,field,records,step,*,version=None,day=None):
        raw=m[field]
        if raw is None:return None
        choices=[r for r in records if norm(raw) in map(norm,r.aliases)
                 and (version is None or r.version==version)
                 and (day is None or norm(r.weekday)==norm(day))]
        opts=[dict(id=r.key,label=r.label,provenance=r.provenance) for r in sorted(choices,key=lambda r:r.key)]
        if len(opts)!=1:
            questions.append(dict(step=step,field=field,source=raw,
                                  version=version,weekday=day,options=opts,
                                  reason='multiple_matches' if opts else 'missing_evidence'))
            return None
        return opts[0]
    def span(m,field=0):
        return dict(start=m.start(field),end=m.end(field),text=m[field])
    for i,(m,dependency,link) in enumerate(matches,1):
        obj=steps[dependency-1]['object'] if m['pronoun'] else bind(
            m,'object',docs,i,version=m['version'],day=m['day'])
        approver=bind(m,'approver',persons,i)
        steps.append(dict(id=i,speech_act='direct_request',action=m['action'].lower(),
                          actor=bind(m,'actor',persons,i),object=obj,
                          recipient=bind(m,'recipient',persons,i),after_step=dependency,connector=link,
                          object_antecedent=dependency if m['pronoun'] else None,
                          document_qualifier=dict(version=m['version'],weekday=m['day']),
                          guard=dict(kind='approval',scope=[i],by=approver,state='unverified')
                          if m['approver'] else None,
                          time=dict(kind=m['bound'].lower(),value=m['time']) if m['time'] else None,
                          source_span=span(m),
                          role_spans={f:span(m,f) for f in ('actor','object','pronoun','recipient','approver','version','day','time')
                                      if m[f] is not None}))
    result=dict(base,source=source,context=packet['context'],steps=steps,questions=questions)
    if questions:return dict(result,status='needs_clarification')
    # Canonical source-bound review, independently reproduced by verification.
    import json
    payload=dict(schema=SCHEMA,source=source,context=packet['context'],steps=steps,
                 purpose='semantic_review_only',authorized=False,executed=False,execution_eligible=False)
    wire=PREFIX+json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    return dict(result,status='compiled_bounded_review',wire=wire)


def verify_contextual_workflow(wire,packet,documents=(),people=(),*,session,snapshot):
    """Re-run the grammar and exact context binding; never accept edited wire."""
    if type(wire) is not str or not wire.startswith(PREFIX) or len(wire)>524288:
        return None
    result=compile_contextual_workflow(packet,documents,people,session=session,snapshot=snapshot)
    return result if result['status']=='compiled_bounded_review' and result['wire']==wire else None
