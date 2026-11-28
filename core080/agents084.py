"""Two-agent deterministic SCL message wire protocol.
No NLP; claims are closed typed arithmetic propositions. Digests provide integrity,
NOT sender authentication. External authenticated transport remains necessary.
"""
import hashlib,json

class ProtocolError(ValueError):pass

def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def sha(o):return hashlib.sha256(canonical(o).encode('utf-8')).hexdigest()
def fail(test,msg):
    if not test:raise ProtocolError(msg)
def valid_claim(c):
    fail(type(c)==dict and set(c)=={'operator','lhs','rhs','expected'},'claim schema')
    fail(c['operator'] in ('add','subtract','multiply','equal'),'claim operator')
    fail(type(c['lhs'])==int and type(c['rhs'])==int,'claim operands')
    fail(type(c['expected']) in (int,bool),'claim expected type')
    a,b=c['lhs'],c['rhs']
    fail(-(2**63)<=a<=2**63-1 and -(2**63)<=b<=2**63-1,'input overflow')
    answer={'add':lambda:a+b,'subtract':lambda:a-b,'multiply':lambda:a*b,'equal':lambda:a==b}[c['operator']]()
    fail(type(c['expected'])==type(answer),'expected type')
    fail(type(answer)==bool or -(2**63)<=answer<=2**63-1,'result overflow')
    return answer==c['expected']

class Channel:
    def __init__(self,a='AgentA',b='AgentB'):
        fail(type(a)==str and type(b)==str and a and b and a!=b,'agent ids')
        self.agents=(a,b);self.log=[];self.claims={};self.decisions={}
    def append(self,packet):
        fail(type(packet)==dict and set(packet)=={'schema','sequence','previous','sender','recipient','kind','claim_id','claim','references'},'message schema')
        fail(packet['schema']=='scl-agent-084','schema version')
        fail(type(packet['sequence'])==int and packet['sequence']==len(self.log),'sequence')
        fail(packet['previous']==(sha(self.log[-1]) if self.log else 'GENESIS'),'previous digest')
        fail(packet['sender'] in self.agents and packet['recipient'] in self.agents and packet['sender']!=packet['recipient'],'routing')
        fail(packet['kind'] in ('propose','challenge','accept','reject'),'kind')
        fail(type(packet['claim_id'])==str and packet['claim_id'].isascii() and packet['claim_id'].isalnum(),'claim identifier')
        fail(type(packet['references'])==list and all(type(x)==int and 0<=x<len(self.log) for x in packet['references']),'references')
        k=packet['kind']; cid=packet['claim_id']
        if k=='propose':
            fail(cid not in self.claims,'duplicate claim')
            valid_claim(packet['claim']) # checks schema, may contain false expected result
            fail(packet['references']==[],'proposal references')
        else:
            fail(cid in self.claims and packet['claim']==self.claims[cid]['claim'],'claim identity')
            original=self.claims[cid]
            fail(packet['sender']!=original['sender'],'self-review forbidden')
            fail(packet['references']==[original['sequence']],'must reference proposal')
            fail(cid not in self.decisions,'claim already resolved')
            if k=='accept':fail(valid_claim(packet['claim']),'false claim cannot be accepted')
            if k=='reject':fail(not valid_claim(packet['claim']),'true claim cannot be rejected')
        new=dict(packet)
        if k=='propose':self.claims[cid]=new
        if k in ('accept','reject'):self.decisions[cid]=k
        self.log.append(new)
        return sha(new)
    def make(self,sender,kind,cid,claim=None):
        if kind!='propose':
            fail(cid in self.claims,'unknown claim');claim=self.claims[cid]['claim'];refs=[self.claims[cid]['sequence']]
        else:refs=[]
        return {'schema':'scl-agent-084','sequence':len(self.log),'previous':sha(self.log[-1]) if self.log else 'GENESIS',
                'sender':sender,'recipient':self.agents[1] if sender==self.agents[0] else self.agents[0],
                'kind':kind,'claim_id':cid,'claim':claim,'references':refs}

def verify_transcript(messages,agents=('AgentA','AgentB')):
    try:
        c=Channel(*agents)
        for m in messages:c.append(m)
        return True
    except (ProtocolError,TypeError,KeyError,OverflowError,ValueError):return False
