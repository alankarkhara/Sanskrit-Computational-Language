"""Exact-source review of caller-supplied Vedic inflection hypotheses.

No inverse stem discovery, accent repair, source reannotation, normative
certification, or workflow authorization. Native/Python parity is not an
independent scholarly judgment.
"""
import json
import subprocess
import unicodedata
from copy import deepcopy
from pathlib import Path

from rc6.native_backend import REV
from rc6.review import fingerprint
from rc6.vedic_inflection82 import ALPHABET, Request, generate_nonfinite
from rc6.vedic_inflection83 import generate_prefixed

SCHEMA = 'scl.rc6.historical-token-review/1'
DOCUMENT_SCHEMA = 'scl.rc6.historical-document-review/1'
RULE = 'AL-71-SOURCE-VARIANT'
IAST = dict(zip('āīūṛṝḷḹṅñṭḍṇśṣṃḥ', 'AIUfFxXNYwqRSzMH'))
IAST.update(dict(zip(('ai','au','kh','gh','ch','jh','ṭh','ḍh','th','dh','ph','bh'),
                     'EOKGCJWQTDPB')))
IAST.update({c:c for c in 'aiueokgcjtdnpbmyrlvsh'})
FINITE = {'kind','stem','stem_kind','person','number','voice','profile','terminal_s','prefix'}
NONFINITE = {'kind','stem','construction'}

def _token_slp(text, encoding):
    if encoding == 'SLP1' and ALPHABET.fullmatch(text):
        return text
    if encoding != 'IAST' or unicodedata.normalize('NFC', text) != text:
        raise ValueError('unsupported source orthography')
    out = []
    while text:
        n = 2 if text[:2] in IAST else 1
        part = text[:n]
        if part not in IAST:
            raise ValueError('unsupported source orthography')
        out.append(IAST[part])
        text = text[n:]
    return ''.join(out)

def _boundary(c):
    return c.isspace() or c in '.,;:!?।॥()[]“”"'

def _expected(frame):
    if type(frame) is not dict:
        raise ValueError('explicit frame required')
    if frame.get('kind') == 'finite' and set(frame) == FINITE:
        result = generate_prefixed(Request(**{k:v for k,v in frame.items() if k not in ('kind','prefix')}), frame['prefix'])
    elif frame.get('kind') == 'nonfinite' and set(frame) == NONFINITE:
        result = generate_nonfinite(frame['stem'], frame['construction'])
    else:
        raise ValueError('unsupported explicit frame')
    return [dict(v, prefix_trace=result.get('prefix_trace'), historical_hypothesis=True,
                 independently_adjudicated=False) for v in result['variants']]

def _same(a, b):
    # Distinguish JSON boolean from integer and reject non-JSON evidence.
    try:
        return json.dumps(a, sort_keys=True, allow_nan=False) == json.dumps(b, sort_keys=True, allow_nan=False)
    except (TypeError, ValueError):
        return False

def _native(binary, frame, expected):
    request = dict(mode='historical_inflection', chandasi=True, frame=frame)
    result = subprocess.run([str(Path(binary).resolve(strict=True))],
                            input=json.dumps(request).encode(), capture_output=True,
                            timeout=10, check=True)
    raw = json.loads(result.stdout)
    if (type(raw) is not dict or set(raw) != {'schema','source_revision','authorized','executed','report'}
        or raw.get('schema') != 'scl.rc6.native-derivation/1' or raw.get('source_revision') != REV
        or raw.get('authorized') is not False or raw.get('executed') is not False):
        raise ValueError('unexpected native envelope')
    report = raw['report']
    if (type(report) is not dict or set(report) != {'status','variants'}
        or report['status'] != ('derived' if expected else 'no_derivation_returned')
        or not _same(report['variants'], expected)):
        raise ValueError('native historical parity mismatch')
    return deepcopy(report)

