import unittest,tempfile,hashlib,json
from pathlib import Path
from rc5.e3_runner import run
from rc5.test_e3_independent import fixtures,settings,EX
from rc5.e3_independent import freeze,blind
from rc5.score import ARMS
class RunnerTests(unittest.TestCase):
    def setup_fixture(self,root):
        # Artificial process fixtures, not actual models or independent cases.
        p=root/'adapter.py';p.write_text('import json,sys\nr=json.load(sys.stdin)\nassert "author_confirmed_intent" not in r and "clarification_answers" not in r\nassert r["execution_allowed"] is False\nprint(json.dumps(dict(kind="final",authorized=False,executed=False,semantic_output={"fixture":True},usage={"prompt_tokens":3,"completion_tokens":2,"total_tokens":5})))\n')
        v=root/'validator.py';v.write_text('import json,sys\nr=json.load(sys.stdin)\nassert "arm" not in r and "author_confirmed_intent" not in r\nprint(json.dumps(dict(accepted=True,reason="fixture",authorized=False,executed=False)))\n')
        h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();s=settings();s['validator_sha256']=h(v);s['adapter_sha256']={a:h(p) for a in ARMS};s['compute_budget']={'max_total_tokens':10,'timeout_seconds':5};pilot=freeze(fixtures(),s,'pilot',development_groups=EX);m=freeze(fixtures('h',3),s,'heldout',pilot,EX);return m,{'adapters':{a:str(p) for a in ARMS},'validator':str(v)}
    def test_runner_fixture(self):
        with tempfile.TemporaryDirectory() as t:
            m,p=self.setup_fixture(Path(t));r=run(m,p,trusted_sandbox_confirmed=True);self.assertEqual(len(r),12);self.assertTrue(all(x['error'] is None and x['model_tokens']==5 and x['validator_result']['accepted'] for x in r));b,k=blind(m,r);self.assertTrue(all(x['common_validator']['accepted'] for x in b['packets']))
    def test_runner_rejects_unpinned(self):
        with tempfile.TemporaryDirectory() as t:
            m,p=self.setup_fixture(Path(t));Path(p['validator']).write_text('pass')
            with self.assertRaises(ValueError):run(m,p,trusted_sandbox_confirmed=True)
    def test_requires_sandbox(self):
        with tempfile.TemporaryDirectory() as t:
            m,p=self.setup_fixture(Path(t))
            with self.assertRaises(ValueError):run(m,p)
