"""Additive source-bound RC4 sandhi compiler and executable entrypoint.

The legacy parser, certified rewrite/type pipeline and runtime remain byte
unchanged. This adapter verifies the correspondence of the original native
literal calls and their prelowered IR calls, then replaces only those call
nodes with results from the audited RC4 vowel engine. No source-text rewriting,
globals patching, external effects or general compiler proof are involved.
"""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

import scl

from .sandhi_rc4 import ENGINE, SandhiError, canonical, derive, digest, registry


SCHEMA = "scl.rc4.native-sandhi/1"
BUILTIN = "sandhi_pramāṇa"
MAX_SOURCE_BYTES = 65536


def _is_call(node):
    return (type(node) is tuple and len(node) == 4 and node[0] == "call"
            and node[1] == ("name", BUILTIN))


def _nodes(node, path=()):
    if isinstance(node, (list, tuple)):
        yield path, node
        for i, value in enumerate(node):
            yield from _nodes(value, path + (i,))
    elif isinstance(node, dict):
        for key in sorted(node):
            yield from _nodes(node[key], path + (key,))


def _calls(ast):
    return {path: node for path, node in _nodes(ast) if _is_call(node)}


def _analysis(node):
    args, kwargs = node[2:]
    if kwargs or len(args) != 2 or any(
        type(x) is not tuple or len(x) != 2 or x[0] != "literal" or type(x[1]) is not str
        for x in args
    ):
        raise SandhiError("RC4 sandhi_pramāṇa requires two literal IAST strings")
    return derive(args[0][1], args[1][1])


def _replace(node, replacements, path=()):
    if path in replacements:
        return replacements[path]
    if type(node) is tuple:
        return tuple(_replace(x, replacements, path + (i,)) for i, x in enumerate(node))
    if type(node) is list:
        return [_replace(x, replacements, path + (i,)) for i, x in enumerate(node)]
    if type(node) is dict:
        return {k: _replace(v, replacements, path + (k,)) for k, v in node.items()}
    return node


def _compile(source):
    if type(source) is not str or len(source.encode("utf-8")) > MAX_SOURCE_BYTES:
        raise SandhiError("RC4 sandhi source must be UTF-8 text within the 64 KiB budget")
    source_bytes = source.encode("utf-8")
    try:
        ast = scl.Parser(scl.lex(source)).program()
        for _, node in _nodes(ast):
            if type(node) is tuple and len(node) == 5 and node[0] == "function" and node[1] == BUILTIN:
                raise SandhiError("RC4 sandhi_pramāṇa cannot be redefined")
        if any(_calls(n) for n in ast if n[0] == "rule"):
            raise SandhiError("RC4 sandhi_pramāṇa cannot occur in a rewrite rule")
        legacy_ir = scl.compile_source(source, rewrite_policy="certified")
        input_calls = {}
        source_paths = {}
        index = 0
        for i, statement in enumerate(ast):
            if statement[0] == "rule":
                continue
            for within, node in _calls(statement).items():
                input_calls[(index,) + within] = node
                source_paths[(index,) + within] = (i,) + within
            index += 1
        if not input_calls:
            raise SandhiError("source has no native RC4 sandhi_pramāṇa call")
        if input_calls != _calls(legacy_ir["statements"]):
            raise SandhiError("sandhi call provenance changed during legacy compilation")

        replacements = {}
        evidence = []
        for path, node in input_calls.items():
            analysis = _analysis(node)
            lowered_node = ("literal", analysis["output"])
            replacements[path] = lowered_node
            evidence.append({
                "source_ast_path": list(source_paths[path]), "compiled_ast_path": list(path),
                "call_sha256": digest(node), "lowered_node_sha256": digest(lowered_node),
                "analysis": analysis,
            })
        lowered = _replace(legacy_ir["statements"], replacements)
        if _calls(lowered):
            raise SandhiError("unexpected unspecialized sandhi call in RC4 executable")
        scl.StaticChecker().check(lowered)

        # Preserve original and legacy-compiled bindings and hash precisely the
        # executable statements the adapter passes to the unchanged runtime.
        payload = {
            "schema": SCHEMA, "engine": ENGINE, "registry_sha256": digest(registry()),
            "source_sha256": sha256(source_bytes).hexdigest(), "source_ast_sha256": digest(ast),
            "legacy_certified_ir_sha256": digest(legacy_ir),
            "rc4_executable_statements_sha256": digest(lowered),
            "nodes": evidence,
            "assurance": "source-bound replay of finite literal sandhi, not general compiler proof",
        }
        return {"statements": lowered, "certificate": {"payload": payload, "sha256": digest(payload)}}
    except RecursionError as exc:
        raise SandhiError("RC4 sandhi source nesting exceeds the parser budget") from exc


def compile_source(source):
    return _compile(source)


def certificate(source):
    return _compile(source)["certificate"]


def verify(source, cert):
    try:
        return type(cert) is dict and canonical(certificate(source)) == canonical(cert)
    except (TypeError, ValueError, scl.SCLError, UnicodeError, OverflowError):
        return False


def run(source, output=print, max_steps=100000, *, expected_certificate=None):
    if type(max_steps) is not int or not 1 <= max_steps <= 1000000:
        raise SandhiError("execution step budget must be 1–1000000")
    compiled = _compile(source)
    if expected_certificate is not None and (
        type(expected_certificate) is not dict
        or canonical(compiled["certificate"]) != canonical(expected_certificate)
    ):
        raise SandhiError("RC4 native sandhi certificate mismatch")
    runtime = scl.Runtime(output, max_steps)
    try:
        runtime.execute(compiled["statements"])
    except scl.Returned as exc:
        raise scl.SCLError("pratyāvartaya outside function") from exc
    return runtime


def _read(path):
    # Read exact UTF-8 bytes rather than changing line endings before hashing.
    return Path(path).read_bytes().decode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="RC4 bounded native vowel-sandhi execution and replay")
    sub = parser.add_subparsers(dest="action", required=True)
    d = sub.add_parser("derive")
    d.add_argument("left")
    d.add_argument("right")
    c = sub.add_parser("certify")
    c.add_argument("source")
    v = sub.add_parser("verify")
    v.add_argument("source")
    v.add_argument("cert")
    r = sub.add_parser("run")
    r.add_argument("source")
    r.add_argument("--certificate")
    r.add_argument("--max-steps", type=int, default=100000)
    args = parser.parse_args(argv)
    try:
        if args.action == "derive":
            result = derive(args.left, args.right)
        elif args.action == "certify":
            result = certificate(_read(args.source))
        elif args.action == "verify":
            valid = verify(_read(args.source), json.loads(_read(args.cert)))
            print("VALID" if valid else "INVALID")
            return 0 if valid else 1
        else:
            requested = json.loads(_read(args.certificate)) if args.certificate else None
            if args.certificate and type(requested) is not dict:
                raise SandhiError("expected a native sandhi certificate object")
            run(_read(args.source), max_steps=args.max_steps, expected_certificate=requested)
            return 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (TypeError, ValueError, OSError, scl.SCLError, OverflowError) as exc:
        print(f"RC4 sandhi error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
