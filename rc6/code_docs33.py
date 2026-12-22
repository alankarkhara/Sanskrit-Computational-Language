"""Generate a deterministic API inventory from RC6 Python source, without imports."""
import argparse,ast
from pathlib import Path

def generate(root):
    """Emit file-level docs, internal imports and module/class/function signatures."""
    root=Path(root);out=['# RC6 Python code reference','',
        'Generated from Python AST; signatures are inventory, not a stability promise. See RC6_ARCHITECTURE for semantic contracts and evidence levels. Tests are listed separately by module.','']
    tick=chr(96)
    for f in sorted(root.glob('*.py')):
        tree=ast.parse(f.read_text(),filename=str(f));out.extend([f'## {tick}rc6/{f.name}{tick}',''])
        doc=ast.get_docstring(tree)
        if doc:out.extend([doc,''])
        imports=sorted({n.module for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module and n.module.startswith(('rc6','rc5'))})
        if imports:out.extend(['Internal dependencies: '+', '.join(tick+x+tick for x in imports),''])
        def emit(n,owner=''):
            if isinstance(n,ast.ClassDef):
                out.append(f'- Class {tick}{n.name}{tick} (line {n.lineno})')
                d=ast.get_docstring(n)
                if d:out.append('  - '+d.splitlines()[0])
                for x in n.body:
                    if isinstance(x,(ast.FunctionDef,ast.AsyncFunctionDef)):emit(x,n.name+'.')
            elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                pad='  ' if owner else ''
                sig=owner+n.name+'('+ast.unparse(n.args)+')'
                out.append(pad+f'- {tick}{sig}{tick} (line {n.lineno})')
                d=ast.get_docstring(n)
                if d:out.append(pad+'  - '+d.splitlines()[0])
        for n in tree.body:
            if isinstance(n,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):emit(n)
        out.append('')
    return '\n'.join(out)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root');p.add_argument('output');a=p.parse_args()
    Path(a.output).write_text(generate(a.root))
if __name__=='__main__':main()
