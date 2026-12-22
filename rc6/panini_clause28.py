"""CERT28: contextual nonfinite morphology and linked-predicate grammar.

Declared linguistic facts only, not an automatic semantic recognizer. The
licenses are intermediate, not execution authority or full morphology.
SLP1 lexical labels, integer cases, explicit booleans; no rule-id selector.
"""
from rc6.panini_primitives import result
from rc6.review import fingerprint

# Fields not needed for a rule are permitted to be absent. Unknown needed
# facts never match. Each license reports its own conditions.
def _matches(f, conditions):
    return all(k in f and f[k] is not None and
               (any(type(f[k]) is type(v) and f[k]==v for v in val)
                if isinstance(val,tuple) else type(f[k]) is type(val) and f[k]==val)
               for k,val in conditions.items())

def _licenses(op, f, table):
    branches=[]
    for rid,conditions,output in table:
        if _matches(f,conditions):
            branches.append(dict(rule_id=rid,license=output))
    report=result(op,f,branches or None,[b['rule_id'] for b in branches])
    report['exhaustive']=False
    report['pending']=[rid for rid,conditions,_ in table if any(k not in f or f[k] is None for k in conditions) and _matches(f,{k:v for k,v in conditions.items() if k in f and f[k] is not None})]
    report.pop('digest');report['digest']=fingerprint(report)
    return report

def _r(n, values, **facts):return ('3.4.'+str(n),facts,values)
def _n(n,**facts):return _r(n,{'affixes':['Ramul']},**facts)
def _obj(n,**facts):return _n(n,role='karman',**facts)
def _instr(n,**facts):return _n(n,role='karana',**facts)
def _agent(n,**facts):return _n(n,role='karta',**facts)
# Particular contexts, affix alternatives are licenses (not exclusive).
CONTEXT=[
_r(8,{'lakara':['lew']},vedic=True,relation=('agreement','fear')),
_r(9,{'affixes':['se','sen','ase','asen','kse','kasen','aDyE','aDyEn','kaDyE','kaDyEn','SaDyE','SaDyEn','tavE','taveN','taven']},vedic=True,relation='infinitival'),
_r(13,{'affixes':['tosun','kasun']},vedic=True,relation='infinitival',governor='ISvara'),
_r(16,{'affixes':['tosun']},vedic=True,relation='event_marks_time',root=('sTA','i','kf','vad','car','hu','tam','jan')),
_r(18,{'affixes':['ktvA']},relation='prohibition',particle=('alam','Kalu'),school='eastern'),
_r(19,{'affixes':['ktvA']},relation='exchange',root='mA',school='northern'),
_r(20,{'affixes':['ktvA']},relation='earlier_later',particle=('para','avara')),
_r(24,{'affixes':['ktvA','Ramul'],'ordinary_alternative':True},same_agent=True,earlier=True,particle=('agre','praTama','pUrva')),
_r(25,{'affixes':['KamuY']},same_agent=True,earlier=True,root='kf',role='karman',relation='insult'),
_n(26,same_agent=True,earlier=True,root='kf',governor='svAdu'),
_n(27,root='kf',particle=('anyaTA','evam','kaTam','itTam'),redundant_kr=True),
_n(28,root='kf',particle=('yaTA','taTA'),relation='irritated_reply',redundant_kr=True),
_obj(29,root=('dfS','vid'),relation='totality'),
_obj(30,root=('vind','jIv'),governor='yAvat'),
_obj(31,root='pUr',governor=('carman','udara')),
_r(32,{'affixes':['Ramul'],'u_elision':['apply','omit']},root='pUr',role='karman',relation='rain_measure'),
_obj(33,root='knop',governor='cela',relation='rain_measure'),
_obj(34,root='kaz',governor=('nimUla','samUla')),
_obj(35,root='piz',governor=('Suzka','cUrRa','rUkza')),
_obj(36,root='han',governor='samUla'),_obj(36,root='kf',governor='akfta'),_obj(36,root='grah',governor='jIva'),
_instr(37,root='han'),
_instr(38,root='piz',relation='moistening'),
_instr(39,root=('vart','grah'),governor='hasta'),
_instr(40,root='puz',relation='own_property'),
_n(41,root='banD',role='adhikarana'),
_n(42,root='banD',relation='proper_name'),
_agent(43,root='naS',governor='jIva'),_agent(43,root='vah',governor='puruza'),
_agent(44,root=('Suz','pUr'),governor='UrDva'),
_n(45,role=('karta','karman'),relation='comparison_standard'),
_n(47,root='daMS',prefix='upa',case=3),
_n(48,case=3,root_class='injury',same_object=True),
_n(49,case=(3,7),root=('pIq','ruD','kfz'),prefix='upa'),
_n(50,case=(3,7),relation='close_contact'),
_n(51,case=(3,7),relation='measure'),
_n(52,role='apadana',relation='haste'),
_n(53,case=2,relation='haste'),
_n(54,case=2,governor_class='own_body_part',nonvital=True),
_n(55,case=2,governor_class='own_body_part',relation='affected_part'),
_n(56,case=2,root=('viS','pat','pad','skand'),relation=('pervasion','repeated_resort')),
_n(57,case=2,root=('as','tfz'),governor_class='time',relation='interval_between_actions'),
_n(58,case=2,root='diS',prefix='A',governor='nAman'),
_n(58,case=2,root='grah',prefix='A',governor='nAman'),
_r(59,{'affixes':['ktvA','Ramul']},root='kf',governor_class='indeclinable',relation='unwanted_report'),
_r(60,{'affixes':['ktvA','Ramul']},root='kf',governor='tiryak',relation='completion'),
_r(61,{'affixes':['ktvA','Ramul']},root=('kf','BU'),governor_class='own_body_part',governor_affix='tas'),
_r(62,{'affixes':['ktvA','Ramul']},root=('kf','BU'),governor_affix=('nA','DA'),relation='change_of_state'),
_r(63,{'affixes':['ktvA','Ramul']},root='BU',governor='tUznIm'),
_r(64,{'affixes':['ktvA','Ramul']},root='BU',governor='anvak',relation='conformity'),
_r(65,{'affixes':['tumun']},relation='complement',governor_sense=('able','dare','know','tire','strive','begin','obtain','set_out','endure','fit','exist')),
_r(66,{'affixes':['tumun']},relation='complement',governor_sense='sufficiency')]
# Correct spelling of the primary suffix in SLP1 is Ramul.
def contextual_affixes(**facts):
    return _licenses('linked_affix',facts,CONTEXT)

