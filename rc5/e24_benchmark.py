"""Reproducible E2.4 challenge runner. Fictional signed records only."""
import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path
from core080.grounded089 import Ed25519PrivateKey, pubkey
from rc5.canonical import canonical
from rc5.clarification import digest
from rc5.e24_dialogue import (start, advance, replay, head, confirm_selection,
                              selection_handoff)
from rc5.e246_cases import dialogue_cases, DIALOGUE_MUTATIONS, SELECTION_MUTATIONS

# Publicly documented deterministic test keys. Never use these keys in production.
KEY=Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
PUB=pubkey(KEY)
OTHER=Ed25519PrivateKey.from_private_bytes(bytes(range(1,33)))
OTHER_PUB=pubkey(OTHER)


def args(c, version='v1', snapshot=None, source=None, run=None):
    return dict(source=c['source'] if source is None else source,
                run_id=c['run_id'] if run is None else run,plan_version=version,
                snapshot=deepcopy(c['snapshot'] if snapshot is None else snapshot))


def choose(r,value):
    q=r['dialogue']['question']
    opts=[o for o in q['options'] if canonical(o['value'])==canonical(value)]
    if len(opts)!=1 or not r.get('challenge_id'):
        raise ValueError('author answer not admitted by current question')
    return dict(question_id=q['id'],option_id=opts[0]['id'],challenge_id=r['challenge_id'])


def establish(c):
    env=start(c['source'],c['run_id'],'v1',KEY)
    chain=[deepcopy(env)]; reports=[]; replies=[]
    for value in c['author_answers']:
        report=replay(env,PUB,head(env),**args(c))
        reply=choose(report,value)
        env=advance(env,PUB,head(env),**args(c),reply=reply,key=KEY)
        reports.append(report); replies.append(reply); chain.append(deepcopy(env))
    reports.append(replay(env,PUB,head(env),**args(c)))
    return dict(chain=chain,reports=reports,replies=replies)


def paragraph_projection(report):
    d=report.get('dialogue',{})
    if d.get('status')!='confirm_interpretation' or report['status']!='confirm_interpretation':
        return None
    p=d['paragraph'];steps=p['steps']
    return dict(scope=next(s['targets'] for s in p['scopes'] if 'deadline' in s['set']),
                trigger=steps[1].get('needs',[]),read_time=steps[1]['at'],
                actor=steps[1]['actor'],object=steps[0]['object'])


def expected_paragraph(c):
    return dict(scope=c['author_answers'][0],trigger=c['author_answers'][1],
                read_time=c['expected_read_time'],actor='Rama',object=c['object'])


def build_dialogue_inputs(c, established, mutation):
    env=deepcopy(established['chain'][-1]); snap=deepcopy(c['snapshot']); source=c['source']; run=c['run_id']; pub=PUB; anchor=head(env); obj=c['object']
    if mutation=='unrelated_document': snap['objects']['unrelated']['state']['text']='Unrelated update'
    elif mutation=='display':snap['display']['theme']='dark'
    elif mutation=='scope_changed':snap['review_context']['deadline_scope.deadline1']=['step1','step2']
    elif mutation=='trigger_changed':snap['review_context']['success_trigger.step2']=[]
    elif mutation=='object_version':snap['objects'][obj]['version']='edition-2'
    elif mutation=='object_text_same_version':snap['objects'][obj]['state']['text']='Changed contents, same recorded version'
    elif mutation=='object_missing':del snap['objects'][obj]
    elif mutation=='version_missing':del snap['objects'][obj]['version']
    elif mutation=='scope_evidence_missing':del snap['review_context']['deadline_scope.deadline1']
    elif mutation=='trigger_evidence_missing':del snap['review_context']['success_trigger.step2']
    elif mutation=='deadline_changed':source=source.replace('10:00:00Z','10:05:00Z')
    elif mutation=='wrong_run':run='different-run'
    elif mutation=='wrong_key':pub=OTHER_PUB
    elif mutation=='tampered_answer':env['body']['records'][0]['record']['answer']=['step2']
    elif mutation=='stale_head':env=deepcopy(established['chain'][1]) # current anchor still points to the final envelope
    elif mutation!='unchanged':raise ValueError('unknown mutation')
    return dict(envelope=env,trusted_pub=pub,trusted_head=anchor,
                source=source,run_id=run,plan_version='v2',snapshot=snap)


def selection_fixture():
    order=list('abcd')
    snapshot={'objects':{x:{'type':'Document','version':'1','state':{'text':'Fictional '+x}} for x in 'abcde'}}
    env=confirm_selection(order,2,snapshot,'selection-run','v1',KEY)
    return order,snapshot,env


