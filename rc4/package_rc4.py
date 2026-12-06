"""Build and audit the manifest-only RC4 source ZIP without network access."""
from __future__ import annotations

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import stat
import tempfile
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parent
ROOT_NAME = "SCL_v1.0.0-rc.4"
MANIFEST = "RC4_SHA256"
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
MAX_ARCHIVED_BYTES = 128 * 1024 * 1024
MAX_ENTRY_COUNT = 5000
HEX256 = re.compile(r"[a-f0-9]{64}\Z")
_FORBIDDEN_PARTS = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", "node_modules", ".ds_store", ".coverage",
    ".idea", ".vscode", "dist", "build", "desktop.ini", "thumbs.db",
}
_WINDOWS_DEVICE = re.compile(r"(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:[.]|$)", re.I)
_FORBIDDEN_SUFFIXES = (".pyc", ".pyo", ".key", ".pem", ".sqlite", ".sqlite3")
_CREDENTIAL_PATTERNS = (
    rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA |ENCRYPTED )?PRIVATE KEY-----",
    rb"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    rb"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    rb"\bsk-(?:proj-)?[A-Za-z0-9_-]{36,}\b",
)


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def safe_name(name: str) -> None:
    """Accept only portable relative paths with no local-state/cache names."""
    require(bool(name) and not any(c in name for c in "\\:\x00\n\r"), "invalid path: " + name)
    parts = name.rstrip("/").split("/")
    require(all(p not in {"", ".", ".."} and not p.endswith((" ", ".")) for p in parts),
            "non-canonical path: " + name)
    require(not PurePosixPath(name).is_absolute() and not PureWindowsPath(name).is_absolute(),
            "absolute path: " + name)
    for p in parts:
        lower = p.casefold()
        require(lower not in _FORBIDDEN_PARTS
                and not (lower == ".env" or lower.startswith(".env."))
                and not lower.endswith(_FORBIDDEN_SUFFIXES)
                and _WINDOWS_DEVICE.match(p) is None,
                "local, sensitive, or nonportable path: " + name)


def parse_manifest(data: bytes) -> dict[str, str]:
    """Read the exact SHA-256 inventory and reject ambiguous rows."""
    manifest: dict[str, str] = {}
    folded: set[str] = set()
    for line in data.decode("utf-8").splitlines():
        digest, name = line.split("  ", 1)
        safe_name(name)
        require(HEX256.fullmatch(digest) is not None, "malformed digest: " + name)
        require(name != MANIFEST and name.casefold() not in folded, "duplicate manifest path: " + name)
        folded.add(name.casefold())
        manifest[name] = digest
    require(bool(manifest), "empty source manifest")
    return manifest


def inspect_members(z: ZipFile) -> list[ZipInfo]:
    """Check paths, case collisions, file types, encryption and extraction size."""
    rows = z.infolist()
    require(0 < len(rows) <= MAX_ENTRY_COUNT, "archive entry count outside audit budget")
    require(sum(x.file_size for x in rows) <= MAX_ARCHIVED_BYTES, "archive data outside audit budget")
    folded: set[str] = set()
    for row in rows:
        name = row.filename
        safe_name(name)
        key = name.rstrip("/").casefold()
        require(key not in folded, "duplicate or case-colliding archive member: " + name)
        folded.add(key)
        kind = stat.S_IFMT(row.external_attr >> 16)
        require(kind in {0, stat.S_IFREG, stat.S_IFDIR}, "unsafe archive member type: " + name)
        require(not row.flag_bits & 1, "encrypted member: " + name)
    return rows


def inspect_payload(payload: bytes, name: str, *, depth: int = 0) -> tuple[int, list[str]]:
    """Review inherited nested ZIPs and look for selected token signatures."""
    if not name.casefold().endswith(".zip"):
        if b"\x00" in payload or len(payload) > 2_000_000:
            return 0, []
        return 0, [name] if any(re.search(p, payload) for p in _CREDENTIAL_PATTERNS) else []
    require(depth < 4, "nested archive exceeds audit budget: " + name)
    count, signals = 1, []
    with ZipFile(BytesIO(payload)) as z:
        for member in inspect_members(z):
            if member.is_dir():
                continue
            n, hits = inspect_payload(z.read(member), f"{name}!/{member.filename}", depth=depth+1)
            count += n
            signals.extend(hits)
    return count, signals


