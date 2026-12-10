"""E2.4: signed, anchored review-only clarification sessions.

Bounded native deadline/success-trigger dialogue and ordered document selection.
The trusted controller must supply the current head, public key, run identity,
plan version and verified snapshot; the signer's identity and evidence provenance
are outside this module. No authorization or execution is possible here.
"""
from copy import deepcopy
from rc5.clarification import confirm, revalidate, digest
from rc5.canonical import canonical
from rc5.workflow import dependencies
from core080.workflow_clarification_rc4 import dialogue
from core080.grounded089 import sign, signature_ok
from rc4_workflow_carry_demo import OPS

DIALOGUE_SCHEMA = 'scl.clarification-session.rc5/1'
SELECTION_SCHEMA = 'scl.selection-confirmation.rc5/1'

def _seal(body, key):
    body = deepcopy(body)
    return {'body': body, 'signature': sign(key, body)}

def head(envelope):
    return digest(envelope)

def _text(x):
    return type(x) is str and bool(x.strip())

def _ids(xs, min_count=0):
    return (type(xs) is list and len(xs) >= min_count and
            all(_text(x) for x in xs) and len(set(xs)) == len(xs))

def _open(envelope, trusted_pub, trusted_head, schema, run_id):
    if not _text(trusted_head) or not _text(run_id):
        raise ValueError('trusted current head and run required')
    if type(envelope) is not dict or set(envelope) != {'body','signature'}:
        raise ValueError('missing or malformed signed review record')
    b = envelope['body']
    if (head(envelope) != trusted_head or type(b) is not dict or
        b.get('schema') != schema or b.get('run_id') != run_id or
        b.get('authorized') is not False or b.get('executed') is not False or
        not signature_ok(trusted_pub, b, envelope['signature'])):
        raise ValueError('signature, trusted head, schema or run mismatch')
    return deepcopy(b)

def _result(status, reason, **kw):
    return dict(status=status, reason=reason, review_required=True,
                authorized=False, executed=False, **kw)

def _doc_fact(snapshot, obj):
    """A missing version or text is lost evidence, not a different verified fact."""
    ob = snapshot.get('objects', {}).get(obj)
    if type(ob) is not dict or not _text(ob.get('type')):
        return None
    v, st = ob.get('version'), ob.get('state')
    if not (type(v) is int and v >= 0 or _text(v)):
        return None
    if type(st) is not dict or type(st.get('text')) is not str:
        return None
    return {'type':ob['type'], 'version':v, 'text':st['text']}

def _premises(source, snapshot, answers):
    """Conservative projection for the two supported native question kinds.

    Binds all candidate paragraphs (not just their labels), the current menu,
    referenced document editions/content, and the verified prior-review field
    relevant to this particular question. Unrelated documents, display fields,
    and the other question's prior-review field are not projected.
    """
    q, f, required = dependencies(source, snapshot, operations=OPS, answers=answers)
    if q['kind'] not in ('deadline_scope','success_trigger'):
        raise ValueError('question kind not integrated in E2.4')
    f['candidate_semantics'] = sorted(f['candidate_semantics'], key=canonical)
    for k in required:
        if k.startswith('object:'):
            value = _doc_fact(snapshot,k.split(':',1)[1])
            if value is None:
                f.pop(k,None)
            else:
                f[k] = value
    name = 'review_context:' + q['field']
    required.append(name)
    value = snapshot.get('review_context',{}).get(q['field'])
    step_ids = {s['id'] for p in f['candidate_semantics'] for s in p['steps']}
    if _ids(value) and set(value) <= step_ids:
        f[name] = value
    return q,f,sorted(set(required))

def _challenge(q,f,required,trusted_head,run_id):
    if set(required)-set(f):
        return None
    # Bind the pending reply to the current relevant facts and signed head,
    # not merely the native question's wording. A different relevant context
    # invalidates an old pending reply even if the native question ID is stable.
    return digest(dict(run_id=run_id,head=trusted_head,question_id=q['id'],
                       premises={k:digest(f[k]) for k in required}))

def start(source, run_id, plan_version, key):
    if not all(_text(x) for x in (source,run_id,plan_version)):
        raise ValueError('source, run and plan version required')
    return _seal(dict(schema=DIALOGUE_SCHEMA,run_id=run_id,
                      source_at_start=source,plan_version=plan_version,
                      previous_head=None,records=[],authorized=False,executed=False),key)

