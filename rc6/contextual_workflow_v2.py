"""Opt-in bounded contextual workflow review, including negative and temporal scope."""
import json
import re
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from importlib.resources import files
from rc6.contextual_workflow import (_inventory, context_descriptor, _NAME, _DAY, _TIME,
                                     MAX_CHARS, MAX_STEPS)
from rc6.review import norm

SCHEMA='scl.rc6.contextual-workflow/2'
PREFIX='SCL-CW2 '
TZDATA_VERSION='2026.6'
_FLAGS=re.I | re.ASCII
_GROUP=re.compile(rf"If (?P<approver>{_NAME}) approves all steps, ",_FLAGS)
_GUARD=re.compile(rf"If (?P<approver>{_NAME}) approves this step, ",_FLAGS)
_LINK=re.compile(r"\.[ \t\r\n]+(?:(?P<then>Then) |(?P<separate>Separately), )",_FLAGS)
_STEP=re.compile(
    rf"(?P<actor>{_NAME}), (?:please )?(?P<negative>do not )?(?P<action>read|review|draft|update|email|share) "
    rf"(?:(?:the document from step (?P<ref>[1-9][0-9]*))|(?:the )(?P<object>{_NAME})"
    rf"(?:(?: version (?P<version>[1-9][0-9]{{0,5}}))|(?: from (?P<day>{_DAY})))?|(?P<pronoun>it))"
    rf"(?: (?P<relation>to|with) (?P<recipient>{_NAME}))?"
    rf"(?: (?P<bound>before|at) (?:(?P<time>{_TIME})|(?P<local>[0-9]{{2}}:[0-9]{{2}}) (?P<relative>today|tomorrow)))?\.",_FLAGS)


def _clock(clock,zone):
    if (type(clock) is not str or not re.fullmatch(_TIME,clock) or not clock.endswith('Z')
        or type(zone) is not str or not zone or len(zone)>100):
        raise ValueError('explicit UTC observation and IANA zone required')
    import tzdata
    parts=zone.split('/')
    if tzdata.__version__!=TZDATA_VERSION or any(
            p in ('','.','..') or not re.fullmatch(r'[A-Za-z0-9_+.-]+',p) for p in parts):
        raise ValueError('pinned IANA timezone database required')
    with files('tzdata.zoneinfo').joinpath(*parts).open('rb') as f:
        tz=ZoneInfo.from_file(f,key=zone)
    return datetime.fromisoformat(clock.replace('Z','+00:00')),tz


def context_descriptor_v2(documents,people,*,session,snapshot,clock,zone):
    """Bind independent host inventory, observation clock and IANA timezone."""
    _clock(clock,zone)
    context=context_descriptor(documents,people,session=session,snapshot=snapshot)
    context['rc6_context'].update(schema=SCHEMA,clock=clock,zone=zone,tzdata_version=TZDATA_VERSION)
    return context


def _relative_time(anchor,tz,hour_minute,day):
    h,m=map(int,hour_minute.split(':'))
    date=anchor.astimezone(tz).date()+timedelta(days=int(day.lower()=='tomorrow'))
    local=datetime(date.year,date.month,date.day,h,m)
    candidates=set()
    for fold in (0,1):
        aware=local.replace(tzinfo=tz,fold=fold)
        utc=aware.astimezone(timezone.utc)
        if utc.astimezone(tz).replace(tzinfo=None)==local:candidates.add(utc)
    if len(candidates)!=1:return None
    return next(iter(candidates)).isoformat().replace('+00:00','Z')


