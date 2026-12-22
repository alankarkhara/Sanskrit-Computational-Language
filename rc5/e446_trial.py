"""Two-arm open-prose trial, with equal factual context and token budgets.
No reference labels in agent prompts. Model responses remain advisory.
"""
from copy import deepcopy
from rc5 import prose_model as raw, e446_hybrid as hybrid
from rc5.no_scl_trial import Meter,CONTROLLER,CP,SENDER,SP
from rc5.e436_semantics import digest

ARMS=('no_scl','scl');MODES=('human_to_agent','agent_to_agent')

def annotations(report):
    """Compact review projection. Full signed proof remains separately auditable.
    No claim that local hypotheses are globally binding in mixed prose.
    """
    if report['mode']=='ordinary_prose':return None
    def project(r):
        rv=r['review'];return dict(status=rv.get('status'),candidates=[c.get('semantic',c.get('events')) for c in rv.get('candidates',[])],issue=rv.get('issue'),reason=rv.get('reason'),execution_eligible=False)
    if report['mode']=='full_scl':return dict(mode='whole_source',review=project(report['whole_review']))
    return dict(mode='local_hypotheses_not_global_constraints',spans=[dict(start=x['start'],end=x['end'],review=project(x['review'])) for x in report['local_hypotheses']])

def trial(case,arm,mode,backend,token_budget=16000,question_budget=2,ask=None):
    if arm not in ARMS or mode not in MODES or type(token_budget) is not int or token_budget<1 or type(question_budget) is not int or not 0<=question_budget<=16:raise ValueError('trial contract')
    p=deepcopy(case['packet']);ctx=deepcopy(case.get('public_context',raw.factual_context(p['context'])));s=p['source'];m=Meter(backend,token_budget)
    out=dict(id=case['id'],arm=arm,mode=mode,route='ordinary_prose',status='unavailable',model_revision=getattr(backend,'revision',None),fixture_backend=bool(getattr(backend,'fixture',False)),questions=[],answers=[],wire=None,wire_bytes=None,wire_tokens=None,proof_bytes=None,proof_tokens=None,protected=None,output=None,authorized=False,executed=False)
    try:
        report=None;ann=None
        if arm=='scl':
            report=hybrid.analyze(p);ann=annotations(report);out['route']=report['mode'];out['protected']=report
        # Ordinary fallback and no-SCL use byte-identical prompts and model wire.
        def call_stage(incoming=None):
            while True:
                v=raw.parse(m.call(raw.prompt(s,ctx,incoming=incoming,answers=out['answers'],annotations=ann)))
                if not v['questions'] or len(out['questions'])>=question_budget or ask is None:return v
                q=next((x for x in v['questions'] if x not in out['questions']),None)
                if q is None:return v
                out['questions'].append(q);available,answer=ask(q)
                if not available:return v
                out['answers'].append(dict(question=q,answer=answer))
        sender=call_stage();out['sender']=sender;out['output']=sender
        if mode=='agent_to_agent':
            wire=dict(source=s,sender_interpretation=sender,confirmed_answers=deepcopy(out['answers']))
            if ann:
                # The native proof is carried and independently verified. Model
                # sees only the compact projection; account for proof overhead.
                session=case['id']+'-'+mode;head=digest(ctx);proof=hybrid.handoff(p,session,head,SENDER)
                proof_text=raw.dump(proof);out['proof_bytes']=len(proof_text.encode());out['proof_tokens']=backend.count_wire(proof_text) if hasattr(backend,'count_wire') else None
                rec=hybrid.receive(proof,p['context'],session,head,SP,digest(s));out['handoff_verified']=rec==report
                if not out['handoff_verified']:raise ValueError('handoff mismatch')
                wire['formal_review_annotations']=annotations(rec)
                out['proof']=proof
            text=raw.dump(wire);out['wire']=text;out['wire_bytes']=len(text.encode());out['wire_tokens']=backend.count_wire(text) if hasattr(backend,'count_wire') else None
            out['output']=call_stage(wire)
        out['status']='advisory_response'
    except Exception as exc:out['error']=type(exc).__name__+': '+str(exc)
    out['calls']=m.calls;out['model_tokens']=m.totals();out['model_calls']=len(m.calls)
    return out


def guarded_trial(case, arm, backend, token_budget=16000, question_budget=2,
                  ask=None, *, records=(), anchor=None, controller_pub=None):
    """Human-to-agent guard evaluation; preserve the archival advisory trial.

    The no-SCL arm remains unchanged. In the guarded arm, an application's
    controller (not the model callback) supplies structured confirmations
    before invoking this function again. Hybrid/ordinary prose can still get
    advice but it cannot become the confirmed interpretation.
    """
    if arm not in ARMS or type(token_budget) is not int or token_budget < 1 or type(question_budget) is not int or not 0 <= question_budget <= 16:
        raise ValueError('trial contract')
    if arm == 'no_scl':
        if records or anchor is not None or controller_pub is not None:
            raise ValueError('native confirmation is not a no-SCL input')
        return trial(case, arm, 'human_to_agent', backend, token_budget, question_budget, ask)

    from rc5.runtime import interpret_guarded_prose
    meter = Meter(backend, token_budget)
    questions, answers = [], []

    def advisory(source, context, islands):
        # Match the old advisory payload for non-native routes.
        ann = annotations({'mode': 'hybrid_scl', 'local_hypotheses': islands}) if islands else None
        while True:
            value = raw.parse(meter.call(raw.prompt(source, context, answers=answers, annotations=ann)))
            if not value['questions'] or len(questions) >= question_budget or ask is None:
                return value
            q = next((x for x in value['questions'] if x not in questions), None)
            if q is None:
                return value
            questions.append(q)
            available, answer = ask(q)
            if not available:
                return value
            answers.append(dict(question=q,answer=answer))

    r = interpret_guarded_prose(case['packet'], advisory, session=case['id'],
                                records=records, anchor=anchor, controller_pub=controller_pub,
                                public_context=case.get('public_context'))
    out = dict(id=case['id'], arm=arm, mode='human_to_agent', route=r['report']['mode'],
               status=r['status'], question=r['question'], candidate=r['candidate'],
               protected=r['report'], advisory=r['advisory'], questions=questions, answers=answers,
               model_revision=getattr(backend,'revision',None), fixture_backend=bool(getattr(backend,'fixture',False)),
               calls=meter.calls, model_calls=len(meter.calls), model_tokens=meter.totals(),
               authorized=False, executed=False)
    if 'error' in r:
        out['error']=r['error']
    return out
