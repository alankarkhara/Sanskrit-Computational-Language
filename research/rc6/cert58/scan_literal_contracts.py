"""Conservative static screen for direct literal exact-set assertions.

Only checks three known default-context helper shapes; no macro expansion,
nonliteral arguments, arbitrary Rust evaluation, or normative adjudication.
Results are suspected contract conflicts to inspect, not correctness scores.
"""
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

LITERAL = r'"([^"\\]*)"'
KEY = r'(?:[A-Z][A-Za-z0-9_]*::[A-Za-z][A-Za-z0-9_]*|[A-Z][A-Za-z0-9_]*)'
ARRAY = r'&\[((?:\s*"[^"\\]*"\s*,?)*\s*)\]'
PATTERNS = {
    "assert_has_sandhi": (LITERAL + r'\s*,\s*' + LITERAL, 2),
    "assert_has_taddhita": (LITERAL + r'\s*,\s*(' + KEY + ')', 2),
    "assert_has_artha_taddhita": (LITERAL + r'\s*,\s*(' + KEY + r')\s*,\s*(' + KEY + ')', 3),
}
def screen(root):
    groups = defaultdict(list)
    sources = []
    for path in sorted(root.glob("kashika_*.rs")):
        raw = path.read_bytes()
        text = raw.decode()
        sources.append({"file":path.name,"sha256":hashlib.sha256(raw).hexdigest()})
        # Mask common comments without shifting positions. Restrict to unescaped literal arguments.
        code = re.sub(r'(?m)//[^\n]*', lambda m:' '*len(m[0]), text)
        code = re.sub(r'/\*.*?\*/', lambda m:''.join('\n' if c=='\n' else ' ' for c in m[0]), code, flags=re.S)
        functions = list(re.finditer(r'\bfn\s+(\w+)\s*\(', code))
        for name,(argpattern,n) in PATTERNS.items():
            pattern = r'(?<![.\w:])'+name+r'\s*\(\s*'+argpattern+r'\s*,\s*'+ARRAY+r'\s*,?\s*\)\s*;'
            for m in re.finditer(pattern,code,re.S):
                fn = next((f[1] for f in reversed(functions) if f.start()<m.start()),None)
                expected=sorted(set(v.replace(" ","") for v in re.findall(LITERAL,m[n+1])))
                args=list(m.groups()[:n])
                groups[(name,tuple(args))].append({"file":path.name,"function":fn,"line":text.count("\n",0,m.start())+1,"expected":expected})
    conflicts = [{"helper":k[0],"arguments":list(k[1]),"assertions":occ} for k,occ in sorted(groups.items()) if len({tuple(o["expected"]) for o in occ})>1]
    return {"source_files":sources,"assertions_screened":sum(map(len,groups.values())),"distinct_input_keys":len(groups),"candidate_conflicts":conflicts,"limitations":"Direct unescaped literal calls to three helpers only; lexical screening, not full Rust AST or independent grammar review."}
if __name__=="__main__":
    print(json.dumps(screen(Path(sys.argv[1])),indent=2))
