"""Additive English routing: verified bounded review or lossless RC5 fallback."""
from copy import deepcopy
from rc5.runtime import analyze_prose, interpret_prose
from rc6.alankar48 import compile_document_v2, verify_document_v2
from rc6.workplace import analyze_workplace
from rc6.contextual_workflow import compile_contextual_workflow, verify_contextual_workflow
from rc6.contextual_workflow_v2 import (SCHEMA as CW2, compile_contextual_workflow_v2, verify_contextual_workflow_v2)

MAX_REVIEW_CHARS = 16384


def analyze_unified_prose(packet, documents=(), people=(), *, session='review',
                          snapshot='current', entities=(), clock=None, zone=None):
    """Review all four levels where supported; never infer missing host facts.

    The inherited report is untouched. Only independently replayable whole
    document wire may suppress ordinary fallback for a new RC6 route.
    """
    baseline = analyze_prose(deepcopy(packet))
    report = dict(profile='RC6-unified/1', source=packet['source'],
                  rc5_report=baseline, route='legacy_full_scl' if
                  baseline['mode']=='full_scl' else 'ordinary_fallback',
                  document_review=None, workplace_review=None, contextual_review=None, wire=None,
                  review_status='not_attempted', authorized=False,
                  executed=False, execution_eligible=False)
    if not 0 < len(packet['source']) <= MAX_REVIEW_CHARS:
        return dict(report, review_status='empty_or_analysis_limit')
    try:
        docs, persons, ents = tuple(documents), tuple(people), tuple(entities)
        opts = dict(session=session, snapshot=snapshot, entities=ents)
        review = compile_document_v2(deepcopy(packet), docs, persons, **opts)
        report['document_review'] = review
        report['review_status'] = review['status']
        wire = review['wire']
        if wire is not None:
            verified = verify_document_v2(wire, deepcopy(packet), docs, persons, **opts)
            if verified is not None:
                report['wire'] = wire
                if baseline['mode'] != 'full_scl':
                    report['route'] = 'rc6_bounded_review'
            else:
                report['review_status'] = 'wire_replay_failed'
        if (report['route'] == 'ordinary_fallback' and baseline['mode']=='ordinary_prose'
                and 'rc6_context' in packet['context'] and not ents):
            marker=packet['context']['rc6_context']
            v2=isinstance(marker,dict) and marker.get('schema')==CW2
            compiler=compile_contextual_workflow_v2 if v2 else compile_contextual_workflow
            verifier=verify_contextual_workflow_v2 if v2 else verify_contextual_workflow
            context_opts=dict(session=session,snapshot=snapshot)
            if v2:context_opts.update(clock=clock,zone=zone)
            contextual = compiler(deepcopy(packet),docs,persons,**context_opts)
            report['contextual_review'] = contextual
            # Conflicting pre-existing semantic candidates cannot be discarded.
            competing = (review.get('extended',{}).get('review',{}).get('candidates')
                         or review.get('compatibility',{}).get('clause',{}).get('report',{}).get('candidates')
                         or review.get('workflow',{}).get('report',{}).get('status') not in (None,'unsupported')
                         or any((review.get(k) or {}).get('candidates') for k in
                                ('construction_review','construction_review_v2','composed_review')))
            cw = contextual['wire']
            if cw and not competing and verifier(
                    cw,deepcopy(packet),docs,persons,**context_opts) is not None:
                report.update(wire=cw,route='rc6_contextual_review',review_status='compiled_bounded_review')
            elif cw:
                report['review_status']='contextual_review_not_promoted'
            elif contextual['status']=='needs_clarification':
                report['review_status']='contextual_needs_clarification'
        if report['route'] == 'ordinary_fallback':
            # Separate review evidence, not an authorization or replacement
            # for the source. No inventory is inferred from the prompt.
            report['workplace_review'] = analyze_workplace(
                deepcopy(packet), docs, people=persons, session=session, snapshot=snapshot)
    except (ValueError, TypeError, KeyError, IndexError, RecursionError, OverflowError) as exc:
        # Optional RC6 analyzer rejection cannot prevent inherited transport.
        report.update(wire=None, review_status='rc6_review_unavailable',
                      review_error=type(exc).__name__,
                      route='legacy_full_scl' if baseline['mode']=='full_scl'
                      else 'ordinary_fallback')
    return report


def interpret_unified_prose(packet, ordinary_backend, documents=(), people=(), *,
                            session='review', snapshot='current', entities=(),
                            public_context=None, clock=None, zone=None):
    """New whole review or original RC5 callback contract, always read-only.

    Partial RC6 findings are returned separately for review. The ordinary
    callback receives exactly the inherited source, context and annotations;
    its response cannot settle protected alternatives or become authority.
    """
    report = analyze_unified_prose(packet, documents, people, session=session,
                                   snapshot=snapshot, entities=entities, clock=clock, zone=zone)
    if report['route'] in ('legacy_full_scl', 'rc6_bounded_review', 'rc6_contextual_review'):
        return dict(report=report, advisory=None, backend_called=False)
    out = interpret_prose(deepcopy(packet), ordinary_backend,
                          public_context=public_context)
    return dict(out, report=report)
