"""Opt-in local memoization of pure computation, never of authorization.
P5.13 wire compatibility. Cache is trusted process-local state, not an imported proof.
"""
from collections import OrderedDict
from copy import deepcopy
from rc5 import e423_workflow as w

class CachedWorkflow:
    def __init__(self, capacity=128):
        if type(capacity) is not int or not 1<=capacity<=1024: raise ValueError('capacity')
        self._capacity=capacity
        self._cache=OrderedDict()
        self.evaluations=0
        self.hits=0
    def clear(self):
        self._cache.clear()
    def _body(self,b,source,a):
        # Only locally derived pure runtime outputs enter this cache.
        # Canonical program is the exact input to the pinned runtime.
        if source in self._cache:
            self.hits+=1; self._cache.move_to_end(source)
        else:
            self.evaluations+=1
            self._cache[source]=deepcopy(w.runtime.run(source))
            if len(self._cache)>self._capacity:self._cache.popitem(last=False)
        return dict(binding=b,permit_digest=w.digest(a),computation=deepcopy(self._cache[source]),executed=True,external_effects=False)
    def _prefix(self,x,p,session,head,history,controller_pub,result_pub):
        if type(history) is not list or len(history)>len(p[0]):raise ValueError('history budget')
        prior={}
        for label,item in zip(p[0],history):
            if type(item) is not dict or set(item)!={'permit','result'}:raise ValueError('history contract')
            b,source=w._binding(x,p,label,session,head,prior)
            if not w._check(item['permit'],b,controller_pub):raise ValueError('invalid prior permit')
            expected=self._body(b,source,item['permit'])
            if not w._check(item['result'],expected,result_pub):raise ValueError('invalid prior result')
            prior[label]=item['result']
        return prior
    def _next(self,x,label,session,head,history,controller_pub,result_pub):
        p=w.plan(x); prior=self._prefix(x,p,session,head,history,controller_pub,result_pub)
        if len(prior)==len(p[0]) or list(p[0])[len(prior)]!=label:raise ValueError('out of order event')
        return w._binding(x,p,label,session,head,prior)
    def permit(self,x,label,session,head,history,controller_pub,result_pub,key):
        b,_=self._next(x,label,session,head,history,controller_pub,result_pub)
        return dict(body=b,signature=w.sign(key,b))
    def execute(self,x,label,session,head,history,authorization,controller_pub,result_pub,result_key):
        b,source=self._next(x,label,session,head,history,controller_pub,result_pub)
        if not w._check(authorization,b,controller_pub):raise ValueError('invalid computation permit')
        body=self._body(b,source,authorization)
        return dict(body=body,signature=w.sign(result_key,body))
    def certify(self,x,session,head,history,controller_pub,result_pub,key):
        p=w.plan(x);prior=self._prefix(x,p,session,head,history,controller_pub,result_pub)
        if len(prior)!=len(p[0]):raise ValueError('incomplete workflow')
        body=dict(profile=w.PROFILE,session=session,head=head,input_digest=w.digest(x),history_digest=w.digest(history),results={k:v['body']['computation']['payload']['outputs'][0]['value'] for k,v in prior.items()},external_effects=False)
        return dict(body=body,signature=w.sign(key,body))
