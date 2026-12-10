"""RC5 release integrity, local regression and unmodified inherited RC4 gate."""
import argparse,csv,hashlib,importlib.metadata,json,os,platform,re,shutil,subprocess,sys,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MANIFEST='RC5_RELEASE_MANIFEST.json'
RESTORE={'README.md':'README.md','CITATION.cff':'CITATION.cff','.github/workflows/ci.yml':'ci.yml'}
LEGACY=ROOT/'docs/rc5/legacy_rc4_metadata'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify_manifest():
    m=json.loads((ROOT/MANIFEST).read_text());files=m['files']
    if MANIFEST in files or not files:raise ValueError('invalid manifest')
    for name,h in files.items():
        p=(ROOT/name).resolve()
        if not p.is_relative_to(ROOT) or not p.is_file() or sha(p)!=h:raise ValueError('release hash mismatch: '+name)
    return len(files)
def verify_inherited_metadata():
    n=0
    for line in (ROOT/'RC4_SHA256').read_text().splitlines():
        h,name=line.split('  ',1);p=LEGACY/RESTORE[name] if name in RESTORE else ROOT/name
        if sha(p)!=h:raise ValueError('historical RC4 hash mismatch: '+name)
        n+=1
    return n

def validate_counts():
    d=ROOT/'docs/rc5';c=json.loads((d/'RULE_COUNTS.json').read_text())
    with (d/'PANINIAN_RULE_REGISTER.csv').open(encoding='utf-8') as f:p=list(csv.DictReader(f))
    with (d/'SCL_RULE_REGISTER.csv').open(encoding='utf-8') as f:s=list(csv.DictReader(f))
    from collections import Counter
    if len({r['sutra_id'] for r in p})!=len(p) or len(p)!=c['paninian_reference_count'] or dict(Counter(r['classification'] for r in p))!=c['paninian_classes']:raise ValueError('Pāṇinian register mismatch')
    if len({r['identifier'] for r in s})!=len(s) or len(s)!=c['scl_register_rows'] or dict(Counter(r['kind'] for r in s))!=c['scl_classes']:raise ValueError('SCL register mismatch')
    return c

def run(args,log,cwd=ROOT):
    env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONTZPATH':''}
    with log.open('w',encoding='utf-8') as f:p=subprocess.run([sys.executable,'-B',*args],cwd=cwd,env=env,stdout=f,stderr=subprocess.STDOUT)
    if p.returncode:raise SystemExit('failed: '+str(log))

def verify(out,checks_only=False):
    out=out.resolve()
    if out.is_relative_to(ROOT):raise ValueError('output must be outside release tree')
    out.mkdir(parents=True,exist_ok=False)
    from zoneinfo import reset_tzpath
    reset_tzpath(())
    expected={'cryptography':'46.0.4','cffi':'2.0.0','pycparser':'3.0','tzdata':'2026.6'}
    versions={p:importlib.metadata.version(p) for p in expected}
    if versions!=expected:raise ValueError('pinned environment mismatch: '+str(versions))
    info={'profile':'RC5-E4.46 staging','python':platform.python_version(),'dependencies':versions,'manifest_hashes':verify_manifest(),'rc4_compatibility_hashes':verify_inherited_metadata(),'rule_counts':validate_counts(),'checks_only':checks_only}
    run(['tools/rc5_quickstart.py'],out/'quickstart.json')
    for n in ('rc3','rc4'):run(['core080_cli.py',f'language/{n}_rules.scl'],out/f'{n}-native-rules.log')
    info['quickstart_and_native_libraries']='passed'
    if not checks_only:
        run(['-m','unittest','discover','-s','rc5','-p','test_*.py','-v'],out/'rc5-regression.log')
        with tempfile.TemporaryDirectory(prefix='scl-rc4-metadata-restore-') as t:
            stage=Path(t)/'rc4';shutil.copytree(ROOT,stage,ignore=shutil.ignore_patterns('.git','.venv','venv','__pycache__','*.pyc'))
            for path,legacy in RESTORE.items():shutil.copyfile(LEGACY/legacy,stage/path)
            # The old gate independently checks all its historical file hashes.
            run(['verify_rc4.py','--output',str(out/'rc4-gate')],out/'rc4-gate-console.log',stage)
        gate=json.loads((out/'rc4-gate/summary.json').read_text());info['inherited_gate_components']=len(gate['passed']);info['rc5_regression']='passed'
    (out/'summary.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(info,ensure_ascii=False,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);p.add_argument('--checks-only',action='store_true');a=p.parse_args();verify(a.output,a.checks_only)
