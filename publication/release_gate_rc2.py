"""Check the RC2 file manifest and the inherited RC1 acceptance gate."""
import hashlib,json,subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'RC2_MANIFEST.json').read_text(encoding='utf-8'))
if m['version']!='1.0.0-rc.2':raise SystemExit('Wrong manifest version')
for name,expected in m['files'].items():
    p=root/name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=expected:
        raise SystemExit('RC2 file missing or changed: '+name)
print('PASS: '+str(len(m['files']))+' RC2 file hashes',flush=True)
subprocess.run([sys.executable,'publication/release_gate.py'],cwd=root,check=True)
