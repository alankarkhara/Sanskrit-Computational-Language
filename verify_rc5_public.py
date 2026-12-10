"""Public source RC5 gate, not a replay of the private 68-component legacy gate."""
import argparse
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

import verify_rc5 as private_gate

ROOT = Path(__file__).resolve().parent
HISTORICAL_OMISSIONS = {
    "release_evidence/312/native/transcripts.jsonl.gz": "fdb08d1bc7d0dcf58ba4dc98de6e857678a2c786bea6e1b26348d8cd2aa90d73",
    "EXTERNAL_RESULTS_076.json": "81feceec81f8e057a92d1cb93ecc207b77cb89eac52b1599f662642ab3802656",
    "external/ufal_published_excerpt_076.conllu": "52852fc8ab0d0c2c22e1d2e04b521d7b68b29bf4e40fb859b70c065401f38d6f",
    "research/history/SCL_RC3_Complete_Research_Package.zip": "de378c6b04a2c023a827517e7a9eeac20761c749b6244e2bbb4e92c079e00e2e",
}
# Exact original → redacted hashes. These are explicit public variants, never
# treated as matches for the historical source; changing one needs review.
HISTORICAL_REDACTIONS = {
    "RELEASE_076.md": ("599ea629e14fa19f1a211b254e1bab26c735aba0b88697ac4d81054754c36a6e",
                      "117153896dd1ac8c755eda27e5cb1ae42c1fe737bb889c4eadb3ef69742866d6"),
    "THIRD_PARTY_NOTICES.md": ("ba085c740ac37c96df3975dbc748ed85776d274f8a348f7ed343e7de3f1b07c9",
                               "f8809a649d58b3651b77b7351c470aa0099e94a27271c0d06dc959ab3e927418"),
    "docs/RC4_RELEASE_ASSESSMENT.md": ("8f3a32b429f56ba08da4ee053f494b0dbdf5204a12c0114c26795cfed7b5de29",
                                      "9466555f2519f90f92d267ac2f3640b74f7914925aa3d3bb4c2b1b423bcf7a6f"),
}
INHERITED_OMISSIONS = {
    "test_external076.ExternalSampleTests.test_published_excerpt_counts": "Requires the omitted UFAL corpus excerpt",
    "test_external076.ExternalSampleTests.test_metrics_not_invented": "Requires the omitted UFAL corpus excerpt",
    "test_external076.ExternalSampleTests.test_no_unsupported_prediction_counted_correct": "Requires the omitted UFAL corpus excerpt",
    "test_rc4_release_catalog.ReleaseCatalog.test_exact_historical_baselines": "Opens the omitted historical omnibus ZIP",
}
DENIED_PREFIXES = ("rc5/e3_evidence/",)
DENIED_PATHS = {"rc5/e3ai2/PROTOCOL.md", "release_evidence/312/native/transcripts.jsonl.gz"}
DENIED_BASENAMES = {"ufal_published_excerpt_076.conllu", "EXTERNAL_RESULTS_076.json",
                    "SCL_RC3_Complete_Research_Package.zip"}
CREDENTIAL_PATTERNS = (
    rb"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED )?PRIVATE KEY-----",
    rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b",
    rb"\bgh[pousr]_[A-Za-z0-9]{30,}\b",
    rb"\bgithub_pat_[A-Za-z0-9_]{40,}\b",
    rb"\bsk-(?:proj-|ant-|svcacct-)[A-Za-z0-9_-]{20,}\b",
    rb"\bxox[baprs]-[0-9A-Za-z-]{15,}\b",
)


def verify_historical():
    report = {}
    for version in ("RC3", "RC4"):
        exact, omitted, redacted = 0, [], []
        seen = set()
        for line in (ROOT / (version + "_SHA256")).read_text().splitlines():
            historical, name = line.split("  ", 1)
            if name in seen:
                raise ValueError(f"duplicate {version} path: {name}")
            seen.add(name)
            if name in HISTORICAL_OMISSIONS:
                if (ROOT / name).exists() or historical != HISTORICAL_OMISSIONS[name]:
                    raise ValueError(f"unexpected historical omission state: {name}")
                omitted.append(name)
                continue
            if version == "RC3" and name in ("README.md", "CITATION.cff"):
                loc = ROOT / "rc3_legacy" / name
            elif name in private_gate.RESTORE:
                loc = private_gate.LEGACY / private_gate.RESTORE[name]
            else:
                loc = ROOT / name
            if name in HISTORICAL_REDACTIONS:
                before, after = HISTORICAL_REDACTIONS[name]
                if historical != before or private_gate.sha(loc) != after:
                    raise ValueError(f"unreviewed {version} redaction: {name}")
                redacted.append(name)
            elif private_gate.sha(loc) == historical:
                exact += 1
            else:
                raise ValueError(f"{version} historical mismatch: {name}")
        if set(omitted) != HISTORICAL_OMISSIONS.keys():
            raise ValueError(f"{version} historical omission register incomplete")
        expected = HISTORICAL_REDACTIONS.keys() - ({"docs/RC4_RELEASE_ASSESSMENT.md"} if version == "RC3" else set())
        if set(redacted) != expected:
            raise ValueError(f"{version} historical redaction register incomplete")
        report[version] = dict(exact=exact, omitted=sorted(omitted), redacted=sorted(redacted))
    return report


