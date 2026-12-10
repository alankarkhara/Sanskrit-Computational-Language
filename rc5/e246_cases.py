"""New authored synthetic challenges, versioned separately from the E2 manifest.

Expected outputs are explicit design oracles; not independent holdout labels.
The suite includes unresolved and unsupported inputs. No live actions.
"""
from copy import deepcopy


def dialogue_cases():
    # Explicit author answers, not derived from solver outputs. New dates,
    # read times and object IDs compared with the original E2 manifest.
    rows=[]
    for i, scope, trigger in [(0,['step1'],[]),(1,['step1'],['step1']),
                              (2,['step1','step2'],[]),(3,['step1','step2'],['step1'])]:
        day=f'2027-01-{15+i:02d}'; obj=f'brief{i+1}'
        source=f'Have Sita share {obj} with Rama at {day}T09:10:00Z before {day}T10:00:00Z. Then have Rama read it at {day}T09:40:00Z after the share.'
        snapshot={'objects':{obj:{'type':'Document','version':'edition-1','state':{'text':'Fictional brief'}},
                             'unrelated':{'type':'Document','version':'1','state':{'text':'Other note'}}},
                  'review_context':{'deadline_scope.deadline1':['step1'],'success_trigger.step2':['step1']},
                  'display':{'theme':'light'}}
        rows.append(dict(id=f'E24-D{i+1:02d}',source=source,object=obj,run_id=f'dialogue-{i+1}',
                         snapshot=snapshot,author_answers=[scope,trigger],expected_read_time=f'{day}T09:40:00Z'))
    return rows

DIALOGUE_MUTATIONS=(
    ('unchanged','confirm_interpretation',2),
    ('unrelated_document','confirm_interpretation',2),
    ('display','confirm_interpretation',2),
    ('scope_changed','reask',0),
    ('trigger_changed','reask',1),
    ('object_version','reask',0),
    ('object_text_same_version','reask',0),
    ('object_missing','hold',0),
    ('version_missing','hold',0),
    ('scope_evidence_missing','hold',0),
    ('trigger_evidence_missing','hold',1),
    ('deadline_changed','reask',0),
    ('wrong_run','hold',0),
    ('wrong_key','hold',0),
    ('tampered_answer','hold',0),
    ('stale_head','hold',0),
)

SELECTION_MUTATIONS=(
    ('unchanged','reuse'),('suffix_reordered','reuse'),('selected_reordered','reask'),
    ('selected_replaced','reask'),('selected_text_changed','reask'),('selected_version_changed','reask'),
    ('unselected_changed','reuse'),('selected_version_missing','hold'),('selected_missing','hold'),
    ('missing_review_record','hold'),('missing_current_order','hold'),('duplicate_order','hold'),
    ('tampered_review','hold'),('wrong_key','hold'),('wrong_run','hold'),('stale_head','hold'),
)

