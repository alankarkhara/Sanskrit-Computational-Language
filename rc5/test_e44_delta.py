import unittest,json,itertools
from copy import deepcopy
from rc5.e44_delta import *
from rc5.e24_benchmark import KEY,PUB
from rc5.test_e46_certificate import fixture

def transition(a,b,fmt):
    old=issue(a,'s','h0',KEY);new=issue(b,'s','h1',KEY)
    wire=emit(old,new,fmt,KEY)
    return old,new,wire

class Delta(unittest.TestCase):
    def test_matrix(self):
        for p,c,a in itertools.product([None,False,True],repeat=3):
            before=fixture();after=fixture(permission=p,completed=c,objects=[dict(id='book',lemma='pustaka',version='1',approved=a)])
            for fmt in FORMATS:
                old,new,w=transition(before,after,fmt)
                self.assertEqual(receive(w,old,before,after,'s','h0','h1',PUB,fmt),new)
    def test_paths(self):
        a={'report':[{'actor':'r','newfield':1},2]};b={'report':[{'actor':'s','newfield':2},3]}
        for fmt in FORMATS[1:]:self.assertEqual(apply(a,encode_paths(changes(a,b),fmt),fmt),b)
    def test_reject(self):
        a=fixture();b=fixture(permission=None)
        for fmt in FORMATS:
            old,new,w=transition(a,b,fmt)
            for args in [(old,a,b,'other','h0','h1'),(old,a,b,'s','h0','h0'),(old,a,b,'s','h0','h2'),(old,a,a,'s','h0','h1'),(old,b,b,'s','h0','h1')]:
                with self.assertRaises(ValueError):receive(w,*args,PUB,fmt)
            for field,value in [('base','0'),('profile','bad'),('signature','bad'),('data',{}),('mode','bad')]:
                for resign in (False,True):
                    x=json.loads(w);x['transition'][field]=value
                    if resign:x['signature']=sign(KEY,x['transition'])
                    with self.assertRaises(ValueError):receive(canonical(x).encode(),old,a,b,'s','h0','h1',PUB,fmt)
    def test_noncanonical_patch(self):
        a=fixture();b=fixture(permission=None);old,new,w=transition(a,b,'native_delta');x=json.loads(w)
        self.assertEqual(x['transition']['mode'],'delta')
        x['transition']['data'].append(deepcopy(x['transition']['data'][0]));x['signature']=sign(KEY,x['transition'])
        with self.assertRaises(ValueError):receive(canonical(x).encode(),old,a,b,'s','h0','h1',PUB,'native_delta')
    def test_fallback(self):
        a=fixture(source='unrecognized prose');b=fixture(scopes=['read','share','both'],triggers=['after_success','after_request']);old,new,w=transition(a,b,'native_delta')
        self.assertEqual(receive(w,old,a,b,'s','h0','h1',PUB,'native_delta'),new)
        self.assertLessEqual(len(w),len(emit(old,new,'full',KEY))+8)
