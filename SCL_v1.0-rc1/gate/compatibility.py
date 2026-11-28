"""Bounded cross-release behavioral comparisons with subprocess isolation."""
import subprocess,sys,json,hashlib
from pathlib import Path

def capture(root,path,timeout=0.6):
    try:
        p=subprocess.run([sys.executable,'scl.py',str(path)],cwd=root,text=True,capture_output=True,timeout=timeout)
        return {'exit':p.returncode,'stdout':p.stdout,'stderr':p.stderr}
    except subprocess.TimeoutExpired:return {'error':'TIMEOUT'}

def run(archives,latest,limit=250):
    results=[]
    for old in archives:
        for ex in sorted((old/'examples').glob('*.scl'))[:2]:
            if len(results)>=limit:break
            a=capture(old,ex.resolve())
            b=capture(latest,ex.resolve())
            results.append({'release':old.name,'example':ex.name,'matched':a==b,'original':a,'latest':b})
    return {'schema':'scl.gate.compatibility/1','results':results,
            'matched':sum(v['matched'] for v in results),'total':len(results),
            'failures':[{'release':v['release'],'example':v['example'],'original':v['original'],'latest':v['latest']} for v in results if not v['matched']]}
