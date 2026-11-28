"""Independent execution-evidence verifier (no import of verified096)."""
import hashlib
from core080.grounded088 import canonical,digest
from core080.grounded089 import signature_ok
from core080.language import INT_MIN,INT_MAX

def verify(contract,objects,grant,approval,evidence,authority_pub,owner_pub,now):
    try:
        if not(type(contract)==dict and type(objects)==dict and type(grant)==dict and type(approval)==dict and type(evidence)==dict and type(now)==int):return False
        if set(contract)!={'task_id','owner','executor','operation','object_id','object_type','result_type','effect','permission','constraints'}:return False
        if contract['effect']!='pure' or contract['permission']!='internal' or 'no_modify' not in contract['constraints']:return False
        if contract['owner']==contract['executor']:return False
        obj=objects[contract['object_id']]
        if type(obj)!=dict or set(obj)!={'type','value','sha256'} or obj['type']!=contract['object_type']:return False
        if hashlib.sha256(canonical({'type':obj['type'],'value':obj['value']})).hexdigest()!=obj['sha256']:return False
        g=grant['grant'];a=approval['payload'];b=evidence['body']
        if not signature_ok(authority_pub,g,grant['signature']) or not signature_ok(owner_pub,a,approval['signature']):return False
        if g!={'schema':'scl-authority-096','executor_key':b['executor_key'],'executor':contract['executor'],'owner':contract['owner'],'task_id':contract['task_id'],'contract_digest':digest(contract),'operation':contract['operation'],'effect':'pure','expiry':g['expiry'],'nonce':g['nonce']}:return False
        if type(g['expiry'])!=int or now>g['expiry'] or type(g['nonce'])!=str or len(g['nonce'])<12:return False
        if approval['owner_key']!=owner_pub or a!={'schema':'scl-approval-096','task_id':contract['task_id'],'contract_digest':digest(contract),'owner':contract['owner'],'approved':True}:return False
        if b!={'schema':'scl-evidence-096','contract_digest':digest(contract),'object_sha256':obj['sha256'],'grant_digest':digest(grant),'approval_digest':digest(approval),'executor_key':b['executor_key'],'result':b['result'],'observations':['status','value','type','steps'],'effect':'pure'}:return False
        if not signature_ok(b['executor_key'],b,evidence['signature']):return False
        if contract['operation']=='count_tokens' and obj['type']=='UTF8Document' and contract['result_type']=='Int64' and type(obj['value'])==str and len(obj['value'].encode('utf-8'))<=65536:
            expected={'status':'success','value':len(obj['value'].split()),'type':'Int64','steps':1}
        elif contract['operation']=='add_int64' and obj['type']=='Int64Pair' and contract['result_type']=='Int64' and type(obj['value'])==list and len(obj['value'])==2 and all(type(i)==int and INT_MIN<=i<=INT_MAX for i in obj['value']):
            n=sum(obj['value']);expected={'status':'success','value':n,'type':'Int64','steps':1} if INT_MIN<=n<=INT_MAX else {'status':'overflow','value':None,'type':'Int64','steps':1}
        else:return False
        return b['result']==expected
    except (ValueError,KeyError,TypeError,OverflowError,UnicodeError,AttributeError):return False
