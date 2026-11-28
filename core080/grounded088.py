"""SCL 0.8.8: narrow grounded/typed task semantics; no arbitrary AI truth claims.
Object payloads and messages use canonical JSON and are confined to pure arithmetic.
"""
import hashlib, json
from core080.language import parse, SclError, INT_MIN, INT_MAX

class ContractError(SclError): pass

def reject(ok, why):
    if not ok: raise ContractError(why)

def canonical(obj): return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def digest(obj): return hashlib.sha256(canonical(obj)).hexdigest()
def scalar(node, name):
    reject(isinstance(node,tuple) and len(node)==2 and node[0]==name and isinstance(node[1],str),f'expected {name}')
    return node[1]
def attrs(node, required):
    out={}
    for n in node[1:]:
        reject(isinstance(n,tuple) and len(n)==2 and isinstance(n[0],str) and isinstance(n[1],str),'invalid field')
        reject(n[0] in required and n[0] not in out,'duplicate or unexpected field')
        out[n[0]]=n[1]
    reject(set(out)==set(required),'missing fields')
    return out

def compile_contract(source):
    root=parse(source)
    reject(isinstance(root,tuple) and root and root[0]=='kārya_niścaya','expected kārya_niścaya')
    participants={};objects={};permissions=set();job=None
    phase=0
    for n in root[1:]:
        reject(isinstance(n,tuple) and n,'invalid form')
        if n[0]=='bhāgī':
            reject(phase==0 and len(n)==3 and n[2] in ('manuṣya','abhikartṛ'),'participant placement/type')
            reject(n[1] not in participants,'duplicate principal');participants[n[1]]=n[2]
        elif n[0]=='vastu':
            phase=max(phase,1)
            d=attrs(n,('id','prakāra','mūlya'))
            reject(d['id'] not in objects,'duplicate object')
            reject(d['prakāra']=='Int64','unsupported object type')
            reject(d['mūlya'].lstrip('-').isdigit() and str(int(d['mūlya']))==d['mūlya'],'noncanonical Int64')
            val=int(d['mūlya']); reject(INT_MIN<=val<=INT_MAX,'overflow')
            obj={'id':d['id'],'type':'Int64','value':val}
            objects[d['id']]={**obj,'digest':digest(obj)}
        elif n[0]=='adhikāra':
            phase=max(phase,2)
            d=attrs(n,('kartṛ','kriyā','prabhāva'))
            reject(d['kartṛ'] in participants,'unknown grant principal')
            reject(d['kriyā']=='yoga' and d['prabhāva']=='śuddha','unsupported authority')
            reject((d['kartṛ'],d['kriyā'],d['prabhāva']) not in permissions,'duplicate grant')
            permissions.add((d['kartṛ'],d['kriyā'],d['prabhāva']))
        elif n[0]=='ādeśa':
            phase=3
            reject(job is None,'multiple tasks not allowed')
            d=attrs(n,('id','kartṛ','pratigrahītṛ','kriyā','vāma','dakṣiṇa','pariṇāma','prabhāva','anumati'))
            reject(d['kartṛ'] in participants and d['pratigrahītṛ'] in participants and d['kartṛ']!=d['pratigrahītṛ'],'routing')
            reject(d['pratigrahītṛ'] in [x[0] for x in permissions],'recipient lacks grant')
            reject(d['kriyā']=='yoga' and d['prabhāva']=='śuddha' and d['anumati']=='antarika','unsupported operation/effect/permission')
            reject((d['pratigrahītṛ'],'yoga','śuddha') in permissions,'not authorized')
            reject(d['vāma'] in objects and d['dakṣiṇa'] in objects,'unresolved typed object')
            reject(d['pariṇāma']=='Int64','wrong result type')
            job=d
        else: raise ContractError('unknown syntax '+str(n[0]))
    reject(len(participants)==2 and job is not None,'requires two participants and one task')
    return {'schema':'scl-grounded-088','participants':participants,
            'objects':{k:objects[k] for k in sorted(objects)},
            'grants':[list(p) for p in sorted(permissions)], 'task':job}

def execute(source, fuel=1):
    reject(type(fuel)==int and 0<=fuel<=1000000,'invalid fuel')
    contract=compile_contract(source);job=contract['task'];objects=contract['objects']
    x=objects[job['vāma']]['value'];y=objects[job['dakṣiṇa']]['value']
    if fuel==0: result={'status':'out_of_fuel','steps':0,'value':None}
    elif not INT_MIN <= x+y <= INT_MAX: result={'status':'overflow','steps':1,'value':None}
    else: result={'status':'success','steps':1,'value':x+y}
    certificate={'schema':'scl-execution-088','contract_sha256':digest(contract),
                 'object_digests':{k:v['digest'] for k,v in objects.items()},
                 'requester':job['kartṛ'],'executor':job['pratigrahītṛ'],
                 'task':job['id'],'operation':'yoga','effect':'pure',
                 'observations':['status','steps','value'],'fuel':fuel,'result':result}
    return {'contract':contract,'certificate':certificate}

def verify(source, certificate):
    try:
        if type(certificate)!=dict or set(certificate)!=set(execute(source,1)['certificate']):return False
        return execute(source,certificate['fuel'])['certificate']==certificate
    except (TypeError,ValueError,KeyError,OverflowError):return False
