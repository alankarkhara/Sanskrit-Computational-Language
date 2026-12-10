"""Check inherited bytes and exercise RC2's own gate in its original context."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    tree = Path(tmp) / "source"
    shutil.copytree(root, tree, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    shutil.copytree(root / "validation_rc3/rc2_originals", tree, dirs_exist_ok=True)
    subprocess.run([sys.executable, "publication/release_gate_rc2.py"], cwd=tree, check=True)
