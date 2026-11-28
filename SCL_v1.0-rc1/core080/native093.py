"""Native SCL clarification dialogue (restricted, closed task ontology).
A dialogue is an SCL program, not a Python DSL. Each transition is validated
against the v0.9.2 clarification state machine; certificates are replayed from source.
"""
from core080.language import parse,identifier,SclError
from core080.clarify092 import Session,ClarificationError,verify_certificate,MANDATORY
from core080.agents084 import sha

class NativeDialogueError(SclError): pass

def fieldset(form, names):
    if not isinstance(form,tuple) or not form:raise NativeDialogueError('invalid form')
    result={}
    for f in form[1:]:
        if not isinstance(f,tuple) or len(f)!=2 or not isinstance(f[0],str) or not isinstance(f[1],str):raise NativeDialogueError('field must have one atomic value')
        if f[0] not in names or f[0] in result:raise NativeDialogueError('unexpected or duplicate field')
        result[f[0]]=f[1]
    return result

def _compile(source):
    tree=parse(source)
    if not isinstance(tree,tuple) or not tree or tree[0]!='spaṣṭa_saṃvāda':raise NativeDialogueError('expected spaṣṭa_saṃvāda')
    participants={};objects={};owner=None;task=None;initial={};s=None;actions=[];phase='declarations'
    for node in tree[1:]:
        if not isinstance(node,tuple) or not node:raise NativeDialogueError('invalid declaration')
        head=node[0]
        if head=='bhāgī':
            if phase!='declarations' or len(node)!=3 or not identifier(node[1]) or node[1] in participants or node[2] not in ('manuṣya','abhikartṛ'):raise NativeDialogueError('invalid participant')
            participants[node[1]]=node[2];continue
        if head=='vastu':
            if phase!='declarations':raise NativeDialogueError('late object')
            d=fieldset(node,{'id','prakāra'})
            if set(d)!={'id','prakāra'} or not identifier(d['id']) or d['id'] in objects or d['prakāra'] not in ('Int64','UTF8Document'):raise NativeDialogueError('invalid object')
            objects[d['id']]=d['prakāra'];continue
        if head=='ādeśa':
            if phase!='declarations' or task is not None:raise NativeDialogueError('one initial task only')
            d=fieldset(node,set(MANDATORY)|{'id','owner'})
            if set(d)&{'id','owner'}!={'id','owner'} or not identifier(d['id']) or d['owner'] not in participants:raise NativeDialogueError('invalid task identity')
            task=d.pop('id');owner=d.pop('owner')
            if 'constraints' in d:d['constraints']=d['constraints'].split(',') if d['constraints']!='none' else []
            initial=d;s=Session(participants,objects,task,contract=d,owner=owner);phase='actions';continue
        if phase!='actions':raise NativeDialogueError('task must precede conversation')
        if head=='spaṣṭīkaraṇa':
            d=fieldset(node,{'kartṛ'})
            if set(d)!={'kartṛ'}:raise NativeDialogueError('missing questioner')
            issues=s.ask(d['kartṛ']);actions.append({'kind':'ask','actor':d['kartṛ'],'issues':issues})
        elif head=='uttara':
            d=fieldset(node,{'kartṛ','kṣetra','mūlya'})
            if set(d)!={'kartṛ','kṣetra','mūlya'}:raise NativeDialogueError('invalid answer')
            v=d['mūlya'];v=v.split(',') if d['kṣetra']=='constraints' and v!='none' else ([] if d['kṣetra']=='constraints' else v)
            remaining=s.answer(d['kartṛ'],{d['kṣetra']:v});actions.append({'kind':'answer','field':d['kṣetra'],'remaining':remaining})
        elif head=='prastāva':
            if len(node)!=1:raise NativeDialogueError('invalid proposal')
            s.propose();actions.append({'kind':'propose'})
        elif head=='anumodana':
            d=fieldset(node,{'kartṛ'})
            if set(d)!={'kartṛ'}:raise NativeDialogueError('invalid approval')
            s.approve(d['kartṛ']);actions.append({'kind':'approve','actor':d['kartṛ']})
        elif head=='nirākaraṇa':
            d=fieldset(node,{'kartṛ','kāraṇa'})
            if set(d)!={'kartṛ','kāraṇa'}:raise NativeDialogueError('invalid refusal')
            s.reject(d['kartṛ'],d['kāraṇa']);actions.append({'kind':'reject'})
        else:raise NativeDialogueError('unknown SCL action '+str(head))
    if s is None or len(participants)<2:raise NativeDialogueError('incomplete dialogue')
    return s,actions

def compile_dialogue(source):
    s,actions=_compile(source)
    cert={'schema':'scl-native-clarification-093','task_id':s.task_id,'participants':s.participants,'objects':s.objects,'owner':s.owner,'initial':{},'actions':actions,'clarification':s.certificate()}
    cert['digest']=sha(cert)
    return cert

def verify_dialogue(source,certificate):
    try:return type(certificate)==dict and compile_dialogue(source)==certificate and verify_certificate(certificate['clarification'])
    except (ValueError,TypeError,KeyError,AttributeError):return False
