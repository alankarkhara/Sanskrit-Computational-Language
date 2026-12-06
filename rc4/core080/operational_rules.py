"""SCL-authored operational rules used after grammatical analysis."""
from functools import lru_cache
import json
from core080.language import compile_program, evaluate, INT_MIN, INT_MAX
from pathlib import Path


@lru_cache(maxsize=1)
def _standard_library():
    source = Path(__file__).resolve().parents[1] / "language" / "rc3_rules.scl"
    return {d[1]:d for d in compile_program(source.read_text(encoding="utf-8"))["definitions"]}


def apply_rule(name, **roles):
    """Call a typed native SCL function with role-labelled host observations."""
    library = _standard_library()
    if name not in library:
        raise ValueError("unknown SCL rule: "+name)
    definition = library[name]
    params = dict(definition[2])
    if roles.keys()!=params.keys():
        raise ValueError("incorrect rule arguments")
    for role, kind in params.items():
        value = roles[role]
        if type(value) is not {"Int":int,"Bool":bool,"String":str}[kind]:
            raise ValueError("rule argument type mismatch: "+role)
        if kind=="Int" and not INT_MIN<=value<=INT_MAX:
            raise ValueError("integer outside SCL domain")
    return evaluate(definition[4],roles,library,[10000])


def clarification_value(request, field, answers, key):
    if apply_rule("clarification_conflict", explicit=field in request, answer=key in answers):
        raise ValueError("explicit argument requires a revised request: " + field)
    if field in request:
        return request[field]
    return answers.pop(key, None)


def denial_reason(holders, grants, actor, verb, object_id, recipient):
    status=apply_rule("authorization", holding=actor in holders, grant=(actor,verb,object_id,recipient) in grants)
    return None if status=="allow" else status


def apply_custody(effect, holders, recipient):
    if not apply_rule("supported_effect", effect=effect):
        raise ValueError("unknown custody effect")
    candidates = list(holders) if recipient is None else sorted(set(holders) | {recipient})
    return [p for p in candidates if apply_rule("holder_after",effect=effect,held_before=p in holders,is_recipient=p==recipient)]


def list_rules():
    """Return the versioned RC3 registry for inspection and tooling."""
    return json.loads(Path(__file__).with_name("operational_rules.json").read_text(encoding="utf-8"))


if __name__=="__main__":
    print(json.dumps(list_rules(),indent=2,ensure_ascii=False))
