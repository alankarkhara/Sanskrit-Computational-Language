"""SCL 0.9.1: finite Pāṇinian-inspired policy calculus for native task contracts.
This is a small executable model, NOT a Sanskrit sūtra interpreter or a universal permission system.
Rules are explicit and deterministic; grants never arise merely from syntax.
"""
from core080.language import parse, identifier, SclError
from core080.tasks087 import fields, check
from core080.agents084 import sha

class PolicyError(SclError): pass

def _refresh(tasks, tid):
    """Recompute effective constraints from local declarations and parent state.
    Never alter an accepted/conflicting task; invalidate stale external approvals.
    """
    t=tasks[tid]
    inherited=set() if t['parent'] is None else tasks[t['parent']]['constraints']
    effective=t['local'] | (inherited-t['exceptions'])
    if t['effect']=='bāhya' and 'no_external' in effective:
        raise PolicyError('inherited external-action prohibition')
    if effective!=t['constraints']:
        if t['status']!='proposed':raise PolicyError('cannot amend committed task')
        t['constraints']=effective
        if t['effect']=='bāhya':t['approved']=False
    for child,c in tasks.items():
        if c['parent']==tid:_refresh(tasks,child)


# Canonical saṃjñā vocabulary: a closed glossary, not unrestricted natural language.
OPERATIONS={'gaṇaya_śabdān':('UTF8Document','Int64','śuddha'),
            'yoga':('Int64','Int64','śuddha'),
            'saṃkṣip':('UTF8Document','Text','śuddha'),
            'prakāśaya':('UTF8Document','DeliveryReceipt','bāhya')}
EFFECTS={'śuddha','bāhya'}
CONSTRAINTS={'source_only','no_modify','no_external','verified_output'}
FIELDS=('id','kartṛ','pratigrahītṛ','kriyā','lakṣya','prakāra','pariṇāma','prabhāva')

def _one(node, kind):
    if not isinstance(node,tuple) or len(node)!=2 or node[0]!=kind or not isinstance(node[1],str):
        raise PolicyError('invalid '+kind)
    return node[1]

