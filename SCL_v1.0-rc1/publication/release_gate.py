"""Fail-closed SCL publication candidate acceptance checks (stdlib only)."""
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
ROOT=Path(__file__).resolve().parent.parent
manifest=json.loads((ROOT/'publication/BASELINE_SHA256.json').read_text(encoding='utf8'))['files']
archived_paths={
    "README.md": "docs/archive/README_pre_v1_release.md",
    "LICENSE-DECISION-REQUIRED.md": "docs/archive/LICENSE_DECISION_HISTORICAL.md",
}
for name,digest in manifest.items():
    path=ROOT/archived_paths.get(name,name)
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=digest:
        raise SystemExit('FAIL: inherited archive file missing/modified: '+name)

def run(*args):
    p=subprocess.run([sys.executable,*args],cwd=ROOT,text=True,capture_output=True,timeout=45)
    if p.returncode:
        raise SystemExit('FAIL: '+repr(args)+'\n'+p.stdout+'\n'+p.stderr)
    return p.stdout.strip()

def valid_certificate(cli,source,*extra):
    with tempfile.TemporaryDirectory() as d:
        cert=Path(d)/'certificate.json'
        cert.write_text(run(cli,source,*extra),encoding='utf8')
        if run(cli,source,'--verify',str(cert))!='VALID':
            raise SystemExit('FAIL: certificate verification '+source)
        content=json.loads(cert.read_text())
        content['publication_tamper_probe']=True
        cert.write_text(json.dumps(content),encoding='utf8')
        if run_verification_succeeds(cli,source,str(cert)):
            raise SystemExit('FAIL: certificate tolerated extra tampered field '+source)

def run_verification_succeeds(cli,source,cert):
    p=subprocess.run([sys.executable,cli,source,'--verify',cert],cwd=ROOT,text=True,capture_output=True,timeout=45)
    return p.returncode==0 and p.stdout.strip()=='VALID'

legacy=['namaste.scl','gaṇanā.scl','kāraka.scl','kāraka_v02.scl','niyama.scl','vibhakti.scl','morphology_alpha.scl','karaka_context_beta.scl','native_sandhi_064.scl','native_068.scl']
for e in legacy: run('scl.py','examples/'+e)
run('core080_cli.py','core080/examples/semantic_core_080.scl')
valid_certificate('core080_cli.py','core080/examples/semantic_core_080.scl','--certify')
valid_certificate('native085_cli.py','core080/examples/native_agents_085.scl')
print('PASS: '+str(len(manifest))+' inherited checksums; '+str(len(legacy))+' legacy programs; strict core; core certificate; native SCL agent transcript')