def analyze_historical_token(source, start, end, hypotheses, *, binary, encoding='IAST'):
    """Review exact token span using explicit frames; never select a reading."""
    out = dict(schema=SCHEMA, rule_id=RULE, source=source, start=start, end=end,
               encoding=encoding, status='unsupported_source', branches=[], selected_candidates=[],
               questions=[], authorized=False, executed=False, normative_authorized=False,
               independently_adjudicated=False, exhaustive=False)
    try:
        if (type(source) is not str or not 1 <= len(source) <= 4096
            or type(start) is not int or type(end) is not int or not 0 <= start < end <= len(source)
            or (start and not _boundary(source[start-1]))
            or (end < len(source) and not _boundary(source[end]))):
            raise ValueError('exact delimited Unicode token span required')
        token = source[start:end]
        slp = _token_slp(token, encoding)
        if not 1 <= len(slp) <= 128:
            raise ValueError('token length outside profile')
        out.update(token=token, token_slp1=slp)
    except (TypeError, ValueError) as e:
        return dict(out, reason=str(e))
    try:
        if type(hypotheses) is not list or not 1 <= len(hypotheses) <= 32:
            raise ValueError('one to 32 explicit frames required')
        # Validate all before calling native; never silently ignore bad frames.
        frames = [(deepcopy(f), _expected(f)) for f in hypotheses]
        ids = [fingerprint(f) for f,_ in frames]
        if len(set(ids)) != len(ids):
            raise ValueError('duplicate hypotheses')
        out['binding'] = fingerprint([SCHEMA, source, start, end, encoding, hypotheses])
        for (frame, expected), ident in zip(frames, ids):
            report = _native(binary, frame, expected)
            matched = [deepcopy(v) for v in report['variants'] if v['surface_slp1'] == slp]
            out['branches'].append(dict(id=ident, frame=frame, native_report=report, matches=matched))
    except (ValueError, TypeError, KeyError, AttributeError, OSError, subprocess.SubprocessError) as e:
        return dict(out, status='blocked', reason=str(e), branches=[])
    count = sum(len(b['matches']) for b in out['branches'])
    out['match_count'] = count
    out['status'] = 'clarification_required' if count > 1 else 'candidate_review' if count else 'no_match'
    out['questions'] = ['Supply independent source/context adjudication; no reading is selected.']
    return out

def verify_historical_token(report, source, start, end, hypotheses, *, binary, encoding='IAST'):
    """Fresh replay against independently supplied source and frames."""
    fresh = analyze_historical_token(source, start, end, hypotheses, binary=binary, encoding=encoding)
    return fresh['status'] not in ('blocked','unsupported_source') and type(report) is dict and _same(report, fresh)

def analyze_historical_document(packet, annotations, *, binary, documents=(), people=(), **context):
    """Keep base document evidence intact, but never forward its wire or authority."""
    from rc6.alankar48 import compile_document_v2
    out = dict(schema=DOCUMENT_SCHEMA, status='blocked', base_review=None, tokens=[],
               wire=None, selected_candidates=[], authorized=False, executed=False,
               execution_eligible=False, normative_authorized=False, exhaustive=False)
    try:
        if type(packet) is not dict or set(packet) != {'source','language','context'} or packet['language'] != 'sanskrit':
            raise ValueError('explicit Sanskrit document packet required')
        if type(annotations) is not list or not 1 <= len(annotations) <= 16:
            raise ValueError('one to 16 token annotations required')
        previous = 0
        total = 0
        for a in annotations:
            if (type(a) is not dict or set(a) != {'start','end','hypotheses'} or
                type(a['start']) is not int or type(a['end']) is not int or a['start'] < previous or a['end'] <= a['start']):
                raise ValueError('ordered non-overlapping annotations required')
            if type(a['hypotheses']) is not list:
                raise ValueError('explicit hypothesis list required')
            total += len(a['hypotheses'])
            if total > 64:
                raise ValueError('document hypothesis limit; no truncation')
            previous = a['end']
        r = compile_document_v2(packet, documents, people, **context)
        out['base_review'] = r
        out['source'] = packet['source']
        for a in annotations:
            out['tokens'].append(analyze_historical_token(packet['source'], a['start'], a['end'],
                a['hypotheses'], binary=binary, encoding=context.get('encoding','IAST')))
        if any(t['status'] in ('blocked','unsupported_source') for t in out['tokens']):
            return dict(out, reason='one or more token reviews blocked')
        out['status'] = 'historical_review_only'
        out['questions'] = ['Historical candidates are unselected; base document evidence is not execution authority.']
        return out
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        return dict(out, reason=str(e))

def verify_historical_document(report, packet, annotations, *, binary, documents=(), people=(), **context):
    fresh = analyze_historical_document(packet, annotations, binary=binary, documents=documents, people=people, **context)
    return fresh['status'] == 'historical_review_only' and type(report) is dict and _same(report, fresh)
