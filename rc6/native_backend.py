"""Opt-in exact revision native SCL derivation subprocess, never authorizes actions."""
import json, subprocess
from pathlib import Path
from rc6.review import fingerprint
from rc6.g1_registry import build
REV="13beec79245b566eb5c10b2eca572945c4f3de92"
class NativeBackend:
    def __init__(self,binary):
        self.binary=str(Path(binary).resolve(strict=True));self.ids={x['canonical_id'] for x in build()}
    def validate(self,r,request):
        if r.get('schema')!='scl.rc6.native-derivation/1' or r.get('source_revision')!=REV or r.get('authorized') is not False or r.get('executed') is not False:raise ValueError('unexpected native backend envelope')
        report=r['report'];vs=[]
        for v in report['variants']:
            v=dict(v,history=[dict(s,canonical_rule_id=s['code'] if s['source']=='Ashtadhyayi' and s['code'] in self.ids else None) for s in v['history']])
            vs.append(dict(v,id=fingerprint(v)))
        return dict(schema=r['schema'],source_revision=REV,request=request,authorized=False,executed=False,status=report['status'],reason=report.get('reason'),variants=vs)
    def derive(self,request):
        data=json.dumps(request,ensure_ascii=True).encode()
        if len(data)>16384:raise ValueError('request exceeds native limit')
        try:
            r=subprocess.run([self.binary],input=data,capture_output=True,timeout=10,check=True)
            return self.validate(json.loads(r.stdout),request)
        except (subprocess.SubprocessError,ValueError,KeyError,TypeError) as e:
            return dict(schema='scl.rc6.native-derivation/1',source_revision=REV,request=request,authorized=False,executed=False,status='backend_error',reason=type(e).__name__,variants=[])
