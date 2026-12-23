"""Taxonomy completeness, backward compatibility and documentation checks."""
import importlib.util,json,unittest
from pathlib import Path
from unittest.mock import patch
from rc6 import runtime,taxonomy
from rc5 import runtime as old_runtime

ROOT=Path(__file__).resolve().parents[1]
def module(name):
    p=ROOT/'research/rc6/cert45'/f'{name}.py'
    spec=importlib.util.spec_from_file_location(name,p)
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

class Cert45(unittest.TestCase):
    def test_partition(self):
        rows=runtime.list_alankar_rules();s=runtime.taxonomy_summary()
        self.assertEqual(s['total'],171)
        self.assertEqual(len(json.loads(taxonomy.TAXONOMY.read_text())['entries']),156)
        self.assertEqual(s['families'],dict(clause=24,sentence=31,paragraph=21,workflow=36,special=59))
        self.assertEqual(sum(s['families'].values()),len(rows))
        self.assertEqual(len({r['id'] for r in rows}),171)
        self.assertEqual(len({r['taxonomy_id'] for r in rows}),171)
        self.assertEqual(sum(bool(r['legacy_identifier']) for r in rows),128)
        self.assertFalse(s['normative_certified'])
    def test_all_aliases(self):
        old=json.loads(taxonomy.REGISTER.read_text())
        for alias,ids in old['aliases'].items():
            with self.subTest(alias=alias):
                self.assertEqual([r['id'] for r in runtime.resolve_alankar_rule(alias)],ids)
        for r in runtime.list_alankar_rules():
            self.assertEqual(runtime.resolve_alankar_rule(r['taxonomy_id']),[r])
    def test_original_fields(self):
        old=json.loads(taxonomy.REGISTER.read_text())
        for entry in old['entries']:
            r=runtime.resolve_alankar_rule(entry['id'])[0]
            self.assertEqual({k:r[k] for k in entry},entry)
    def test_family_filters(self):
        for f,n in runtime.taxonomy_summary()['families'].items():
            self.assertEqual(len(runtime.list_alankar_rules(f)),n)
        self.assertGreater(len(runtime.list_alankar_rules('paragraph',include_secondary=True)),19)
        with self.assertRaises(ValueError):runtime.list_alankar_rules('paninian')
        self.assertEqual(runtime.resolve_alankar_rule('1.4.105'),[])
        self.assertEqual(runtime.resolve_alankar_rule('not-a-rule'),[])
    def test_classical_boundary(self):
        rows=runtime.list_alankar_rules(kind='classical_linked_SCL_adapter')
        self.assertEqual(len(rows),6)
        self.assertEqual(sum(r['family']=='clause' and bool(r['paninian_links']) for r in rows),5)
        self.assertEqual(runtime.resolve_alankar_rule('AL-47-SA-NONFINITE')[0]['paninian_links'],['3.4.21'])
        self.assertEqual(len(runtime.list_alankar_rules(kind='assurance_policy')),7)
        self.assertEqual(runtime.resolve_alankar_rule('SCL-RC4-NATIVE-CONTROLLED-PANINIAN-PERSON')[0]['paninian_links'],['1.4.105','1.4.108'])
    def test_validation(self):
        with patch('rc6.taxonomy.REGISTER', ROOT/'docs/rc6/ALANKAR_TAXONOMY.json'):
            with self.assertRaises(ValueError):runtime.taxonomy_summary()
        a=runtime.resolve_alankar_rule('AL-EN-001');a[0]['family']='changed'
        self.assertEqual(runtime.resolve_alankar_rule('AL-EN-001')[0]['family'],'clause')
    def test_reproducibility(self):
        self.assertEqual(module('build_taxonomy').build(),json.loads(taxonomy.TAXONOMY.read_text()))
        self.assertEqual(module('build_file_map').generate(),(ROOT/'docs/rc6/RC6_FILE_MAP.md').read_text())
    def test_api_reference(self):
        from rc6.code_docs33 import generate
        self.assertEqual(generate(ROOT/'rc6'),(ROOT/'docs/rc6/RC6_PYTHON_CODE_REFERENCE.md').read_text())
    def test_runtime_identity(self):
        for n in old_runtime.__all__:
            self.assertIs(getattr(runtime,n),getattr(old_runtime,n))
        self.assertEqual(len(old_runtime.__all__),22)
        self.assertTrue({'compile_document','verify_document','list_alankar_rules','resolve_alankar_rule','taxonomy_summary'}<=set(runtime.__all__))
    def test_architecture_links(self):
        import re
        for f in ['README.md','RC6_RULES.md','RC6_ARCHITECTURE.md','RC6_FILE_MAP.md']:
            p=ROOT/'docs/rc6'/f
            for dest in re.findall(r'\[[^\]]+\]\(([^)]+)\)',p.read_text()):
                self.assertTrue((p.parent/dest).exists(),f'{f}: {dest}')
if __name__=='__main__':unittest.main()