# 28 new single-decision challenge scenarios. Explicit labels written separately
# from the component implementations; deliberately different from original E2.
def decision_cases():
    rows=[]
    def add(group, source, evidence, expected):
        rows.append(dict(id=f'E26-N{len(rows)+1:03d}',group=group,source=source,evidence=evidence,expected=expected))
    add('clause','nave rāmaḥ vane gacchati',{},dict(status='ambiguous',target=None))
    add('clause','navā rāmaḥ pustakam paṭhati',{},dict(status='hold',target=None))
    add('clause','navaḥ devaḥ phalam ānayati',{},dict(status='single',target='kartā'))
    add('clause','navam sītā phalam ānayati',{},dict(status='single',target='karma'))
    add('clause','unknown navam sītā ānayati',{},dict(status='unsupported',target=None))
    add('reference','Read the referenced item; only verified notes are eligible.',
        dict(candidates=['briefA','briefB','personC'],required_type='note',objects={'briefA':{'type':'note','version':3},'briefB':{'type':'note','version':4},'personC':{'type':'person','version':1}},confirmed_id='briefB'),
        dict(status='review_ready',surviving=['briefB']))
    add('reference','Use the identified note, but the other possible referent lacks verified evidence.',
        dict(candidates=['memoX','memoY'],required_type='note',objects={'memoX':{'type':'note','version':2}},confirmed_id='memoX'),dict(status='hold',surviving=['memoX']))
    add('reference','Read the note. The previous referent selection identifies a person.',
        dict(candidates=['memoX','personY'],required_type='note',objects={'memoX':{'type':'note','version':2},'personY':{'type':'person','version':1}},confirmed_id='personY'),dict(status='hold',surviving=['memoX']))
    add('reference','Read it; three equally eligible notes are mentioned.',
        dict(candidates=['x','y','z'],required_type='note',objects={v:{'type':'note','version':1} for v in 'xyz'},confirmed_id=None),dict(status='ambiguous',surviving=['x','y','z']))
    add('temporal','Has Maya read briefA?',{},dict(status='status_query',date=None,time=None))
    add('temporal','Have Rama read briefA on 2027-02-28',{},dict(status='clarification_required',date='2027-02-28',time=None))
    add('temporal','Have Sita read briefA on 2027-02-29',{},dict(status='hold',date=None,time=None))
    add('temporal','Have Maya read memoX',{},dict(status='clarification_required',date=None,time=None))
    for i,c in enumerate(dialogue_cases()[:2]):
        add('workflow',c['source'],{},dict(status='clarification_required',remaining=4))
    add('quantified','Exactly one of the four reports succeeded.',dict(mode='exactly',members=list('abcd'),facts={'a':True,'b':False,'c':False,'d':None},count=1),dict(status='hold',truth=None))
    add('quantified','At least two of the four reports succeeded.',dict(mode='at_least',members=list('abcd'),facts={'a':True,'b':True,'c':None,'d':None},count=2),dict(status='condition_met',truth=True))
    add('quantified','At most one of four reports succeeded.',dict(mode='at_most',members=list('abcd'),facts={'a':True,'b':True,'c':None,'d':None},count=1),dict(status='condition_not_met',truth=False))
    add('quantified','Check whether all four reports succeeded.',dict(mode='all',members=list('abcd'),facts={'a':True,'b':False,'c':None,'d':None},count=None),dict(status='condition_not_met',truth=False))
    add('quantified','Check whether any of four reports succeeded.',dict(mode='any',members=list('abcd'),facts={'a':False,'b':False,'c':False,'d':None},count=None),dict(status='hold',truth=None))
    add('authority','Review the proposed division; the divisor was not supplied.',dict(request=dict(actor='Maya',object='budgetX',version='2',operation='divide',a=27,b=None),permission=True),dict(status='clarification_required'))
    add('authority','Review a division request for which permission was explicitly denied.',dict(request=dict(actor='Rama',object='budgetY',version='4',operation='divide',a=27,b=3),permission=False),dict(status='denied'))
    add('authority','Review the arithmetic request; permission evidence is unavailable.',dict(request=dict(actor='Sita',object='budgetZ',version='5',operation='divide',a=27,b=3),permission=None),dict(status='hold'))
    add('authority','Review the exact division of 27 by 3, with verified permission.',dict(request=dict(actor='Sita',object='budgetW',version='6',operation='divide',a=27,b=3),permission=True),dict(status='review_ready'))
    before={'scope':['share'],'object':{'id':'memoX','version':3},'unrelated':{'display':'light'}}
    for name,patch,expected in [('unrelated change',{'unrelated':{'display':'dark'}},'reuse'),('same ID new version',{'object':{'id':'memoX','version':4}},'reask'),('scope change',{'scope':['share','read']},'reask'),('missing object',{},'hold')]:
        after=deepcopy(before);after.update(patch)
        if name=='missing object':del after['object']
        add('handoff','Revalidate the earlier deadline confirmation: '+name+'.',dict(question='Which actions have the deadline?',answer='share only',run_id='new-run-'+str(len(rows)),before=deepcopy(before),after=after,required=['scope','object']),dict(status=expected))
    return rows
