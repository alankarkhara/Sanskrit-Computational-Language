"""CERT26 typed semantic derivation.

Rules operate on declared lexical/event premises, not on supplied rule IDs or
guessed senses. These are bounded SCL clause-grammar derivations, NOT native
Rust prakriya traces. Unknown premises cannot be treated as negative ones.
"""
from dataclasses import dataclass
from typing import Mapping
from rc6.review import fingerprint

@dataclass(frozen=True)
class Rule:
    rid: str
    domain: str
    requires: tuple
    results: tuple
    overrides: tuple = ()
    @property
    def source(self):
        return 'https://sanskritdocuments.org/learning_tools/ashtadhyayi/vyakhya/'+self.rid[0]+'/'+self.rid+'.htm'

RULES = []
def rule(rid, domain, results, overrides=(), **conditions):
    RULES.append(Rule(rid, domain, tuple(conditions.items()), tuple(results.split('|')), tuple(overrides)))
def k(n,role,overrides=(),**c):rule('1.4.'+str(n),'karaka',role,overrides,**c)
def p(n,**c):rule('1.4.'+str(n),'particle','karmapravacaniya',**c)
def v(n,cases,overrides=(),**c):rule('2.3.'+str(n),'case',cases,overrides,**c)
# A participant must relate to an event; 1.4.23 is applied as a scope gate
# (not credited here as a surface derivation).
k(24,'apadana',relation='separation_source',fixed_reference=True)
k(25,'apadana',relation='fear_source',event=('fear','protect_from_danger'))
k(26,'apadana',relation='unbearable',root='ji',prefix='parA',event='be_weary')
k(27,'apadana',relation='desired_object_prevented',event='prevent')
k(28,'apadana',relation='avoided_observer',event='conceal')
k(29,'apadana',relation='teacher',event='formal_learning')
k(30,'apadana',relation='material_origin',root='jan',event='birth')
k(31,'apadana',relation='origin',root='BU',event='arise')
k(32,'sampradana',relation='intended_recipient',event='transfer')
k(33,'sampradana',relation='pleased_experiencer',event='please')
k(34,'sampradana',relation='intended_informee',root=('SlAG','hnu','sTA','Sap'))
k(35,'sampradana',relation='creditor',root='Df',event='owe')
k(36,'sampradana',relation='desired_object',root='spfha')
k(37,'sampradana',relation='anger_target',event=('anger','malice','envy','detraction'))
k(38,'karman',('1.4.37',),relation='anger_target',root=('kruD','druh'),prefixed=True)
k(39,'sampradana',relation='fortune_subject',root=('rAD','Ikz'),event='ask_fortune')
k(40,'sampradana',relation='prior_agent',root='Sru',prefix=('prati','A'),event='promise')
k(41,'sampradana',relation='prior_agent',root='gF',prefix=('anu','prati'),event='encourage')
k(42,'karana',relation='principal_means')
k(43,'karana|karman',('1.4.42',),relation='principal_means',root='div',event='play')
k(44,'karana|sampradana',('1.4.42',),relation='principal_means',root='krI',prefix='pari',event='hire')
k(45,'adhikarana',relation='substrate')
k(46,'karman',('1.4.45',),relation='substrate',root=('SIN','sTA','As'),prefix='aDi')
k(47,'karman',('1.4.45',),relation='substrate',root='viS',prefix='aBini')
k(48,'karman',('1.4.45',),relation='substrate',root='vas',prefix=('upa','anu','aDi','A'))
k(49,'karman',relation='intended_patient')
k(50,'karman',relation='unintended_patient',similarly_affected=True)
k(51,'karman',relation='secondary_patient',other_role_expressed=False)
k(52,'karman',relation='causee',causative=True,base_class=('motion','cognition','ingestion','speech_object','intransitive'))
k(53,'karta|karman',relation='causee',causative=True,root=('hf','kf'),base_class='other_transitive')
# The non-karman alternative is karta (agent of the caused action).
k(54,'karta',relation='independent_agent')
k(55,'karta',relation='causer',causative=True)
# Independent particles: verb-prefix readings must be excluded explicitly.
p(84,particle='anu',sense='sign')
p(85,particle='anu',sense='instrumental_relation')
p(86,particle='anu',sense='inferior')
p(87,particle='upa',sense=('inferior','superior'))
p(88,particle=('apa','pari'),sense='exclusion')
p(89,particle='A',sense='limit')
p(90,particle=('prati','pari','anu'),sense=('sign','description','share','distributive'))
p(91,particle='aBi',sense=('sign','description','distributive'))
p(92,particle='prati',sense=('substitute','exchange'))
p(93,particle=('aDi','pari'),sense='expletive')
p(94,particle='su',sense='respect')
p(95,particle='ati',sense=('respect','excess'))
p(96,particle='api',sense=('ellipsis','possibility','permission','censure','addition'))
p(97,particle='aDi',sense='lordship')
rule('1.4.98','particle','karmapravacaniya|gati',particle='aDi',root='kf',sense='make')
# Lexical and syntactic case licensing. Ordinary role conditions and special
# semantic constructions are not inferred from the observed case.
v(2,'Dvitiya',relation='verbal_role',role='karman')
v(3,'Dvitiya|Trtiya',('2.3.2',),relation='verbal_role',role='karman',root='hu',register='vedic')
v(4,'Dvitiya',relation='governed',governor=('antarA','antareRa'))
v(5,'Dvitiya',relation='extent',measure=('time','distance'),continuous=True)
v(6,'Trtiya',('2.3.5',),relation='extent',measure=('time','distance'),continuous=True,completion=True)
v(7,'Saptami|Panchami',relation='interval',measure=('time','distance'),between_events=True)
v(8,'Dvitiya',relation='particle_government',particle_class='karmapravacaniya')
v(9,'Saptami',('2.3.8',),relation='particle_government',particle_class='karmapravacaniya',particle='upa',sense='superior')
v(9,'Saptami',('2.3.8',),relation='particle_government',particle_class='karmapravacaniya',particle='aDi',sense='lordship')
v(10,'Panchami',('2.3.8',),relation='particle_government',particle_class='karmapravacaniya',particle=('apa','A','pari'),sense=('exclusion','limit'))
v(11,'Panchami',('2.3.8',),relation='particle_government',particle_class='karmapravacaniya',particle='prati',sense=('substitute','exchange'))
v(12,'Dvitiya|Caturthi',('2.3.2',),relation='verbal_role',role='karman',event='physical_motion',route=False)
v(13,'Caturthi',relation='verbal_role',role='sampradana')
v(14,'Caturthi',relation='omitted_purpose_object',purpose_infinitive_omitted=True)
v(15,'Caturthi',relation='purpose_action_noun',infinitival_meaning=True)
v(16,'Caturthi',relation='governed',governor=('namas','svasti','svAhA','svaDA','alam','vazaw'))
v(17,'Dvitiya|Caturthi',('2.3.2',),relation='verbal_role',role='karman',root='man',contempt=True,animate=False)
v(18,'Trtiya',relation='verbal_role',role=('karta','karana'))
v(19,'Trtiya',relation='accompaniment',governor='saha',principal=False)
v(20,'Trtiya',relation='impairment_limb',limb_defective=True)
v(21,'Trtiya',relation='state_indicator',indicates_state=True)
v(22,'Dvitiya|Trtiya',('2.3.2',),relation='verbal_role',role='karman',root='jYA',prefix='sam')
v(23,'Trtiya',relation='cause')
v(24,'Panchami',('2.3.23',),relation='cause',debt=True,agent=False)
v(25,'Trtiya|Panchami',('2.3.23',),relation='cause',quality=True,gender=('Pum','Napumsaka'))
v(26,'Sasthi',('2.3.23',),relation='cause',governor='hetu',pronoun=False)
v(27,'Sasthi|Trtiya',('2.3.23','2.3.26'),relation='cause',governor='hetu',pronoun=True)
v(28,'Panchami',relation='verbal_role',role='apadana')
v(29,'Panchami',relation='governed',governor=('anya','ArAt','itara','fte','pUrva','dakziRa','uttara','paScima'))
v(30,'Sasthi',relation='directional_government',governor_suffix='atasuc')
v(31,'Sasthi|Dvitiya',relation='directional_government',governor_suffix='enap')
v(32,'Dvitiya|Trtiya|Panchami',relation='governed',governor=('pfTak','vinA','nAnA'))
v(33,'Trtiya|Panchami',('2.3.18',),relation='verbal_role',role='karana',lemma=('stoka','alpa','kfcCra','katipaya'),material=False)
v(34,'Panchami|Sasthi',relation='distance_reference',governor=('dUra','antika'))
v(35,'Dvitiya|Trtiya|Panchami',relation='distance_expression',lemma=('dUra','antika'))
v(36,'Saptami',relation='distance_expression',lemma=('dUra','antika'))
v(36,'Saptami',relation='verbal_role',role='adhikarana')
v(37,'Saptami',relation='absolute_time',another_event=True)
v(38,'Saptami|Sasthi',('2.3.37',),relation='absolute_time',another_event=True,disregard=True)
v(39,'Sasthi|Saptami',relation='governed',governor=('svAmin','ISvara','aDipati','dAyAda','sAkzin','pratiBU','prasUta'))
v(40,'Sasthi|Saptami',relation='governed',governor=('Ayukta','kuSala'),dedicated=True)
v(41,'Sasthi|Saptami',relation='selection',member_of_class=True)
v(42,'Panchami',relation='selection',member_of_class=False,separate=True)
v(43,'Saptami',relation='governed',governor=('sADu','nipuRa'),respect=True,prati_present=False)
v(44,'Trtiya|Saptami',relation='governed',governor=('prasita','utsuka'))
v(45,'Trtiya|Saptami',relation='asterism_time',affix_elision='lup')
v(46,'Prathama',relation='nominal_only')
v(47,'Sambodhana',relation='address')
v(51,'Sasthi',('2.3.18',),relation='verbal_role',role='karana',root='jYA',event='non_cognition')
v(52,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',event=('remember','pity','rule_over'))
v(53,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',root='kf',event='improve')
v(54,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',event='afflict',abstract_agent=True,root='ruj')
v(55,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',root='nAT',event='bless')
v(56,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',root=('jAs','nAw','krAT','piz'),event='injure')
v(57,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',root=('vyavahf','paR'),event='stake')
v(58,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',root='div',event='stake')
v(59,'Sasthi|Dvitiya',('2.3.58','2.3.2'),relation='verbal_role',role='karman',root='div',event='stake',prefixed=True)
v(60,'Dvitiya',('2.3.58','2.3.59'),relation='verbal_role',role='karman',root='div',event='stake',register='brahmana')
v(61,'Sasthi',('2.3.2',),relation='verbal_role',role='karman',governor=('prezya','brUhi'),offering=True,deity_recipient=True)
# 2.3.62 bahulam requires source-attested Vedic context, left open.
v(63,'Sasthi|Trtiya',('2.3.18',),relation='verbal_role',role='karana',root='yaj',register='vedic')
v(64,'Sasthi',('2.3.36',),relation='verbal_role',role='adhikarana',measure='time',frequency_affix='kftvasuc')
v(65,'Sasthi',relation='krt_dependent',role=('karta','karman'),ordinary_krt=True)
v(66,'Sasthi',('2.3.65',),relation='krt_dependent',role='karman',both_agent_object=True,ordinary_krt=True)
# Agent branch of the same rule: no genitive; use ordinary instrumental.
v(66,'Trtiya',('2.3.65',),relation='krt_dependent',role='karta',both_agent_object=True,ordinary_krt=True)
v(67,'Sasthi',relation='krt_dependent',affix='kta',present_sense=True,role=('karta','karman'))
v(68,'Sasthi',relation='krt_dependent',affix='kta',locative_participle=True,role='karta')
# 69/70 are explicit prohibitions; count separately only when a test proves
# exclusion (do not label them positive). 
v(71,'Trtiya|Sasthi',relation='krt_dependent',role='karta',krtya=True)
v(72,'Trtiya|Sasthi',relation='comparison',governor=('tulya','sadfSa','sama'))
v(73,'Caturthi|Sasthi',relation='blessing',governor=('Ayuzya','madra','Badra','kuSala','suKa','arTa','hita'))

def _match(r,f):
    unknown=[]
    for key,expected in r.requires:
        value=f.get(key)
        if value is None:unknown.append(key)
        elif not (value in expected if isinstance(expected,tuple) else type(value)==type(expected) and value==expected):return None
    return unknown

def derive(domain, facts):
    if domain not in ('karaka','particle','case') or not isinstance(facts,Mapping):
        raise ValueError('invalid typed grammatical request')
    fields={key:type(expected[0] if isinstance(expected,tuple) else expected) for r in RULES if r.domain==domain for key,expected in r.requires}
    fields.update({'event_relation':bool} if domain=='karaka' else {'verb_prefix':bool} if domain=='particle' else {'expressed':bool})
    if set(facts)-set(fields) or any(x is not None and type(x) is not fields[k] for k,x in facts.items()):
        raise ValueError('closed typed premises required')
    if domain in ('karaka','case') and not isinstance(facts.get('relation'),str):
        return _result(domain,facts,'needs_evidence',(),(),('relation',))
    if domain=='karaka' and facts.get('event_relation') is not True:
        return _result(domain,facts,'needs_evidence' if facts.get('event_relation') is None else 'unsupported',(),(),('event_relation',))
    if domain=='particle' and facts.get('verb_prefix') is not False:
        return _result(domain,facts,'needs_evidence' if facts.get('verb_prefix') is None else 'unsupported',(),(),('verb_prefix',))
    if domain=='case' and facts.get('relation') not in ('nominal_only','address'):
        if facts.get('expressed') is not False:
            return _result(domain,facts,'needs_evidence' if facts.get('expressed') is None else 'unsupported',(),(),('expressed',))
        if facts.get('relation')=='krt_dependent' and facts.get('ordinary_krt') is True and facts.get('affix') in ('kta','ktavatu','Satf','SAnac','tfn','Kal','u','uka','lyap','ktvA','tumun'):
            return _result(domain,facts,'unsupported',(),(),('inconsistent_krt_classification',))
    possible=[]; definite=[]
    for r in RULES:
        if r.domain!=domain:continue
        m=_match(r,facts)
        if m is None:continue
        if m:possible.append((r,m))
        else:definite.append(r)
    suppress={q for r in definite for q in r.overrides}
    selected=[r for r in definite if r.rid not in suppress]
    # An unestablished exception may add or remove an alternative. Do not
    # assert even a seemingly unique case/role if a relevant guard is missing.
    pending=[(r,m) for r,m in possible if r.rid not in suppress and (not selected or set(r.results)!=set(x for s in selected for x in s.results))]
    if pending:return _result(domain,facts,'needs_evidence',(),selected,tuple(sorted({k for _,m in pending for k in m})))
    vals=tuple(sorted({val for r in selected for val in r.results}))
    return _result(domain,facts,'licensed' if len(vals)==1 else 'ambiguous' if vals else 'unsupported',vals,selected,())

def _result(domain,facts,status,values,rules,missing):
    result=dict(schema='scl.rc6.typed-grammar/1',domain=domain,status=status,premises=dict(facts),
                values=list(values),missing=list(missing),trace=[dict(rule_id=r.rid,conditions=dict(r.requires),result=list(r.results),overrides=list(r.overrides),source=r.source) for r in rules] if values else [],
                authorized=False,executed=False)
    if values and any(r.rid=='1.4.55' for r in rules): result['additional_designations']=['hetu']
    result['digest']=fingerprint(result)
    return result

def role_to_cases(facts,case_context):
    """Composition: derive roles, then cases for every role, never collapse
    alternatives and never implicitly turn a semantic annotation into authority."""
    roles=derive('karaka',facts)
    branches=[]
    for role in roles['values']:
        branches.append(dict(role=role,case=derive('case',dict(case_context,relation='verbal_role',role=role))))
    return dict(roles=roles,branches=branches,authorized=False,executed=False)
