"""Bounded compound paragraph guards, separated into review and evaluation.

Leaf schemas and facts belong to the caller (including trusted committed
outcomes). None means unavailable information, never an observed False.
"""

MAX_GUARD_DEPTH = 8  # root has depth zero
MAX_GUARD_ARITY = 16
MAX_GUARD_NODES = 128
_OPERATORS = frozenset(("all", "any", "not"))


def _operator(node):
    if not isinstance(node, dict):
        return None
    ops = _OPERATORS.intersection(node)
    if not ops:
        return None
    if len(node) != 1:
        raise ValueError("compound guard requires exactly one operator")
    return next(iter(ops))


def _walk(raw, leaf, combine, with_path):
    remaining = MAX_GUARD_NODES

    def visit(node, path, depth):
        nonlocal remaining
        remaining -= 1
        if remaining < 0 or depth > MAX_GUARD_DEPTH:
            raise ValueError("compound guard exceeds complexity bounds")
        op = _operator(node)
        if op is None:
            return leaf(node, path) if with_path else leaf(node)
        child = node[op]
        if op == "not":
            children = [visit(child, path + ("not",), depth + 1)]
        else:
            if not isinstance(child, list) or not 1 <= len(child) <= MAX_GUARD_ARITY:
                raise ValueError("all/any guard requires a bounded nonempty list")
            # Materialize the entire list before combining; no short circuit.
            children = [visit(x, path + (op, i), depth + 1) for i, x in enumerate(child)]
        return combine(op, children)

    return visit(raw, (), 0)


def normalize_guard(raw, normalize_leaf, *, with_path=False):
    """Validate each leaf and freeze the compound tree for later evaluation.

    With `with_path=True`, leaf callbacks also receive a tuple of operator
    names and zero-based list indexes, useful for stable clarification keys.
    """
    def leaf(node, *args):
        normalized = normalize_leaf(node, *args)
        if _operator(normalized) is not None:
            raise ValueError("normalized leaf cannot introduce a compound operator")
        return normalized

    return _walk(raw, leaf,
                 lambda op, children: {op: children[0] if op == "not" else children},
                 with_path)


def evaluate_guard(normalized, evaluate_leaf, *, with_path=False):
    """Evaluate Strong Kleene logic, accepting only exact bool or None at leaves."""
    def leaf(node, *args):
        value = evaluate_leaf(node, *args)
        if value is not None and type(value) is not bool:
            raise ValueError("guard leaf must evaluate to Boolean or unknown")
        return value

    def combine(op, children):
        if op == "not":
            return None if children[0] is None else not children[0]
        dominating = op == "any"
        if any(value is dominating for value in children):
            return dominating
        return None if any(value is None for value in children) else not dominating

    return _walk(normalized, leaf, combine, with_path)
