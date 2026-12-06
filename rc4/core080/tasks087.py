"""SCL 0.8.7 native typed task dialogue: negotiation only, no side effects.

This module defines *syntactic/operational* determinism for a closed protocol,
not semantic disambiguation of arbitrary natural language or objective intent.
"""
from core080.language import parse, identifier, SclError
from core080.agents084 import sha

class TaskError(SclError): pass

ROLES = ('kartṛ','pratigrahītṛ','viṣaya','kriyā','lakṣya','pariṇāma','maryādā','anumati')
ACTIONS = {'gaṇaya':'calculate','parīkṣaya':'verify','saṃkṣip':'summarize','racaya':'draft'}
PERMISSIONS = {'kevalam_prastāva':'proposal_only','antarika':'internal_only','bāhya_anumati':'external_requires_approval'}
RESERVED = {'anirdiṣṭa','na'}

def check(c,m):
    if not c:raise TaskError(m)

def tag(x,name,n=None):
    return isinstance(x,tuple) and bool(x) and x[0]==name and (n is None or len(x)==n)

def single(x,name):
    check(tag(x,name,2),'expected ('+name+' value)')
    check(isinstance(x[1],str) and x[1]!='','invalid '+name)
    return x[1]

def fields(node,required):
    check(len(node)==len(required)+1, 'field arity '+str(node[0]))
    d={}
    for term in node[1:]:
        check(isinstance(term,tuple) and len(term)==2 and isinstance(term[0],str),'invalid field')
        check(term[0] in required,'unexpected field '+str(term[0]))
        check(term[0] not in d,'duplicate field '+term[0])
        check(isinstance(term[1],str) and term[1]!='','empty field '+term[0])
        d[term[0]]=term[1]
    check(set(d)==set(required),'missing fields '+str(set(required)-set(d)))
    return d

