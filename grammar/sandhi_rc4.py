"""One source-attributed, conservative RC4 vowel-boundary engine.

The operands are supplied IAST orthographic tokens, not lexicon-validated
words or unrestricted Sanskrit. No implicit segmentation or identity fallback.
"""
from __future__ import annotations

from hashlib import sha256
import json
import unicodedata

from .rule_resolution_rc4 import resolve


SCHEMA = "scl.rc4.sandhi/1"
ENGINE = "rc4-vowel-boundary/1"
TEXT = "https://gretil.sub.uni-goettingen.de/gretil/1_sanskr/6_sastra/1_gram/paniniiu.htm"
_RULES = {
    "6.1.77": {"iast": "iko yaṇ aci", "operation": "yaṇ"},
    "6.1.101": {"iast": "akaḥ savarṇe dīrghaḥ", "operation": "savarṇa dīrgha"},
    "6.1.87": {"iast": "ād guṇaḥ", "operation": "guṇa"},
    "6.1.88": {"iast": "vṛddhir eci", "operation": "vṛddhi"},
}
_SUPPORTED = ("ai", "au", "a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ", "e", "o")
_QUARANTINED = ("ḷ", "ḹ")
_FAMILY = dict(zip(("a", "ā", "i", "ī", "u", "ū", "ṛ", "ṝ"), "aaiiuuṛṛ"))
_LONG = {"a": "ā", "i": "ī", "u": "ū", "ṛ": "ṝ"}
_YAN = dict(zip(("i", "ī", "u", "ū", "ṛ", "ṝ"), "yyvvrr"))
_GUNA = {"i": "e", "ī": "e", "u": "o", "ū": "o", "ṛ": "ar", "ṝ": "ar"}
_VRDDHI = {"e": "ai", "ai": "ai", "o": "au", "au": "au"}
_ALPHABET = frozenset("aāiīuūṛṝḷḹeokgṅcjñṭḍṇtdnpbmyrlvśṣshṃḥ")
_MAX_TOKEN = 256


class SandhiError(ValueError):
    """Unsupported or underspecified RC4 sandhi input."""


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf8")


def digest(value):
    return sha256(canonical(value)).hexdigest()


def registry():
    """Return a detached description of the exact executable rule tables."""
    return {
        "version": ENGINE, "text": TEXT,
        "rules": {k: dict(v) for k, v in _RULES.items()},
        "vowels": list(_SUPPORTED), "quarantine": list(_QUARANTINED),
        "family": dict(_FAMILY), "long": dict(_LONG), "yan": dict(_YAN),
        "guna": dict(_GUNA), "vrddhi": dict(_VRDDHI),
        "suppression": {"6.1.101": ["6.1.77"]},
        "require_samhita": True, "max_token_chars": _MAX_TOKEN,
        "token_alphabet": "".join(sorted(_ALPHABET)),
    }


def _token(value):
    if type(value) is not str or not 1 <= len(value) <= _MAX_TOKEN:
        raise SandhiError("supplied IAST tokens must have 1–256 characters")
    token = unicodedata.normalize("NFC", value)
    if set(token) - _ALPHABET:
        raise SandhiError("only unpunctuated lowercase IAST tokens are supported")
    return token


def resolution_model(left, right, *, samhita=True):
    """Ground actual boundary features in the finite RC4 rule model."""

    if samhita is not True:
        raise SandhiError("explicit saṃhitā operation required")
    left, right = _token(left), _token(right)
    vowels = _SUPPORTED + _QUARANTINED
    a = next((v for v in vowels if left.endswith(v)), None)
    b = next((v for v in vowels if right.startswith(v)), None)
    if a in _QUARANTINED or b in _QUARANTINED:
        raise SandhiError("lateral-vowel boundary quarantined pending source review")
    if a is None or b is None:
        raise SandhiError("outside admitted vowel-to-vowel boundary")
    same_family=a in _FAMILY and _FAMILY[a]==_FAMILY.get(b)
    facts=dict(continuous=True,ik_left=a in _YAN,same_family=same_family,
               guna_context=a in ("a","ā") and b in _GUNA,
               vrddhi_context=a in ("a","ā") and b in _VRDDHI)
    def candidate(scope, features, replacement):
        return dict(scope=scope,requires=features,value=replacement)
    model=dict(target="boundary",stage=0,
        scopes={"samhita":{"parent":None,"targets":["boundary"],"requires":{"continuous":True}},
                "same_family":{"parent":"samhita","targets":["boundary"],"requires":{"same_family":True}}},
        facts={k:dict(stage=0,value=v) for k,v in facts.items()},
        candidates={
            "6.1.77":candidate("samhita",{"ik_left":True},_YAN[a]+b if a in _YAN else None),
            "6.1.101":candidate("same_family",{},_LONG[_FAMILY[a]] if same_family else None),
            "6.1.87":candidate("samhita",{"guna_context":True},_GUNA.get(b)),
            "6.1.88":candidate("samhita",{"vrddhi_context":True},_VRDDHI.get(b)),
        },
        exceptions={"homogeneous_overlap":{"by":"6.1.101","suppresses":"6.1.77",
                   "reason":"RC4 same-family contraction replaces the competing local yaṇ proposal"}})
    return left,right,a,b,model


def derive(left,right,*,samhita=True):
    """Resolve one external vowel boundary using grounded rule premises."""
    left,right,a,b,model=resolution_model(left,right,samhita=samhita)
    trace=resolve(model)
    if trace["status"]!="selected" or len(trace["selected"]["sources"])!=1:
        raise SandhiError("no unique supported RC4 rule applies")
    chosen=trace["selected"]["sources"][0]
    candidates=[dict(rule=k,replacement=model["candidates"][k]["value"]) for k in model["candidates"]
                if trace["decisions"][k]["decision"] in {"survives","suppressed"}]
    suppressed=[dict(rule=k,by=s["candidate"]) for k in model["candidates"]
                for s in trace["decisions"][k].get("suppressed_by",[])]
    return {
        "schema": SCHEMA, "engine": ENGINE, "registry_sha256": digest(registry()),
        "input": {"left": left, "right": right}, "boundary": [a, b],
        "context": {"saṃhitā": True, "reference": "6.1.72"},
        "applicable": candidates, "suppressed": suppressed, "rule": chosen,
        "rule_resolution":trace,
        "output": left[:-len(a)] + trace["selected"]["value"] + right[len(b):],
        "scope": "single explicit IAST vowel boundary; local overlap policy",
    }
