"""Versioned strict envelope validation (does not mutate historical IR)."""
from hashlib import sha256
import json

def encode(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')
def hexdigest(x):return sha256(encode(x)).hexdigest()
SUPPORTED={'scl.gate/1','scl.gate.grammar/1'}
def validate(record,expected_schema='scl.gate/1'):
    if type(record) is not dict or set(record)!={'schema','source_sha256','ir_sha256','policy','certificates','grammar_requests','grammar_digest'}:return False
    if record['schema']!=expected_schema or record['schema'] not in SUPPORTED:return False
    if record['policy'] not in ('certified','formal','checked'):return False
    if not all(type(record[k]) is str and len(record[k])==64 and all(c in '0123456789abcdef' for c in record[k]) for k in ('source_sha256','ir_sha256','grammar_digest')):return False
    if type(record['certificates']) is not list or type(record['grammar_requests']) is not list:return False
    return True
