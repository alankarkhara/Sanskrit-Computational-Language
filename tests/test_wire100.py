import unittest,random,string
from core080.wire100 import *
from local_agents100 import localhost_only
class WireTests(unittest.TestCase):
    def base(self):return dict(version=VERSION,session='s',sequence=0,sender='A',kind='request',payload={'text':'नमस्ते'})
    def test_roundtrip(self):self.assertEqual(decode(encode(self.base())),self.base())
    def test_replay(self):
        r=ReceiveSequence();f=self.base();self.assertTrue(r.accept(f))
        with self.assertRaises(WireError):r.accept(f)
        f['sequence']=2
        with self.assertRaises(WireError):r.accept(f)
    def test_invalid(self):
        for x in ['{"version":"1.0-rc1","version":"x"}','[]','null','NaN','{"x":NaN}','{"x":1e9999}', '{',' '*65537]:
            with self.subTest(x=x[:20]),self.assertRaises(WireError):decode(x)
    def test_bad_shapes(self):
        for key,value in [('version','9'),('sender','../x'),('sequence',True),('kind','execute'),('payload',[]),('session','')]:
            f=self.base();f[key]=value
            with self.subTest(key=key),self.assertRaises(WireError):encode(f)
    def test_fuzz_deterministic(self):
        rng=random.Random(1100)
        for _ in range(4000):
            data=''.join(chr(rng.randrange(0,0x10000)) for _ in range(rng.randrange(0,180)))
            try:decode(data)
            except WireError:pass
    def test_local_url(self):
        for url in ['https://127.0.0.1/v1/chat/completions','http://example.com/v1/chat/completions','http://127.0.0.1:1234/private','http://user:pass@localhost/v1/chat/completions']:
            with self.assertRaises(ValueError):localhost_only(url)
        self.assertEqual(localhost_only('http://127.0.0.1:1234/v1/chat/completions'),'http://127.0.0.1:1234/v1/chat/completions')
if __name__=='__main__':unittest.main()