def compile_policy(source):
    tree=parse(source)
    if not isinstance(tree,tuple) or not tree or tree[0]!='nīti_saṃvāda': raise PolicyError('expected nīti_saṃvāda')
    participants=set(); objects={}; tasks={}; grants=set(); pending=[]; events=[]; started=False
    for node in tree[1:]:
        if not isinstance(node,tuple) or not node: raise PolicyError('invalid declaration')
        k=node[0]
        if k=='bhāgī':
            if started or len(node)!=3 or not identifier(node[1]) or node[1] in participants or node[2] not in ('manuṣya','abhikartṛ'): raise PolicyError('invalid participant')
            participants.add(node[1]);continue
        started=True
        if k=='vastu':
            d=fields(node,('id','prakāra'))
            if d['id'] in objects or d['prakāra'] not in {'Int64','UTF8Document'}: raise PolicyError('duplicate or invalid object')
            objects[d['id']]=d['prakāra'];continue
        if k=='adhikāra':
            d=fields(node,('kartṛ','kriyā','prabhāva'))
            if d['kartṛ'] not in participants or d['kriyā'] not in OPERATIONS or d['prabhāva'] not in EFFECTS: raise PolicyError('invalid grant')
            if (d['kartṛ'],d['kriyā'],d['prabhāva']) in grants:raise PolicyError('duplicate grant')
            grants.add((d['kartṛ'],d['kriyā'],d['prabhāva']));continue
        if k=='ādeśa':
            d=fields(node,FIELDS)
            tid=d['id']; a=d['kartṛ'];b=d['pratigrahītṛ']; op=d['kriyā']
            if tid in tasks or not identifier(tid) or a not in participants or b not in participants or a==b:raise PolicyError('invalid task identity or participants')
            if op not in OPERATIONS:raise PolicyError('unknown operation')
            inp,out,effect=OPERATIONS[op]
            if d['lakṣya'] not in objects or objects[d['lakṣya']]!=inp or d['prakāra']!=inp or d['pariṇāma']!=out or d['prabhāva']!=effect:raise PolicyError('ontology / type / effect mismatch')
            if (b,op,effect) not in grants:raise PolicyError('executor lacks authority')
            tasks[tid]={'owner':a,'worker':b,'action':op,'effect':effect,'parent':None,'constraints':set(), 'local':set(), 'exceptions':set(), 'status':'proposed','approved':effect=='śuddha'}
            events.append({'event':'propose','id':tid});continue
        if k=='anuvṛtti':
            d=fields(node,('mūla','śiṣya'))
            parent,child=d['mūla'],d['śiṣya']
            if parent not in tasks or child not in tasks or child==parent or tasks[child]['parent'] is not None:raise PolicyError('invalid inheritance')
            p,c=tasks[parent],tasks[child]
            if c['owner']!=p['worker']: raise PolicyError('only assignee may delegate')
            if c['status']!='proposed':raise PolicyError('cannot attach committed task')
            if p['status'] not in ('accepted','proposed'):raise PolicyError('cannot delegate closed task')
            cur=parent
            while cur is not None:
                if cur==child:raise PolicyError('inheritance cycle')
                cur=tasks[cur]['parent']
            c['parent']=parent
            if c['effect']=='bāhya':c['approved']=False
            _refresh(tasks,child)
            events.append({'event':'inherit','parent':parent,'child':child});continue
        if k=='maryādā':
            d=fields(node,('viṣaya','niyama'))
            if d['viṣaya'] not in tasks or d['niyama'] not in CONSTRAINTS:raise PolicyError('unknown constraint')
            t=tasks[d['viṣaya']]
            if t['status']!='proposed':raise PolicyError('cannot amend committed task')
            t['local'].add(d['niyama'])
            _refresh(tasks,d['viṣaya'])
            events.append({'event':'constraint','id':d['viṣaya'],'rule':d['niyama']});continue
        if k=='apavāda':
            d=fields(node,('viṣaya','niyama','kartṛ'))
            tid,r,author=d['viṣaya'],d['niyama'],d['kartṛ']
            if tid not in tasks or r not in CONSTRAINTS:raise PolicyError('invalid exception')
            t=tasks[tid];ancestor=t['parent']
            if t['status']!='proposed':raise PolicyError('cannot amend committed task')
            if ancestor is None or r not in tasks[ancestor]['constraints'] or r in t['exceptions'] or author!=tasks[ancestor]['owner']:raise PolicyError('exception requires parent owner and inherited constraint')
            if r=='no_external':raise PolicyError('non-delegable external restriction')
            t['exceptions'].add(r);_refresh(tasks,tid)
            events.append({'event':'exception','id':tid,'rule':r,'authorized_by':author});continue
        if k=='vipratiṣedha':
            d=fields(node,('prathama','dvitīya'))
            a,b=d['prathama'],d['dvitīya']
            if a not in tasks or b not in tasks or a==b:raise PolicyError('invalid competition')
            ta,tb=tasks[a],tasks[b]
            if ta['worker']!=tb['worker'] or ta['action']!=tb['action']:raise PolicyError('not competing tasks')
            if ta['status']!='proposed' or tb['status']!='proposed':raise PolicyError('cannot reopen committed task through conflict')
            # No arbitrary priority based on order: mark both conflicting.
            ta['status']=tb['status']='conflict';events.append({'event':'conflict','tasks':sorted((a,b))});continue
        if k=='anumodana':
            d=fields(node,('viṣaya','kartṛ'))
            if d['viṣaya'] not in tasks:raise PolicyError('unknown approval task')
            t=tasks[d['viṣaya']]
            if d['kartṛ']!=t['owner'] or t['status']!='proposed' or t['approved']:raise PolicyError('invalid approval')
            t['approved']=True;events.append({'event':'approve','id':d['viṣaya']});continue
        if k=='pratigraha':
            d=fields(node,('viṣaya','kartṛ'))
            if d['viṣaya'] not in tasks:raise PolicyError('unknown accepted task')
            t=tasks[d['viṣaya']]
            if d['kartṛ']!=t['worker'] or t['status']!='proposed' or not t['approved']:raise PolicyError('conflict or missing external approval')
            if t['parent'] is not None and tasks[t['parent']]['status']!='accepted':raise PolicyError('parent task not committed')
            t['status']='accepted';events.append({'event':'accept','id':d['viṣaya']});continue
        raise PolicyError('unknown policy form '+str(k))
    if len(participants)<2:raise PolicyError('two participants required')
    states={tid:{'owner':t['owner'],'worker':t['worker'],'action':t['action'],'parent':t['parent'],'status':t['status'],'constraints':sorted(t['constraints']),'exceptions':sorted(t['exceptions']),'effect':t['effect']} for tid,t in sorted(tasks.items())}
    certificate={'schema':'scl-paninian-task-policy-101','participants':sorted(participants),'tasks':states,'events':events}
    certificate['digest']=sha(certificate)
    return certificate

def verify_policy(source,certificate):
    try:return type(certificate)==dict and compile_policy(source)==certificate
    except (PolicyError,SclError,ValueError,TypeError):return False