def enforce_public_policy():
    """Check all tracked paths, including public-site files outside RC5 hashes."""
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    names = raw.decode("utf-8").rstrip("\0").split("\0")
    if not names or names == [""]:
        raise ValueError("public-source gate requires a Git checkout")
    patterns = [re.compile(pattern) for pattern in CREDENTIAL_PATTERNS]
    hits = []
    for name in sorted(set(names)):
        parts = Path(name).parts
        path = ROOT / name
        if (name.startswith(DENIED_PREFIXES) or name in DENIED_PATHS or Path(name).name in DENIED_BASENAMES
            or Path(name).suffix.lower() in {".conllu", ".pem", ".p12", ".pfx", ".key"}
            or any(part == ".env" or part.startswith(".env.") for part in parts)):
            raise ValueError(f"nonpublic path present: {name}")
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f"missing or nonregular tracked path: {name}")
        # Report only paths, never any matched credential-like value.
        data = path.read_bytes()
        if any(pattern.search(data) for pattern in patterns):
            hits.append(name)
    if hits:
        raise ValueError("credential-like pattern in tracked files: " + ", ".join(hits))
    return dict(tracked_files=len(set(names)), credential_pattern_matches=0,
                limits="Fixed-pattern scan; no claim of exhaustive secret/privacy or rights clearance")


def _flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from _flatten(test)
        else:
            yield test


def inherited_tests(log):
    inherited = list(_flatten(unittest.defaultTestLoader.discover(str(ROOT / "tests"))))
    omitted = {t.id() for t in inherited if t.id() in INHERITED_OMISSIONS}
    if omitted != INHERITED_OMISSIONS.keys():
        raise ValueError("incorrect inherited test omission set")
    selected = unittest.TestSuite(t for t in inherited if t.id() not in omitted)
    with log.open("w", encoding="utf-8") as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(selected)
    if not result.wasSuccessful():
        raise SystemExit("inherited source regression failed: " + str(log))
    return dict(discovered=len(inherited), run=result.testsRun, skipped_by_test_runner=len(result.skipped),
                excluded_fixture_test_ids=sorted(omitted),
                exclusion_reasons={k: INHERITED_OMISSIONS[k] for k in sorted(omitted)})


def verify(out):
    import importlib.metadata
    import platform
    from zoneinfo import reset_tzpath

    out = out.resolve()
    if out.is_relative_to(ROOT):
        raise ValueError("output must be outside repository")
    out.mkdir(parents=True, exist_ok=False)
    reset_tzpath(())
    expected = {"cryptography": "46.0.4", "cffi": "2.0.0", "pycparser": "3.0", "tzdata": "2026.6"}
    versions = {p: importlib.metadata.version(p) for p in expected}
    if versions != expected:
        raise ValueError("pinned environment mismatch: " + str(versions))
    info = dict(
        profile="RC5 public source gate",
        python=platform.python_version(),
        dependencies=versions,
        manifest_hashes=private_gate.verify_manifest(),
        historical_source_hashes=verify_historical(),
        rule_counts=private_gate.validate_counts(),
        public_policy=enforce_public_policy(),
        private_68_component_gate="not run by public CI; requires the historical snapshot as published separately",
    )
    private_gate.run(["tools/rc5_quickstart.py"], out / "quickstart.json")
    for n in ("rc3", "rc4"):
        private_gate.run(["core080_cli.py", f"language/{n}_rules.scl"], out / f"{n}-native-rules.log")
    info["quickstart_and_native_libraries"] = "passed"
    regression = out / "rc5-regression.log"
    private_gate.run(["-m", "unittest", "discover", "-s", "rc5", "-p", "test_*.py", "-v"], regression)
    match = re.search(r"^Ran ([0-9]+) tests? in ", regression.read_text(), re.M)
    if not match or int(match[1]) != 410:
        raise ValueError("expected 410 RC5 regression tests")
    info["rc5_regression_tests"] = int(match[1])
    info["inherited_source_regression"] = inherited_tests(out / "inherited-source-regression.log")
    text = json.dumps(info, ensure_ascii=False, indent=2) + "\n"
    (out / "summary.json").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    verify(parser.parse_args().output)
