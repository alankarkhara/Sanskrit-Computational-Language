"""Build the in-browser engine from the exact RC4 tag plus the local review-only bridge."""
from argparse import ArgumentParser
from datetime import date
from io import BytesIO
import importlib.metadata
from pathlib import Path
from subprocess import check_output
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT=Path(__file__).resolve().parents[1]
PIN="8850fe17c86736ea3f61d2dd7bb830a15ae87021"
PREFIXES=("rc4/core080","rc4/grammar","rc4/language","rc4/morphology","rc4/scl.py","rc4/rc4_examples/snapshot.json","rc4/LICENSE")
OUTPUT=ROOT/"docs/simulator/lab/engine-v3.zip"

def git(*args):
    return check_output(["git",*args],cwd=ROOT)

def build():
    paths=git("ls-tree","-r","--name-only",PIN,"--",*PREFIXES).decode().splitlines()
    payload={p.removeprefix("rc4/"):git("show",f"{PIN}:{p}") for p in paths}
    dist=importlib.metadata.distribution("tzdata")
    assert dist.version=="2026.6"
    for f in dist.files:
        name=str(f)
        if (name.startswith(("tzdata/","tzdata-2026.6.dist-info/licenses/"))
            and "__pycache__" not in name):
            payload[name]=dist.locate_file(f).read_bytes()
    payload["scl_lab_bridge.py"]=(ROOT/"website_tools/rc4_lab_bridge.py").read_bytes()
    data=BytesIO()
    with ZipFile(data,"w",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for name, contents in sorted(payload.items()):
            info=ZipInfo(name,date(2026,12,6).timetuple()[:6])
            info.compress_type=ZIP_DEFLATED
            z.writestr(info,contents)
    return data.getvalue()
if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    b=build()
    if p.parse_args().check:
        assert OUTPUT.read_bytes()==b, "Engine archive differs from tagged inputs"
    else:
        OUTPUT.write_bytes(b)
    print(f"Pinned RC4 engine, frozen snapshot, and tzdata packaged: {len(b):,} bytes")
