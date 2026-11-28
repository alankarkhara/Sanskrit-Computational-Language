"""Fail-closed structured premise recognizers for 36 individually referenced sūtras.

Not a general grammar: input fields are independently provided, not inferred.
"""
from __future__ import annotations
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Mapping

REGISTRY = Path(__file__).with_name('coverage065.json')

class UnsupportedPremise(ValueError):
    pass


def coverage():
    data=json.loads(REGISTRY.read_text(encoding='utf-8'))
    rules=data['rules']
    if len(rules)!=36 or len({r['id'] for r in rules})!=36:
        raise ValueError('Rule registry count or uniqueness invalid')
    return rules


def recognize(sutra_id: str, evidence: Mapping[str,str]) -> dict:
    if not isinstance(evidence, Mapping) or not all(isinstance(k,str) and isinstance(v,str) for k,v in evidence.items()):
        raise UnsupportedPremise('Evidence must be a map of strings')
    rule=next((r for r in coverage() if r['id']==sutra_id),None)
    if rule is None: raise UnsupportedPremise(f'Unknown rule: {sutra_id}')
    key=rule['input_field']
    if key not in evidence: raise UnsupportedPremise(f'Missing required feature: {key}')
    value=evidence[key]
    ok=value in rule['allowed_values']
    return {'sutra':sutra_id,'applicable':ok,'field':key,'observed':value,
            'source':rule['source'],'coverage':rule['coverage'],
            'inference':'premise-recognition-only'}
