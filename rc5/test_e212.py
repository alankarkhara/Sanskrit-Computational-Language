import unittest
from copy import deepcopy
from rc5.e26_pipeline import manifest,compute_body,seal
from rc5.e211_wire import FORMATS
from rc5.e212_wire import *
from rc5.e212_wire import _source,_recipe_matches
class E212Tests(unittest.TestCase):
    def setUp(self):self.e=next(e for e in manifest() if e['case']['id']=='E26-N001');self.b=compute_body(self.e);self.r=seal(self.b);self.s=_source(self.e)
    def test_ambiguous_complete(self):
        self.assertEqual(len(self.b['analysis']['candidates']),2)
        for f in FORMATS:
            w=encode_record(self.r,f,self.s);self.assertEqual(verify_wire(w,f,self.e),self.b)
            if f!='named_json':self.assertEqual(strict_json(w)['record']['body']['analysis']['candidates'],{'source_recipe':self.s})
    def test_confirmed_subset_not_recipe(self):
        r=deepcopy(self.r);r['body']['analysis']['candidates']=r['body']['analysis']['candidates'][:1]
        self.assertFalse(_recipe_matches(r,self.s))
        w=encode_record(seal(r['body']),'native',self.s);self.assertIsInstance(strict_json(w)['record']['body']['analysis']['candidates'],list)
        with self.assertRaises(ValueError):verify_wire(w,'native',self.e)
    def test_changed_source(self):
        w=encode_record(self.r,'native',self.s)
        with self.assertRaises(ValueError):decode_record(w,'native',self.b,'rāmaḥ pustakam paṭhati')
    def test_tampered_recipe(self):
        w=strict_json(encode_record(self.r,'native',self.s));w['record']['body']['analysis']['candidates']['source_recipe']='rāmaḥ pustakam paṭhati'
        with self.assertRaises(ValueError):verify_wire(canonical(w),'native',self.e)
    def test_no_recipe_if_unsupported(self):self.assertFalse(_recipe_matches(self.r,'unrecognizable'))
