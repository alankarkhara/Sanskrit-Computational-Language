import unittest,json
from gate.trusted import check
from gate.certify import make,verify,GateError
from gate.schemas import validate
class GateTests(unittest.TestCase):
    def test_safe_certificate(self):
        c={'schema':'SCL-LocalProof/1','before':['binary','+',['literal',2],['literal',0]],'after':['literal',2],'type':'int','value':2,'effect':'pure-total'}
        self.assertTrue(check(c))
        c['value']=3;self.assertFalse(check(c))
    def test_unsafe_rejected(self):
        c={'schema':'SCL-LocalProof/1','before':['binary','*',['binary','/',['literal',1],['literal',0]],['literal',0]],'after':['literal',0],'type':'int','value':0,'effect':'pure-total'}
        self.assertFalse(check(c))
    def test_name_not_closed(self):
        self.assertFalse(check({'schema':'SCL-LocalProof/1','before':['name','x'],'after':['name','x'],'type':'int','value':1,'effect':'pure-total'}))
    def test_gate_roundtrip(self):
        source='darśaya(2 + 3);'
        c=make(source);self.assertTrue(verify(source,c));self.assertFalse(verify(source+' ',c))
    def test_fail_closed(self):
        with self.assertRaises(GateError):make('darśaya(1);',policy='legacy')
    def test_version_rejection(self):
        c=make('darśaya(1);');c['schema']='scl.gate/9';self.assertFalse(validate(c));self.assertFalse(verify('darśaya(1);',c))
    def test_grammar_scope(self):
        with self.assertRaises(GateError):make('darśaya(1);',requests=[{'predicate':'unknown','tokens':['rāmaḥ']}])
    def test_grammar_tamper(self):
        s='darśaya(1);';c=make(s,requests=[{'predicate':'paṭhati','tokens':['rāmaḥ','phalam']}]);self.assertTrue(verify(s,c));c['grammar_requests'][0]['tokens']=['x'];self.assertFalse(verify(s,c))
if __name__=='__main__':unittest.main()
