"""Bounded laṭ kartari parasmaipada derivation, nine cells, selected bhvādi roots.
Each step is replayed by deterministic regeneration. Scholarly review remains pending.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
import hashlib, json, unicodedata

SCHEMA = 'scl.panini.verbal/0.5.9'
SOURCE = {
 '3.2.123':'https://brijs.github.io/ashtadhyayi-explorer/sutra/3.2.123/',
 '3.4.78':'https://akshara.ru/sutraani/3/4/78',
 '3.1.68':'https://brijs.github.io/ashtadhyayi-explorer/sutra/3.1.68/',
 '1.3.3':'https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.3/',
 '1.3.8':'https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.8/',
 '1.3.9':'https://brijs.github.io/ashtadhyayi-explorer/sutra/1.3.9/',
 '7.3.84':'https://brijs.github.io/ashtadhyayi-explorer/sutra/7.3.84/',
 '6.1.78':'https://brijs.github.io/ashtadhyayi-explorer/sutra/6.1.78/',
 '7.3.77':'https://brijs.github.io/ashtadhyayi-explorer/sutra/7.3.77/',
 '6.1.73':'https://brijs.github.io/ashtadhyayi-explorer/sutra/6.1.73/',
 '7.3.101':'https://brijs.github.io/ashtadhyayi-explorer/sutra/7.3.101/',
 '7.1.3':'https://sanskritdictionary.com/panini/7-1-3',
 '6.1.97':'https://www.learnsanskrit.org/vyakarana/tinanta/prakriya/',
 '6.1.84':'https://sanskritdictionary.com/panini/6-1-84',
 '6.1.72':'https://sanskritdictionary.com/panini/6-1-72',
 '8.3.15':'https://sanskritdictionary.com/panini/8-3-15',
 '8.2.66':'https://brijs.github.io/ashtadhyayi-explorer/sutra/8.2.66/',
}
ROOTS={'paṭh','likh','vad','pac','bhū','gam'}
# Underlying upadeśa ending, terminal realization before pada-sandhi.
CELLS={
 (3,'sg'):('tip','ti'), (3,'du'):('tas','tas'), (3,'pl'):('jhi','anti'),
 (2,'sg'):('sip','si'), (2,'du'):('thas','thas'), (2,'pl'):('tha','tha'),
 (1,'sg'):('mip','mi'), (1,'du'):('vas','vas'), (1,'pl'):('mas','mas'),
}
class DerivationError(ValueError): pass
@dataclass(frozen=True)
class State:
 root:str; person:int; number:str; lakara:str; voice:str; pada:str
 phase:str; root_base:str; vikaraṇa:str; ending:str; surface:str
 visibility:tuple[str,...]; applied:tuple[str,...]

# Each inherited precondition is explicit: this is a restricted, auditable model,
# not a claim to encode every traditional anuvṛtti or asiddhatva.
RULE_MODEL={
 '6.1.97':{'kind':'pararupa','inherits':['6.1.84','6.1.72'], 'requires':['non_padanta_a','following_guna_a','samhita'], 'visibility':'pre_terminal', 'exceptions':['6.1.101']},
 '7.1.3':{'kind':'pratyaya_initial_substitution','inherits':['pratyayadinam'], 'requires':['jhi_selected'], 'visibility':'affix_selection'},
 '7.3.101':{'kind':'anga_vowel_lengthening','inherits':['6.4.1','7.3.95'], 'requires':['thematic_a','first_person_m_or_v'], 'visibility':'before_terminal'},
 '8.3.15':{'kind':'visarga_at_pause','inherits':['8.2.66'], 'requires':['word_final_r','pause'], 'visibility':'terminal'},
}
PHASES=('dhātu','lakāra','tiṅ_selection','it_lopa','jhi_substitution','tiṅ_retained','vikaraṇa_upadeśa','vikaraṇa_it_lopa','guṇa','ec_ayav','gam_ch','tuk','a_lengthening','vowel_boundary','s_ru','ru_marker','pause_visarga','surface')

def validate_transition(state, phase, rule, changes):
 if phase not in PHASES: raise DerivationError('unknown derivation phase')
 if state.phase=='surface': raise DerivationError('terminal state is immutable')
 if phase=='vowel_boundary':
  if rule!='6.1.97' or (state.person,state.number)!=(3,'pl') or state.vikaraṇa!='a' or state.ending!='anti':
   raise DerivationError('6.1.97 inherited conditions do not hold')
  if changes.get('vikaraṇa')!='': raise DerivationError('6.1.97 requires para-rūpa, not dīrgha')
 if phase=='a_lengthening' and (state.person!=1 or state.vikaraṇa!='a' or not state.ending.startswith(('m','v'))):
  raise DerivationError('7.3.101 inherited conditions do not hold')
 if phase=='pause_visarga' and (not state.ending.endswith('r') or rule!='8.3.15'):
  raise DerivationError('8.3.15 not applicable outside pause-final r')
 if phase=='surface':
  if state.person==3 and state.number=='pl' and '6.1.97' not in state.applied:
   raise DerivationError('cannot linearize plural without certified boundary rule')

def derive(root='bhū',person=3,number='sg',lakara='laṭ',voice='kartari',pada='parasmaipada'):
 if type(root) is not str or unicodedata.normalize('NFC',root)!=root or root not in ROOTS:
  raise DerivationError('unsupported or non-NFC dhātu')
 if (lakara,voice,pada)!=('laṭ','kartari','parasmaipada') or (person,number) not in CELLS or type(person) is not int:
  raise DerivationError('unsupported grammatical features')
 s=State(root,person,number,lakara,voice,pada,'dhātu',root,'','','',('aṅga','śit','sārvadhātuka'),())
 steps=[]
 def step(phase,rule,description,**changes):
  nonlocal s
  validate_transition(s,phase,rule,changes)
  before=asdict(s)
  s=State(**{**before,**changes,'phase':phase,'applied':(*s.applied,rule)})
  steps.append({'rule':rule,'source':SOURCE.get(rule),'operation':description,'before':before,'after':asdict(s)})
 step('lakāra','3.2.123','limited present-time selection')
 up,ending=CELLS[(person,number)]
 step('tiṅ_selection','3.4.78','tiṅ position selected by person and number',ending=up)
 if up in ('tip','sip','mip'):
  step('it_lopa','1.3.9','p is indicatory (1.3.3); delete marker',ending=up[:-1])
 elif up=='jhi':
  step('jhi_substitution','7.1.3','jh of jhi is replaced by ant in the applicable context',ending='anti')
 else:
  step('tiṅ_retained','3.4.78','upadeśa ending has no terminal p marker in this bounded branch')
 step('vikaraṇa_upadeśa','3.1.68','śap selected for restricted class-1 root',vikaraṇa='śap')
 step('vikaraṇa_it_lopa','1.3.9','remove ś and p markers identified under 1.3.8 and 1.3.3',vikaraṇa='a')
 if root=='bhū':
  step('guṇa','7.3.84','bhū → bho with śap condition',root_base='bho')
  step('ec_ayav','6.1.78','bho → bhav before a',root_base='bhav')
 elif root=='gam':
  # 7.3.77 final m -> ch (छ्), followed by 6.1.73 tuk insertion -> cch
  step('gam_ch','7.3.77','gam → gach: m substituted with ch before śit',root_base='gach')
  step('tuk','6.1.73','gach → gacch by tuk augmentation before ch',root_base='gacch')
 # First person -ā- before m/v: 7.3.101. Its preconditions are intentionally limited to present thematic stems.
 if person==1:
  step('a_lengthening','7.3.101','thematic final a → ā before m/v-initial sārvadhātuka ending',vikaraṇa='ā')
 # 3pl a + anti -> anti, dropping thematic a; retain the ending's initial a.
 if (person,number)==(3,'pl'):
  step('vowel_boundary','6.1.97','ato guṇe: non-final thematic a plus following guṇa-vowel a yields para-rūpa (anti); inherited 6.1.84, 6.1.72; permitted pre-terminal phase',vikaraṇa='')
 # terminal -s becomes visarga in pause in dual/pl where relevant.
 e=s.ending
 if (person,number) in ((3,'du'),(2,'du'),(1,'du'),(1,'pl')):
  if not e.endswith('s'): raise AssertionError('non-s final ending')
  step('s_ru','8.2.66','bounded word-final s → ru (sasajuṣo ruḥ)',ending=e[:-1]+'ru')
  step('ru_marker','1.3.9','delete indicatory u in ru',ending=e[:-1]+'r')
  step('pause_visarga','8.3.15','word-final r → ḥ at pause',ending=e[:-1]+'ḥ')
 step('surface','LINEARIZE','assemble root-base, thematic vowel and ending',surface=s.root_base+s.vikaraṇa+s.ending)
 payload={'schema':SCHEMA,'request':{'root':root,'person':person,'number':number,'lakara':lakara,'voice':voice,'pada':pada},'result':s.surface,
 'steps':steps,'sources':SOURCE,'rule_model':RULE_MODEL,'proof_status':'bounded executable derivation; inherited conditions treated as explicit premises; external scholar review pending'}
 digest=hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
 return {'payload':payload,'sha256':digest}

def validate_certificate_trace(cert):
 """Reject missing evidence, incorrect order, unsourced operations (except final linearization)."""
 if not isinstance(cert,dict) or 'payload' not in cert: return False
 payload=cert['payload']
 if payload.get('rule_model') != RULE_MODEL or payload.get('schema') != SCHEMA: return False
 steps=payload.get('steps',[])
 for i,entry in enumerate(steps):
  rule=entry.get('rule')
  if rule not in SOURCE and rule!='LINEARIZE': return False
  if i and steps[i-1]['after']!=entry.get('before'): return False
  if i==0 and entry['before']['phase']!='dhātu': return False
  if entry['after']['phase']=='surface' and i!=len(steps)-1: return False
  if rule=='6.1.97' and not all(x in SOURCE for x in RULE_MODEL[rule]['inherits']): return False
 return True

def verify(cert):
 try:
  return isinstance(cert,dict) and set(cert)=={'payload','sha256'} and validate_certificate_trace(cert) and derive(**cert['payload']['request'])==cert
 except (KeyError,TypeError,ValueError,AttributeError):
  return False