def compile_tasks(source):
    tree=parse(source)
    check(tag(tree,'kārya_saṃvāda'),'expected kārya_saṃvāda')
    participants={}; begun=False; tasks={}; log=[]; previous='GENESIS'
    for node in tree[1:]:
        check(isinstance(node,tuple) and node,'invalid declaration')
        kind=node[0]
        if kind=='bhāgī':
            check(not begun,'participant declared after first event')
            check(len(node)==3,'participant arity')
            ident=node[1]; check(identifier(ident) and ident not in participants,'duplicate or invalid participant')
            check(node[2] in ('manuṣya','abhikartṛ'),'participant must be human or agent')
            participants[ident]=node[2]; continue
        begun=True
        if kind=='ādeśa':
            d=fields(node,ROLES)
            sender,recipient,tid=d['kartṛ'],d['pratigrahītṛ'],d['viṣaya']
            check(tid.isascii() and tid.isalnum() and tid not in tasks,'duplicate/invalid task id')
            check(d['kriyā'] in ACTIONS,'unsupported action')
            check(d['anumati'] in PERMISSIONS,'unknown permission')
            check(d['pariṇāma'] not in RESERVED,'required output specification is missing')
            check(d['lakṣya'] not in RESERVED,'required target is missing')
            check(d['maryādā']!='anirdiṣṭa','constraints must explicitly use na when none')
            check(sender in participants and recipient in participants and sender!=recipient,'invalid routing')
            tasks[tid]={'sender':sender,'recipient':recipient,'request':d,'status':'requested',
                        'clarifications':set(),'answered':set(),'approval':False}
            event={'kind':'request','task':tid,'sender':sender,'recipient':recipient,
                   'action':ACTIONS[d['kriyā']], 'target':d['lakṣya'], 'output':d['pariṇāma'],
                   'constraints':d['maryādā'], 'permission':PERMISSIONS[d['anumati']]}
        elif kind=='spaṣṭīkaraṇa':
            d=fields(node,('kartṛ','pratigrahītṛ','viṣaya','kṣetra'))
            tid=d['viṣaya'];check(tid in tasks,'unknown task')
            t=tasks[tid]; check(d['kartṛ']==t['recipient'] and d['pratigrahītṛ']==t['sender'],'only assignee can ask')
            check(t['status'] in ('requested','clarifying'),'task no longer negotiable')
            check(d['kṣetra'] in ('lakṣya','pariṇāma','maryādā','anumati'),'invalid clarification field')
            check(d['kṣetra'] not in t['clarifications'],'duplicate clarification')
            t['clarifications'].add(d['kṣetra']);t['status']='clarifying'
            event={'kind':'clarify','task':tid,'sender':d['kartṛ'],'recipient':d['pratigrahītṛ'],'field':d['kṣetra']}
        elif kind=='uttara':
            d=fields(node,('kartṛ','pratigrahītṛ','viṣaya','kṣetra','mūlya'))
            tid=d['viṣaya'];check(tid in tasks,'unknown task')
            t=tasks[tid];check(d['kartṛ']==t['sender'] and d['pratigrahītṛ']==t['recipient'],'only requester can answer')
            fld=d['kṣetra'];check(fld in t['clarifications'] and fld not in t['answered'],'unrequested or duplicate answer')
            check(d['mūlya'] not in RESERVED,'ambiguous clarification answer')
            if fld=='anumati':check(d['mūlya'] in PERMISSIONS,'unsupported approval mode')
            t['request'][fld]=d['mūlya'];t['answered'].add(fld)
            t['status']='requested' if t['answered']==t['clarifications'] else 'clarifying'
            event={'kind':'answer','task':tid,'sender':d['kartṛ'],'recipient':d['pratigrahītṛ'], 'field':fld,'value':d['mūlya']}
        elif kind=='anumodana':
            d=fields(node,('kartṛ','pratigrahītṛ','viṣaya'))
            tid=d['viṣaya'];check(tid in tasks,'unknown task')
            t=tasks[tid];check(d['kartṛ']==t['sender'] and d['pratigrahītṛ']==t['recipient'],'only requester authorizes')
            check(t['status']=='requested' and not t['approval'],'cannot authorize pending clarifications or twice')
            check(t['request']['anumati']=='bāhya_anumati','explicit approval needed only for external permission')
            t['approval']=True
            event={'kind':'approve','task':tid,'sender':d['kartṛ'],'recipient':d['pratigrahītṛ']}
        elif kind=='pratigraha':
            d=fields(node,('kartṛ','pratigrahītṛ','viṣaya'))
            tid=d['viṣaya'];check(tid in tasks,'unknown task')
            t=tasks[tid];check(d['kartṛ']==t['recipient'] and d['pratigrahītṛ']==t['sender'],'only assignee accepts')
            check(t['status']=='requested' and t['answered']==t['clarifications'],'unresolved clarification')
            check(t['request']['anumati']!='bāhya_anumati' or t['approval'],'external work requires requester approval')
            t['status']='accepted'
            event={'kind':'accept_task','task':tid,'sender':d['kartṛ'],'recipient':d['pratigrahītṛ']}
        elif kind=='nirākaraṇa':
            d=fields(node,('kartṛ','pratigrahītṛ','viṣaya','kāraṇa'))
            tid=d['viṣaya'];check(tid in tasks,'unknown task')
            t=tasks[tid];check(d['kartṛ']==t['recipient'] and d['pratigrahītṛ']==t['sender'],'only assignee declines')
            check(t['status'] in ('requested','clarifying'),'cannot decline completed task')
            check(d['kāraṇa'] not in RESERVED,'decline requires a reason')
            t['status']='declined'
            event={'kind':'decline','task':tid,'sender':d['kartṛ'],'recipient':d['pratigrahītṛ'],'reason':d['kāraṇa']}
        else:raise TaskError('unknown protocol operation '+str(kind))
        event={'sequence':len(log),'previous':previous,**event}
        previous=sha(event);log.append(event)
    check(len(participants)>=2,'at least two distinct participants required')
    states={k:{'status':v['status'],'approval':v['approval'],'unanswered':sorted(v['clarifications']-v['answered'])}
            for k,v in sorted(tasks.items())}
    return {'schema':'scl-tasks-087','participants':participants,'messages':log,'states':states,
            'transcript_sha256':sha(log)}

def verify_tasks(source,certificate):
    try:return type(certificate)==dict and compile_tasks(source)==certificate
    except (TaskError,SclError,TypeError,ValueError):return False