def audit(archive: Path) -> dict[str, object]:
    """Validate exact membership, contents, and the unchanged inherited manifest."""
    archive_digest = sha256(archive.read_bytes()).hexdigest()
    nested_archives, indicators = 0, []
    with ZipFile(archive) as z:
        rows = inspect_members(z)
        require(all(not x.is_dir() and x.filename.startswith(ROOT_NAME + "/") for x in rows),
                "expected one source root and only manifest-listed files")
        names = {x.filename[len(ROOT_NAME)+1:]: x for x in rows}
        require(MANIFEST in names, "missing RC4 manifest")
        manifest_data = z.read(names[MANIFEST])
        manifest = parse_manifest(manifest_data)
        require(set(names) == set(manifest) | {MANIFEST}, "ZIP members do not exactly match manifest")
        for path, expected in manifest.items():
            payload = z.read(names[path])
            require(sha256(payload).hexdigest() == expected, "ZIP hash mismatch: " + path)
            count, alerts = inspect_payload(payload, path)
            nested_archives += count
            indicators.extend(alerts)
        baseline = parse_manifest(z.read(names["RC3_SHA256"]))
        for path, expected in baseline.items():
            path = "rc3_legacy/" + path if path in {"README.md", "CITATION.cff"} else path
            require(manifest.get(path) == expected, "changed inherited RC3 payload: " + path)
    require(not indicators, "selected credential signatures need review: " + ", ".join(indicators))
    return {
        "archive": archive.name, "sha256": archive_digest,
        "members": len(rows), "manifest_entries": len(manifest),
        "inherited_rc3_entries": len(baseline), "nested_archives_checked": nested_archives,
        "credential_signature_hits": indicators,
        "checks": ["exact_manifest_membership", "sha256_and_crc", "portable_relative_paths",
                   "regular_files_only", "no_local_cache_or_environment_paths",
                   "nested_archive_path_check", "selected_credential_signatures", "inherited_rc3_hashes"],
        "limits": "Selected signatures only; not a security, privacy, copyright, or patent audit.",
    }


def build(archive: Path) -> dict[str, object]:
    """Write the ZIP in stable order and validate it before making it available."""
    archive = archive.resolve()
    require(not archive.is_relative_to(ROOT), "choose an output path outside the source tree")
    require(archive.suffix.lower() == ".zip", "output filename must end in .zip")
    require(not archive.exists(), "output already exists")
    manifest_bytes = (ROOT / MANIFEST).read_bytes()
    inventory = parse_manifest(manifest_bytes)
    archive.parent.mkdir(parents=True, exist_ok=True)
    tempname = None
    try:
        with tempfile.NamedTemporaryFile(dir=archive.parent, prefix=".scl-rc4-", suffix=".zip",
                                         delete=False) as handle:
            tempname = Path(handle.name)
        with ZipFile(tempname, mode="w") as z:
            for name in sorted(set(inventory) | {MANIFEST}):
                path = ROOT / name
                require(not path.is_symlink() and path.resolve().is_relative_to(ROOT) and path.is_file(),
                        "source member is not a regular in-tree file: " + name)
                payload = path.read_bytes()
                if name != MANIFEST:
                    require(sha256(payload).hexdigest() == inventory[name], "source hash mismatch: " + name)
                info = ZipInfo(f"{ROOT_NAME}/{name}", date_time=FIXED_TIME)
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o644) << 16
                z.writestr(info, payload, compress_type=ZIP_DEFLATED, compresslevel=9)
        result = audit(tempname)
        # Exclusive publication in the output location; never overwrite.
        archive.hardlink_to(tempname)
        return {**result, "archive": archive.name}
    finally:
        if tempname is not None:
            tempname.unlink(missing_ok=True)


def main() -> int:
    """Run an offline archive audit or generate one verified ZIP."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "audit"))
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    try:
        result = (build if args.mode == "build" else audit)(args.archive)
    except (BadZipFile, ValueError, OSError) as error:
        parser.exit(2, f"Package check failed: {error}\n")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
