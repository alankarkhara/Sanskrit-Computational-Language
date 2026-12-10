"""Rebuild the review-only browser bundle without changing the RC5 tag."""
from argparse import ArgumentParser
import ast
from importlib.util import resolve_name
from importlib.metadata import distribution
from io import BytesIO
from pathlib import Path
from subprocess import check_output
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
PIN = "9a10bd0844e95ae1fa00c59686cae86beea49b69"
OUTPUT = ROOT / "docs/simulator/rc5/engine-rc5.zip"

def git(*args):
    return check_output(["git", *args], cwd=ROOT)

def build():
    paths = git("ls-tree", "-r", "--name-only", PIN, "--", "rc5", "core080", "grammar",
                "language", "morphology", "scl.py", "LICENSE", "THIRD_PARTY_NOTICES.md").decode().splitlines()
    data_files = {"grammar/compound_members_rc4.json", "grammar/coverage065.json",
                  "grammar/sutra_registry.json", "core080/operational_rules.json",
                  "language/rc3_rules.scl", "language/rc4_rules.scl",
                  "LICENSE", "THIRD_PARTY_NOTICES.md"}
    modules = {p.removesuffix(".py").removesuffix("/__init__").replace("/", "."): p
               for p in paths if p.endswith(".py") and p.count("/") <= 1
               and not Path(p).name.startswith("test_")}
    payload = {p: git("show", f"{PIN}:{p}") for p in paths if p in data_files}
    pending = ["rc5.e446_hybrid", "rc5.integrated", "rc5.clarification_display", "core080.grounded089"]
    while pending:
        name = pending.pop()
        if name not in modules or modules[name] in payload:
            continue
        path = modules[name]
        source = payload[path] = git("show", f"{PIN}:{path}")
        package = name if path.endswith("/__init__.py") else name.rpartition(".")[0]
        if package and package != name:
            pending.append(package)
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                pending.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                target = node.module or ""
                if node.level:
                    target = resolve_name("." * node.level + target, package)
                pending.append(target)
                pending.extend(f"{target}.{alias.name}" for alias in node.names)
    tz = distribution("tzdata")
    if tz.version != "2026.6":
        raise ValueError("Use the release's pinned tzdata==2026.6")
    for f in tz.files:
        name = str(f)
        if "__pycache__" not in name and name.startswith(("tzdata/", "tzdata-2026.6.dist-info/")):
            payload[name] = tz.locate_file(f).read_bytes()
    for name in ("rc5_lab_bridge.py", "rc5_lab_snapshot.json"):
        payload[name] = (ROOT / "website_tools" / name).read_bytes()
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name, contents in sorted(payload.items()):
            info = ZipInfo(name, (2026, 12, 10, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            archive.writestr(info, contents)
    return buffer.getvalue()

if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    contents = build()
    if parser.parse_args().check:
        if OUTPUT.read_bytes() != contents:
            raise SystemExit("Browser engine differs from the pinned inputs")
    else:
        OUTPUT.write_bytes(contents)
    print(f"Pinned RC5 browser bundle: {len(contents):,} bytes")