def linked_predicate(**f):
    a=f.copy();out=[]
    def add(n,value):out.append(dict(rule_id='3.4.'+str(n),license=value))
    if f.get('linked_verbs') is True:
        if f.get('relation') in ('repeated_action','intense_action'):
            add(1,{'time_override':True});add(2,{'lakara':'low','endings':['hi','sva'],'ta_dhvam_optional':True})
            if f.get('root'):add(4,{'following_root':f['root'],'ordinary_inflection':True})
        elif f.get('relation')=='coordinated_actions':
            add(1,{'time_override':True});add(3,{'lakara':['low','ordinary']});add(5,{'following_root_class':'general_action'})
        elif f.get('vedic') is True and f.get('relation')=='time_expression':
            add(6,{'lakara':['luN','laN','liw'],'time_not_determined_by_lakara':True})
    if f.get('relation')=='earlier_action' and f.get('same_agent') is True and f.get('earlier') is True and f.get('particle')=='yad' and f.get('sentence_complete') is True and f.get('repetition') is True:
        add(23,{'exclude':['ktvA','Ramul'],'only_this_construction':True})
    if f.get('construction')=='Ramul' and f.get('root'):
        # Validate the underlying license, never trust a supplied ID alone.
        sub=contextual_affixes(**f)
        if any(t['rule_id'] in {'3.4.'+str(n) for n in range(34,46)} for t in sub['trace']):
            add(46,{'following_root':f['root'],'ordinary_inflection':True})
    return result('linked_predicate',a,out or None,[x['rule_id'] for x in out])

def suffix_roles(*,affix,root=None,transitive=None,motion=None,beginning=None,root_sense=None,word=None,other_role_rule=None):
    a=locals().copy();roles=set();ids=[]
    if type(transitive) is not bool:return result('suffix_roles',a,None,[])
    def add(n,*rr):ids.append('3.4.'+str(n));roles.update(rr)
    if affix=='lakara':add(69,'karta','karman' if transitive else 'bhava')
    elif affix in ('krtya','kta','Kalartha'):
        add(70,'karman' if transitive else 'bhava')
        if affix=='kta':
            if beginning is True:add(71,'karta')
            if motion is True or transitive is False or root in ('Sliz','SI','sTA','As','vas','jan','ruh','jF'):add(72,'karta')
            if root_sense in ('stay','motion','eat'):add(76,'adhikarana')
        if word in ('Bavya','geya','pravacanIya','upasTAnIya','janya','AplAvya','ApAtya'):add(68,'karta')
    elif affix=='krt' and other_role_rule is False:add(67,'karta')
    elif affix=='lexical_krt':
        if word in ('dASa','goGna'):add(73,'sampradana')
        if word=='BIma':add(74,'apadana')
    return result('suffix_roles',a,sorted(roles) if roles else None,ids)
