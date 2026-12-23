"""Audit preserved CERT67 replay and diagnostic replacement coverage, not Sanskrit approval."""
import argparse
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
LINE = re.compile(r'^test (\S+) \.\.\. (ok|FAILED|ignored)(?:, [^\r\n]*|[ \t][^\r\n]*)?$', re.M)
TOTAL = re.compile(r'test result: (?:ok|FAILED)\. (\d+) passed; (\d+) failed; (\d+) ignored; (\d+) measured; (\d+) filtered out;')

def digest(data):
    return hashlib.sha256(data).hexdigest()

def parse(text):
    rows = LINE.findall(text)
    outcomes = dict(rows)
    totals = TOTAL.findall(text)
    if len(rows) != len(outcomes) or len(totals) != 1:
        raise ValueError('duplicate outcomes or incomplete suite summary')
    passed, failed, ignored, measured, filtered = map(int, totals[0])
    if measured or filtered or [passed, failed, ignored] != [
        list(outcomes.values()).count(s) for s in ('ok', 'FAILED', 'ignored')
    ]:
        raise ValueError('filtered or inconsistent test transcript')
    return outcomes

def check_sources(root, register, manifest):
    root = Path(root).resolve()
    def read(path):
        file = (root / path).resolve()
        if not file.is_relative_to(root):
            raise ValueError('source path escapes root')
        return file.read_bytes()
    if manifest['github_commit'] != register['source_commit']:
        raise ValueError('wrong source checkpoint')
    for path, spec in register['frozen_prefixes'].items():
        data = read(path)[:spec['bytes']]
        if len(data) != spec['bytes'] or digest(data) != spec['sha256']:
            raise ValueError('historical fixture changed: ' + path)
    for path, expected in register.get('replay_file_hashes', {}).items():
        if digest(read(path)) != expected:
            raise ValueError('CERT67 fixture source changed: ' + path)
    for entry in manifest['files']:
        if digest(read(entry['path'])) != entry['candidate_sha256']:
            raise ValueError('CERT67 source changed: ' + entry['path'])

def reconcile(register, enabled, forced):
    if set(enabled) != set(forced):
        raise ValueError('suite inventory changed between modes')
    if 'ignored' in forced.values() or 'FAILED' in enabled.values():
        raise ValueError('forced skip or enabled failure')
    if any(v == 'ok' and forced[k] != 'ok' for k,v in enabled.items()):
        raise ValueError('enabled pass contradicted')
    failed = {k for k,v in forced.items() if v == 'FAILED'}
    historical = set(register['historical_observed_ids'])
    if len(historical) != len(register['historical_observed_ids']) or not historical <= forced.keys():
        raise ValueError('historical observation missing or duplicate')
    rows = register['rows']
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)) or set(ids) != failed:
        raise ValueError('reconciliation inventory does not exactly match raw failed IDs')
    details = []
    for row in rows:
        name = row['id']
        if row['classification'] != ('historical_open' if name in historical else 'staged_open'):
            raise ValueError('historical/staged classification mismatch')
        if row['review_status'] != 'pending_independent_review' or row['scope'] != 'developer_diagnostic_only':
            raise ValueError('unverified approval or scope escalation')
        tests = row['replacement_tests']
        if not tests or len(set(tests)) != len(tests) or failed.intersection(tests) or set(tests)-forced.keys():
            raise ValueError('invalid or failed replacement: ' + name)
        if not all(forced[t] == 'ok' and enabled[t] == 'ok' for t in tests):
            raise ValueError('replacement not passing in both modes: ' + name)
        if not row['provenance']:
            raise ValueError('missing provenance')
        details.append({'id': name, 'classification': row['classification'],
                        'replacement_tests': tests, 'developer_diagnostic_pass': True,
                        'independently_approved': False})
    return {'historical_original_observed_failures':len(historical),
            'historical_original_now_passing':len(historical-failed),
            'historical_raw_open':len(historical & failed),
            'staged_raw_open':len(failed-historical),
            'raw_forced_passed':sum(v=='ok' for v in forced.values()),
            'raw_forced_failed':len(failed),
            'raw_forced_total':len(forced),
            'enabled_passed':sum(v=='ok' for v in enabled.values()),
            'enabled_ignored':sum(v=='ignored' for v in enabled.values()),
            'developer_reconciled_failure_ids':len(details),
            'developer_reconciled_historical_ids':sum(r['classification']=='historical_open' for r in details),
            'developer_reconciled_staged_ids':sum(r['classification']=='staged_open' for r in details),
            'unique_passing_replacement_tests':len({t for r in details for t in r['replacement_tests']}),
            'independent_approvals':0, 'historical_score_adjusted':False,
            'normative_gate_authorized':False, 'release_authorized':False,
            'rows':details}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source-root', type=Path, default=HERE.parents[2])
    p.add_argument('--register', type=Path, default=HERE/'reconciliation-register.json')
    p.add_argument('--manifest', type=Path, required=True)
    p.add_argument('--enabled', type=Path, required=True)
    p.add_argument('--forced', type=Path, required=True)
    args = p.parse_args()
    register = json.loads(args.register.read_text())
    manifest_bytes = args.manifest.read_bytes()
    if digest(manifest_bytes) != register['manifest_sha256']:
        raise ValueError('CERT67 manifest digest mismatch')
    check_sources(args.source_root, register, json.loads(manifest_bytes))
    enabled = args.enabled.read_bytes()
    forced = args.forced.read_bytes()
    result = reconcile(register, parse(enabled.decode()), parse(forced.decode()))
    result['source_commit'] = register['source_commit']
    result['evidence_kind'] = 'reanalysis_of_preserved_CERT67_native_test_transcripts'
    result['enabled_transcript_sha256'] = digest(enabled)
    result['forced_transcript_sha256'] = digest(forced)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
