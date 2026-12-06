"""Verify the exact historical ZIPs already carried inside the pinned RC3 package."""
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = "research/history/SCL_RC3_Complete_Research_Package.zip"
PINS = {
    "RC1": "d9c6547ee8da1ec4fbe3e31e0d38ef36b7f0e09e28b8486eb47c3c509c1cc4c7",
    "RC2": "9a95c6b2fa2bb7169993a0324f15d3ff37768f84b5ee07c787b0d2bab14cae4c",
}
PUBLISHED_RC3 = "d0adabdab2a2ba8309b6aedfe503c101115ce85a8a7d4f2cc1129757691b4cf0"


def digest(data):
    """Return an unambiguous digest of a complete byte payload."""
    return hashlib.sha256(data).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def audit(published_rc3=None):
    """Verify nested snapshots; optionally compare against the public RC3 release ZIP."""
    out = {}
    with ZipFile(ROOT / RESEARCH) as research:
        for label, pin in PINS.items():
            path = f"history/{label}_baseline.zip"
            payload = research.read(path)
            require(digest(payload) == pin, "changed baseline archive: " + label)
            with ZipFile(BytesIO(payload)) as baseline:
                require(baseline.testzip() is None, "damaged baseline archive: " + label)
                members = {item.filename.split("/", 1)[1]: baseline.read(item)
                           for item in baseline.infolist() if not item.is_dir()}
                out[label] = {"path": path, "sha256": pin, "file_count": len(members)}
                if label == "RC2":
                    recorded = json.loads(members["RC2_MANIFEST.json"])
                    require(recorded["base_archive_sha256"] == PINS["RC1"], "RC2 does not pin bundled RC1")
                    require(members["RC2_MANIFEST.json"] == (ROOT / "RC2_MANIFEST.json").read_bytes(),
                            "RC2 manifest differs")
                    files = recorded["files"]
                    require(set(members) == set(files) | {"RC2_MANIFEST.json"},
                            "RC2 membership differs")
                    for name, expected in files.items():
                        require(digest(members[name]) == expected, "RC2 file differs: " + name)
                    out[label]["manifest_verified_files"] = len(files)
    if published_rc3 is not None:
        data = Path(published_rc3).read_bytes()
        require(digest(data) == PUBLISHED_RC3, "wrong published RC3 release archive")
        with ZipFile(BytesIO(data)) as rc3:
            manifest = (ROOT / "RC3_SHA256").read_bytes()
            prefix = "SCL_v1.0.0-rc.3/"
            require(rc3.read(prefix + "RC3_SHA256") == manifest, "RC3 manifest differs")
            rows = [row.split("  ", 1) for row in manifest.decode().splitlines()]
            for expected, name in rows:
                archived = rc3.read(prefix + name)
                local = ROOT / ("rc3_legacy/" + name if name in {"README.md", "CITATION.cff"} else name)
                require(digest(archived) == expected and archived == local.read_bytes(),
                        "published RC3 payload differs: " + name)
            out["published_RC3"] = {"sha256": PUBLISHED_RC3, "matched_source_files": len(rows)}
    return out


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published-rc3", type=Path)
    print(json.dumps(audit(parser.parse_args().published_rc3), indent=2, sort_keys=True))