def replay(envelope, trusted_pub, trusted_head, *, source, run_id, plan_version, snapshot):
    """Revalidate signed answers in order, stopping at the first invalid premise.

    A signed earlier head is insufficient: the controller must independently
    know which head is current. The signer attests to a recorded answer, not to
    the truth of external events or to execution authority.
    """
    used=[]; events=[]
    try:
        if not _text(plan_version) or type(snapshot) is not dict:
            raise ValueError('current plan and verified snapshot required')
        body=_open(envelope,trusted_pub,trusted_head,DIALOGUE_SCHEMA,run_id)
        records=body['records']
        if type(records) is not list or len(records)>32:
            raise ValueError('invalid ordered answer history')
        for entry in records:
            d=dialogue(source,operations=OPS,answers=used)
            if d['status']!='clarification_required':
                return _result('hold','current native menu no longer matches answer history',
                               valid_prefix=len(used),events=events,answers=used,dialogue=d)
            q,f,required=_premises(source,snapshot,used)
            rec=entry['record']
            if (rec['answer']!=entry['answer']['value'] or rec['question']!=entry['question']['question'] or
                entry['question']['field']!=q['field']):
                return _result('hold','answer or native question binding not verified',valid_prefix=len(used),events=events,answers=used,dialogue=d)
            check=revalidate(rec,question=q['question'],run_id=run_id,plan_version=plan_version,facts=f,required=required)
            ev=dict(field=q['field'],decision=check['decision'],reason=check['reason'],
                    missing=check['missing'],changed=check['changed'],confirmed_plan_version=rec['plan_version'])
            events.append(ev)
            if check['decision']!='reuse':
                return _result(check['decision'],check['reason'],valid_prefix=len(used),events=events,
                               answers=used,dialogue=d,challenge_id=_challenge(q,f,required,trusted_head,run_id))
            options=[o for o in q['options'] if canonical(o['value'])==canonical(check['answer'])]
            if len(options)!=1:
                return _result('hold','confirmed value not uniquely admitted by current menu',valid_prefix=len(used),events=events,answers=used,dialogue=d)
            used.append({'question_id':q['id'],'option_id':options[0]['id']})
        d=dialogue(source,operations=OPS,answers=used)
        challenge_id=None
        if d['status']=='clarification_required':
            q,f,required=_premises(source,snapshot,used)
            missing=sorted(set(required)-set(f))
            if missing:
                return _result('hold','required evidence missing before next confirmation',valid_prefix=len(used),events=events,answers=used,dialogue=d,missing=missing)
            challenge_id=_challenge(q,f,required,trusted_head,run_id)
        if d['status'] not in ('clarification_required','confirm_interpretation'):
            return _result('hold','native interpretation unresolved or conflicting',valid_prefix=len(used),events=events,answers=used,dialogue=d)
        return _result(d['status'],'validated answer prefix; native review only',valid_prefix=len(used),events=events,answers=used,dialogue=d,challenge_id=challenge_id)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError) as exc:
        return _result('hold',str(exc),valid_prefix=len(used),events=events,answers=used)

def advance(envelope, trusted_pub, trusted_head, *, source, run_id, plan_version, snapshot, reply, key):
    """Append an explicit human/controller-confirmed option. No auto-selection.

    On reask, only the validated prefix is retained in the new signed revision;
    the previous head remains in the new envelope and the caller must archive
    the superseded envelope. On missing evidence, even an offered reply is held.
    """
    r=replay(envelope,trusted_pub,trusted_head,source=source,run_id=run_id,plan_version=plan_version,snapshot=snapshot)
    if r['status'] not in ('clarification_required','reask'):
        raise ValueError('no admissible active clarification: '+r['status'])
    q,f,required=_premises(source,snapshot,r['answers'])
    if (type(reply) is not dict or set(reply)!={'question_id','option_id','challenge_id'} or reply['question_id']!=q['id'] or
        reply['challenge_id']!=_challenge(q,f,required,trusted_head,run_id) or reply['challenge_id'] is None):
        raise ValueError('reply not bound to current native question')
    option=next((o for o in q['options'] if o['id']==reply['option_id']),None)
    if option is None:
        raise ValueError('option not admitted')
    rec=confirm(q['question'],deepcopy(option['value']),run_id,plan_version,f,required)
    b=_open(envelope,trusted_pub,trusted_head,DIALOGUE_SCHEMA,run_id)
    b['records']=b['records'][:r['valid_prefix']]+[dict(source=source,question=deepcopy(q),
        answer={'option_id':option['id'],'value':deepcopy(option['value']),'challenge_id':reply['challenge_id']},record=rec)]
    b.update(plan_version=plan_version,previous_head=trusted_head)
    result=_seal(b,key)
    if not signature_ok(trusted_pub,result['body'],result['signature']):
        raise ValueError('new record signed by unexpected key')
    return result

def confirm_selection(reviewed_order, count, snapshot, run_id, plan_version, key):
    if (type(count) is not int or count<1 or not _ids(reviewed_order,count) or
        not _text(run_id) or not _text(plan_version)):
        raise ValueError('invalid reviewed order, count or identity')
    selected=reviewed_order[:count]
    facts={obj:_doc_fact(snapshot,obj) for obj in selected}
    if any(v is None for v in facts.values()):
        raise ValueError('review-time selected object evidence missing')
    return _seal(dict(schema=SELECTION_SCHEMA,run_id=run_id,plan_version=plan_version,
        question='Which ordered prefix was confirmed?',answer=selected,reviewed_order=reviewed_order,
        count=count,dependencies={k:digest(v) for k,v in facts.items()},authorized=False,executed=False),key)

def selection_handoff(envelope,trusted_pub,trusted_head,*,current_order,snapshot,run_id,plan_version):
    try:
        b=_open(envelope,trusted_pub,trusted_head,SELECTION_SCHEMA,run_id)
        count=b['count']; reviewed=b['reviewed_order']; selected=b['answer']
        if (not _text(plan_version) or type(count) is not int or count<1 or
            not _ids(reviewed,count) or reviewed[:count]!=selected or
            set(b['dependencies'])!=set(selected) or not _ids(current_order,count)):
            raise ValueError('missing or invalid review/current ordered identity evidence')
        current={obj:_doc_fact(snapshot,obj) for obj in selected}
        # Even for a changed order, never treat missing evidence as verified change.
        missing=[k for k,v in current.items() if v is None]
        if missing:
            return _result('hold','selected object evidence missing',missing=missing,answer=None)
        changed=[k for k,v in current.items() if digest(v)!=b['dependencies'][k]]
        if changed or current_order[:count]!=selected:
            return _result('reask','selected prefix or its verified content/version changed',changed=changed,answer=None)
        return _result('reuse','same selected ordered prefix and verified editions',answer=deepcopy(selected))
    except (ValueError,TypeError,KeyError,AttributeError) as exc:
        return _result('hold',str(exc),answer=None)
