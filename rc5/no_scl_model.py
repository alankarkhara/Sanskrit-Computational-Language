"""Independent ordinary JSON agent. Standard-library only; no SCL imports.
The model interprets English or a received JSON message using the factual
context. Validation checks structure, not whether a meaning is correct.
"""
import json

FIELDS=('step','operation','roles','intent','force','at','after','needs','condition','deadline','mode','modifiers','subordinates')
SCHEMA_GUIDE="""Return one JSON object, with keys status, candidates, question.
status is candidate_set, clarify, unsupported, or hold. candidates is a list of possible complete event sequences. Each sequence is a list of event objects with these fields:
step (step1, step2, ...); operation (e.g. read, share, transfer, give); roles (map from actor/object/recipient/etc. to arrays of [registered identity, version]); intent (directive, status_query, or statement_in_text); force (directive, mandatory, or null); at (exact timestamp, date-only object with precision/value/zone, other explicitly expressed timing structure, or null); after (earlier step labels for order); needs (earlier step labels requiring successful completion); condition (null or Boolean tree using fact/completed/requested/all/any/not); deadline (null or object with precision,value,zone,scope,exclusive); mode (collective,distributive,null); modifiers (list of objects with property and role); subordinates (list of objects with operation, relation, roles).
Do not invent external evidence, identity versions, times, or permissions. Preserve competing complete interpretations, distinguish lack of understanding from lack of authority, and do not execute anything. A question is null or an object with field and text. Use a field such as step1.role.actor, step1.role.object, step1.predicate, step1.deadline, step1.guard, step1.scope_bindings, step1.schedule, calendar_zone, addressee, or source. The author may provide an answer. Do not guess one. A source correction is a replacement instruction, not a license to act."""

def dump(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)

def strict_load(s):
    def pairs(items):
        out={}
        for k,v in items:
            if k in out:raise ValueError('duplicate JSON key')
            out[k]=v
        return out
    return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))

def parse(text):
    r=strict_load(text)
    if type(r) is not dict or set(r)!={'status','candidates','question'} or r['status'] not in ('candidate_set','clarify','unsupported','hold'):raise ValueError('response contract')
    rows=r['candidates']
    if type(rows) is not list or len(rows)>256:raise ValueError('candidate collection')
    if r['status']=='candidate_set' and not rows:raise ValueError('empty candidate set')
    if r['question'] is not None:
        q=r['question']
        if type(q) is not dict or set(q)!={'field','text'} or any(type(q[k]) is not str or not q[k] for k in q):raise ValueError('question contract')
    if r['status']=='clarify' and r['question'] is None:raise ValueError('clarify without question')
    for seq in rows:
        if type(seq) is not list or not 1<=len(seq)<=32:raise ValueError('event sequence')
        for e in seq:
            if type(e) is not dict or set(e)!=set(FIELDS):raise ValueError('event schema')
            if any(type(e[k]) is not str or not e[k] for k in ('step','operation','intent')):raise ValueError('event identity fields')
            if e['force'] is not None and type(e['force']) is not str:raise ValueError('force')
            if type(e['roles']) is not dict or not e['roles']:raise ValueError('role map')
            for role,g in e['roles'].items():
                if type(g) is not list or not g or any(type(p) is not list or len(p)!=2 or any(type(v) is not str for v in p) for p in g):raise ValueError('typed identity pair')
            if any(type(e[k]) is not list for k in ('after','needs','modifiers','subordinates')):raise ValueError('collection field')
    return r

def prompt(source,context,answers=(),message=None):
    stage='Interpret the original human instruction.' if message is None else 'Interpret the incoming message from another agent. Check the transmitted meaning against its source, when included.'
    return stage+'\n'+SCHEMA_GUIDE+'\n'+dump(dict(source=source,public_context=context,confirmed_answers=list(answers),incoming_message=message))

def run(source,context,ask,call,question_budget,message=None,answers=()):
    """call(prompt) returns actual/fixture response text; all calls metered outside.
    ask(field,text) returns (available,value). No reference is supplied here.
    """
    history=list(answers);questions=[];raw=[]
    while True:
        text=call(prompt(source,context,history,message));raw.append(text)
        try:r=parse(text)
        except (ValueError,TypeError,KeyError,OverflowError) as exc:return dict(status='invalid',reason=str(exc),raw=raw,questions=questions,answers=history,output=None)
        q=r['question']
        if q is None or len(questions)>=question_budget:break
        if any(a['field']==q['field'] for a in history):break
        available,val=ask(q['field'],q['text']);questions.append(dict(field=q['field'],text=q['text'],answered=available))
        if not available:break
        history.append(dict(field=q['field'],value=val))
    return dict(status=r['status'],raw=raw,questions=questions,answers=history,output=r)
