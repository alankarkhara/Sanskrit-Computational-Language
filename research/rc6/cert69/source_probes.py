"""Fresh exact native bridge probes at CERT69; observations never authorize execution."""
import argparse
import json
from rc6.native_backend import NativeBackend

CASES=[
 ('effortless_i',r'(kft (:DAtu (i\N adAdi) (upasarga aDi)) Satf)','effortless_agent',{'aDIyat'},'3.2.130',True),
 ('effortless_dhari',r'(kft (:DAtu (Df\N tudAdi) (sanAdi Ric)) Satf)','effortless_agent',{'DArayat'},'3.2.130',True),
 ('unspecified_i',r'(kft (:DAtu (i\N adAdi) (upasarga aDi)) Satf)',None,set(),'3.2.130',False),
 ('unspecified_dhari',r'(kft (:DAtu (Df\N tudAdi) (sanAdi Ric)) Satf)',None,{'DArayat'},'3.2.130',False),
 ('wrong_root_effortless','(kft (:DAtu (BU BvAdi)) Satf)','effortless_agent',set(),'3.2.130',False),
 ('shyai_prati_non_contact',r'(kft (:DAtu (SyE\N BvAdi) (upasarga prati)) kta)','shyai_non_contact',{'pratiSIna'},'8.2.47',True),
 ('shyai_prati_contact',r'(kft (:DAtu (SyE\N BvAdi) (upasarga prati)) kta)','shyai_contact',{'pratiSIta'},'8.2.47',False),
]

def run(binary):
    backend=NativeBackend(binary)
    rows=[]
    for id,expr,ctx,expected,rule,fires in CASES:
        request={'mode':'krdanta','expression':expr}
        if ctx: request['scl_context']=ctx
        r=backend.derive(request)
        paths=[{'surface':v['surface_slp1'],'rules':[h['code'] for h in v['history']]} for v in r['variants']]
        assert {p['surface'] for p in paths}==expected,(id,r)
        assert all((rule in p['rules'])==fires for p in paths),(id,r)
        assert not r['authorized'] and not r['executed'],(id,r)
        if id.startswith('shyai_prati'):
            assert all('6.1.25' in p['rules'] for p in paths),(id,r)
        if id=='shyai_prati_non_contact':
            assert all(p['rules'].index('6.1.25')<p['rules'].index('8.2.47') for p in paths),(id,r)
        if id=='wrong_root_effortless':
            assert r['status']=='unsupported_request',(id,r)
        rows.append({'id':id,'request':request,'status':r['status'],'paths':paths,'pass':True})
    query={'mode':'krdanta','expression':r'(kft (:DAtu (SyE\N BvAdi) (upasarga prati)) kta)'}
    legacy=backend.derive(query)
    rows.append({'id':'shyai_prati_unspecified_observation','request':query,'status':legacy['status'],
        'paths':[{'surface':v['surface_slp1'],'rules':[h['code'] for h in v['history']]} for v in legacy['variants']],
        'pass':None,'reason':'Unspecified legacy behavior is observed, not asserted normatively; remains open.'})
    return {'new_targeted_native_probes_passed':len(CASES),'unadjudicated_observations':1,
            'independent_approvals':0,'rows':rows}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('binary');a=p.parse_args()
    print(json.dumps(run(a.binary),indent=2))