def compile_contextual_workflow_v2(packet,documents=(),people=(),*,session,snapshot,clock=None,zone=None):
    """Whole-source review. No implicit conjunction, clock, identity or permission."""
    base=dict(schema=SCHEMA,status='unsupported',wire=None,steps=[],questions=[],
              authorized=False,executed=False,execution_eligible=False)
    def hold(reason):return dict(base,reason=reason)
    def span(m,field=0):return dict(start=m.start(field),end=m.end(field),text=m[field])
    try:
        docs,persons=_inventory(documents,people)
        anchor,tz=_clock(clock,zone)
        if (type(packet) is not dict or set(packet)!={'language','source','context'}
            or packet['language']!='english' or type(packet['source']) is not str
            or packet['context']!=context_descriptor_v2(docs,persons,session=session,snapshot=snapshot,clock=clock,zone=zone)):
            return hold('uncompiled_or_mismatched_context')
        source=packet['source']
        if not 0<len(source)<=MAX_CHARS or not source.isascii():return hold('source_limit_or_profile')
        group=_GROUP.match(source);start=group.end() if group else 0
        matches=[];dependency=None;link=None
        for separator in [*_LINK.finditer(source),None]:
            end=separator.start()+1 if separator else len(source)
            guards=[];step_start=start
            while (g:=_GUARD.match(source,start,end)) is not None:
                if len(guards)>=2:return hold('nested_guard_limit')
                guards.append(g);start=g.end()
            m=_STEP.fullmatch(source,start,end)
            if m is None or len(matches)>=MAX_STEPS:return hold('unrecognized_whole_source')
            f=m.groupdict()
            if (f['relation'] or None)!={'email':'to','share':'with'}.get(f['action'].lower()):
                return hold('recipient_action_mismatch')
            if dependency and matches[dependency-1][0]['negative']:return hold('dependency_after_prohibition')
            ref=int(f['ref']) if f['ref'] else dependency if f['pronoun'] else None
            if (f['pronoun'] or f['ref']) and (ref is None or not 1<=ref<=len(matches) or matches[ref-1][0]['negative']):
                return hold('invalid_object_antecedent')
            time=None
            if f['time']:
                datetime.fromisoformat(f['time'].upper().replace('Z','+00:00'))
                time=dict(kind=f['bound'].lower(),value=f['time'],resolution='absolute')
            elif f['local']:
                resolved=_relative_time(anchor,tz,f['local'],f['relative'])
                time=dict(kind=f['bound'].lower(),value=resolved,resolution='host_local_calendar',
                          local=f['local'],day=f['relative'].lower(),zone=zone,clock=clock)
            matches.append((m,dependency,link,ref,guards,step_start,time))
            if not separator:break
            dependency=len(matches) if separator['then'] else None
            link=dict(kind='then' if dependency else 'separately',start=separator.start()+1,
                      end=separator.end(),text=source[separator.start()+1:separator.end()])
            start=separator.end()
        if group and len(matches)<2:return hold('global_scope_requires_multiple_steps')
    except (ValueError,TypeError,KeyError,OverflowError,AttributeError,ZoneInfoNotFoundError,OSError,ImportError):
        return hold('invalid_source_or_context')
    questions=[];steps=[]
    def bind(m,field,records,step,version=None,day=None):
        raw=m[field]
        if raw is None:return None
        choices=[r for r in records if norm(raw) in map(norm,r.aliases)
                 and (version is None or r.version==version) and (day is None or norm(r.weekday)==norm(day))]
        opts=[dict(id=r.key,label=r.label,provenance=r.provenance) for r in sorted(choices,key=lambda r:r.key)]
        if len(opts)!=1:
            questions.append(dict(step=step,field=field,source=raw,version=version,weekday=day,options=opts,
                                  reason='multiple_matches' if opts else 'missing_evidence',span=span(m,field)))
            return None
        return opts[0]
    def approval(m,scope,step):
        return dict(kind='approval',scope=scope,by=bind(m,'approver',persons,step),
                    state='unverified',source_span=span(m))
    global_guard=approval(group,list(range(1,len(matches)+1)),None) if group else None
    for i,(m,dependency,link,ref,guards,start,time) in enumerate(matches,1):
        obj=deepcopy(steps[ref-1]['object']) if ref else bind(m,'object',docs,i,m['version'],m['day'])
        if time and time['value'] is None:
            questions.append(dict(step=i,field='time',reason='ambiguous_or_nonexistent_local_time',options=[]))
        steps.append(dict(id=i,speech_act='prohibit' if m['negative'] else 'request',action=m['action'].lower(),
                          actor=bind(m,'actor',persons,i),object=obj,recipient=bind(m,'recipient',persons,i),
                          after_step=dependency,connector=link,object_antecedent=ref,
                          document_qualifier=dict(version=m['version'],weekday=m['day']),
                          guards=[approval(g,[i],i) for g in guards],guard_connective='all',
                          time=time,source_span=dict(start=start,end=m.end(),text=source[start:m.end()]),
                          role_spans={f:span(m,f) for f in ('actor','object','pronoun','ref','recipient','version','day','time','local','relative','negative') if m[f] is not None}))
    # Conservative overlap: same grounded action tuple with opposite force.
    # Do not assume guards or deadlines disambiguate applicability.
    def role_key(s):
        return (s['action'],(s['actor'] or {}).get('id'),(s['object'] or {}).get('id'),
                (s['recipient'] or {}).get('id'))
    for i,a in enumerate(steps):
        for b in steps[i+1:]:
            if a['speech_act']!=b['speech_act'] and a['actor'] and a['object'] and role_key(a)==role_key(b):
                questions.append(dict(step=b['id'],other_step=a['id'],field='scope',reason='possible_prohibition_conflict',options=[]))
    # If explicit ordered steps have incompatible known time constraints,
    # preserve the entire request but require clarification instead of compiling.
    for step in steps:
        t=step['time']; prior=step['after_step']
        while prior and t and t['value'] and step['speech_act']=='request':
            p=steps[prior-1];pt=p['time']
            if pt and pt['value'] and pt['kind']=='at' and p['speech_act']=='request':
                to_dt=lambda x:datetime.fromisoformat(x.upper().replace('Z','+00:00'))
                if to_dt(t['value'])<=to_dt(pt['value']):
                    questions.append(dict(step=step['id'],other_step=prior,field='time',
                                          reason='possible_temporal_dependency_conflict',options=[]))
            prior=p['after_step']
    result=dict(base,source=source,context=deepcopy(packet['context']),steps=steps,global_guard=global_guard,
                questions=questions)
    if questions:return dict(result,status='needs_clarification')
    payload=dict(schema=SCHEMA,source=source,context=packet['context'],steps=steps,global_guard=global_guard,
                 purpose='semantic_review_only',authorized=False,executed=False,execution_eligible=False)
    wire=PREFIX+json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
    return dict(result,status='compiled_bounded_review',wire=wire)


def verify_contextual_workflow_v2(wire,packet,documents=(),people=(),*,session,snapshot,clock=None,zone=None):
    """Replay using separately supplied host clock and inventory."""
    if type(wire) is not str or not wire.startswith(PREFIX) or len(wire)>524288:return None
    r=compile_contextual_workflow_v2(packet,documents,people,session=session,snapshot=snapshot,clock=clock,zone=zone)
    return r if r['status']=='compiled_bounded_review' and r['wire']==wire else None