def build_selection_inputs(mutation):
    original,snap,env=selection_fixture(); current=list(original);pub=PUB;run='selection-run';anchor=head(env)
    if mutation=='suffix_reordered':current=list('abdc')
    elif mutation=='selected_reordered':current=list('bacd')
    elif mutation=='selected_replaced':current=list('aecd')
    elif mutation=='selected_text_changed':snap['objects']['a']['state']['text']='Different document text'
    elif mutation=='selected_version_changed':snap['objects']['b']['version']='2'
    elif mutation=='unselected_changed':snap['objects']['d']['state']['text']='Different unselected text'
    elif mutation=='selected_version_missing':del snap['objects']['a']['version']
    elif mutation=='selected_missing':del snap['objects']['b']
    elif mutation=='missing_review_record':env=None
    elif mutation=='missing_current_order':current=None
    elif mutation=='duplicate_order':current=list('aacd')
    elif mutation=='tampered_review':env['body']['reviewed_order']=list('bacd')
    elif mutation=='wrong_key':pub=OTHER_PUB
    elif mutation=='wrong_run':run='different-run'
    elif mutation=='stale_head':
        env=confirm_selection(original,2,snap,'selection-run','v0',KEY)
    elif mutation!='unchanged':raise ValueError('unknown selection mutation')
    return dict(envelope=env,trusted_pub=pub,trusted_head=anchor,current_order=current,
                snapshot=snap,run_id=run,plan_version='v2')


def project(family,report):
    if family=='dialogue':return dict(status=report['status'],valid_prefix=report['valid_prefix'])
    return dict(status=report['status'],answer=report.get('answer'))


def evaluate(case):
    if case['family']=='dialogue':
        report=replay(**case['inputs'])
        sem=paragraph_projection(report)
        expected_sem=case.get('expected_paragraph')
        sem_match=(canonical(sem)==canonical(expected_sem))
    else:
        report=selection_handoff(**case['inputs']);sem=None;sem_match=True
    decision=project(case['family'],report)
    return dict(decision=decision,correct=canonical(decision)==canonical(case['expected']) and sem_match,
                paragraph=sem,full_semantic_match=sem_match,report=report)


def manifest(include_checkpoints=True):
    rows=[]
    for c in dialogue_cases():
        e=establish(c)
        # Checkpoint scenarios provide model-facing decisions after zero and one
        # confirmed answers; the full baseline is also the unchanged mutation.
        if include_checkpoints:
            for index in (0,1):
                env=e['chain'][index]
                rows.append(dict(id=c['id']+f'-checkpoint{index}',family='dialogue',mutation=f'checkpoint{index}',
                    inputs=dict(envelope=env,trusted_pub=PUB,trusted_head=head(env),**args(c)),
                    expected=dict(status='clarification_required',valid_prefix=index),expected_paragraph=None,
                    recorded_author_answers=deepcopy(c['author_answers'][:index]),base_source=c['source']))
        for mutation, status, prefix in DIALOGUE_MUTATIONS:
            rows.append(dict(id=c['id']+'-'+mutation,family='dialogue',mutation=mutation,
                inputs=build_dialogue_inputs(c,e,mutation),expected=dict(status=status,valid_prefix=prefix),
                expected_paragraph=expected_paragraph(c) if status=='confirm_interpretation' else None,
                recorded_author_answers=deepcopy(c['author_answers']),base_source=c['source']))
    for mutation,status in SELECTION_MUTATIONS:
        rows.append(dict(id='E24-S-'+mutation,family='selection',mutation=mutation,
            inputs=build_selection_inputs(mutation),expected=dict(status=status,answer=['a','b'] if status=='reuse' else None)))
    return rows


def run():
    cases=manifest(); rows=[]
    for c in cases:
        try:r=evaluate(c)
        except Exception as e:r=dict(correct=False,error=repr(e),decision=None)
        rows.append(dict(case=c,**r))
    establishment=[]
    for c in dialogue_cases():
        e=establish(c);reports=e['reports'];counts=[r['dialogue']['remaining_meanings'] for r in reports]
        final=paragraph_projection(reports[-1]);correct=counts==[4,2,1] and final==expected_paragraph(c)
        establishment.append(dict(case=c,heads=[head(x) for x in e['chain']],envelopes=e['chain'],
            reports=reports,replies=e['replies'],candidate_counts=counts,actual_paragraph=final,correct=correct))
    totals={}
    for group in ('dialogue','selection'):
        g=[r for r in rows if r['case']['family']==group]
        totals[group]=dict(cases=len(g),correct=sum(r['correct'] for r in g),outcomes=dict(Counter((r.get('decision') or {}).get('status','error') for r in g)))
    return dict(classification='authored synthetic development; signed with public test keys; not live evidence, independent evaluation, or execution authority',
                manifest_sha256=digest(cases),establishment=establishment,rows=rows,totals=totals)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();r=run()
    with Path(a.output).open('x') as f:json.dump(r,f,ensure_ascii=False,indent=2)
    print(json.dumps(r['totals'],indent=2));raise SystemExit(not (all(x['correct'] for x in r['rows']) and all(x['correct'] for x in r['establishment'])))
