"""Reproducible browser slice: released RC6 Python plus inherited RC5 lab assets."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from io import BytesIO
import argparse, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/simulator/rc6/engine-rc6.zip'
def build():
    with ZipFile(ROOT/'docs/simulator/rc5/engine-rc5.zip') as z:
        payload={n:z.read(n) for n in z.namelist()}
    # Refresh inherited modules from the release, rather than assuming identical code.
    for n in list(payload):
        path=ROOT/n
        if n.endswith('.py') and path.is_file():payload[n]=path.read_bytes()
    for folder in ('rc6','rc5','core080','grammar','language','morphology'):
        for p in (ROOT/folder).glob('*.py'):
            if not p.name.startswith('test_'):
                payload[str(p.relative_to(ROOT))]=p.read_bytes()
    for path in ('docs/rc6/ALANKAR_TAXONOMY.json',
                 'research/rc6/cert44/ALANKAR_CONSOLIDATED_REGISTER.json',
                 'research/rc6/cert46/ALANKAR_CERT46_REGISTER.json',
                 'research/rc6/cert47/ALANKAR_CERT47_REGISTER.json',
                 'research/rc6/cert71/ALANKAR_CERT71_REGISTER.json',
                 'research/rc6/cert46/constructions.json','research/rc6/cert47/constructions.json'):
        payload[path]=(ROOT/path).read_bytes()
    for name in ('rc6_lab_bridge.py','rc5_lab_bridge.py','rc5_lab_snapshot.json'):
        payload[name]=(ROOT/'website_tools'/name).read_bytes()
    b=BytesIO()
    with ZipFile(b,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        for n,v in sorted(payload.items()):
            info=ZipInfo(n,(2026,12,23,0,0,0));info.compress_type=ZIP_DEFLATED
            z.writestr(info,v)
    return b.getvalue()
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');a=parser.parse_args()
    data=build()
    if a.check:assert OUT.read_bytes()==data
    else:OUT.write_bytes(data)
    print(len(data),hashlib.sha256(data).hexdigest())
