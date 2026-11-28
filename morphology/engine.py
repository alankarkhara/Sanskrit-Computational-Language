"""SCL 0.5-alpha: finite, traceable IAST nominal inflection engine.

Supports explicitly listed regular paradigms, not full Pāṇinian morphology.
Always returns all analyses; never chooses a semantic kāraka from case alone.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from collections import defaultdict
import unicodedata

CASES = ('prathamā','dvitīyā','tṛtīyā','caturthī','pañcamī','ṣaṣṭhī','saptamī','sambodhana')
NUMBERS = ('ekavacana','dvivacana','bahuvacana')
# Endings are expressed as suffixes replacing the nominative dictionary stem-final vowel.
# Empty suffix means the bare stem. These are deliberately finite paradigm tables.
ENDINGS = {
  'a_m': (
   ('aḥ','au','āḥ'),('am','au','ān'),('ena','ābhyām','aiḥ'),
   ('āya','ābhyām','ebhyaḥ'),('āt','ābhyām','ebhyaḥ'),
   ('asya','ayoḥ','ānām'),('e','ayoḥ','eṣu'),('a','au','āḥ')),
  'a_n': (
   ('am','e','āni'),('am','e','āni'),('ena','ābhyām','aiḥ'),
   ('āya','ābhyām','ebhyaḥ'),('āt','ābhyām','ebhyaḥ'),
   ('asya','ayoḥ','ānām'),('e','ayoḥ','eṣu'),('am','e','āni')),
  'ā_f': (
   ('ā','e','āḥ'),('ām','e','āḥ'),('ayā','ābhyām','ābhiḥ'),
   ('āyai','ābhyām','ābhyaḥ'),('āyāḥ','ābhyām','ābhyaḥ'),
   ('āyāḥ','ayoḥ','ānām'),('āyām','ayoḥ','āsu'),('e','e','āḥ')),
}
PARADIGMS = {'a_m':('a','puṃliṅga'),'a_n':('a','napuṃsakaliṅga'),'ā_f':('ā','strīliṅga')}
# Explicit lexical selection: homography is retained (vana/vanā are distinct).
LEXICON = {'rāma':'a_m', 'deva':'a_m', 'phala':'a_n', 'vana':'a_n', 'sītā':'ā_f', 'latā':'ā_f'}
# One row per paradigm/case, stable local rule identifiers for trace provenance.
RULES = {f'NOM-{p.upper()}-{i+1:02d}': {'paradigm':p,'case':case,'source':'SCL teaching inflection table v0.5-alpha; not an attributed Aṣṭādhyāyī sūtra'}
         for p in ENDINGS for i,case in enumerate(CASES)}
class MorphologyError(ValueError): pass

def nfc(s):
    if not isinstance(s,str): raise MorphologyError('Expected text')
    return unicodedata.normalize('NFC',s)

@dataclass(frozen=True)
class Analysis:
    surface: str
    lemma: str
    paradigm: str
    liṅga: str
    vibhakti: str
    vacana: str
    derivation: tuple
    semantic_karaka: None = None
    def as_dict(self):
        out=asdict(self); out['derivation']=list(self.derivation);return out

class MorphologyEngine:
    def __init__(self, lexicon=None):
        self.lexicon={nfc(k):v for k,v in (LEXICON if lexicon is None else lexicon).items()}
        for lemma, paradigm in self.lexicon.items():
            if paradigm not in PARADIGMS: raise MorphologyError(f'Unknown paradigm: {paradigm}')
            if not lemma.endswith(PARADIGMS[paradigm][0]): raise MorphologyError(f'Lemma does not match paradigm: {lemma}')
        self._index=defaultdict(list)
        for lemma in sorted(self.lexicon):
            for case in CASES:
                for number in NUMBERS:
                    a=self.generate(lemma,case,number)
                    self._index[a.surface].append(a)
        for group in self._index.values():
            group.sort(key=lambda a:(a.lemma,CASES.index(a.vibhakti),NUMBERS.index(a.vacana)))
    def generate(self, lemma, case, number):
        lemma=nfc(lemma);case=nfc(case);number=nfc(number)
        if lemma not in self.lexicon: raise MorphologyError(f'Unknown lemma: {lemma}')
        if case not in CASES or number not in NUMBERS: raise MorphologyError('Unknown grammatical case or number')
        paradigm=self.lexicon[lemma];index=CASES.index(case);suffix=ENDINGS[paradigm][index][NUMBERS.index(number)]
        stem=lemma[:-1];surface=stem+suffix
        # Bounded ṇatva subcase, 8.4.1–2: r/ṣ trigger, permitted intervening
        # phonemes, and n within this generated pada. Not a general ṇatva engine.
        if case == 'tṛtīyā' and number == 'ekavacana' and paradigm in ('a_m','a_n'):
            permitted=set('aāiīuūṛṝḷeoaukhgṅpbhmyvr')
            # SCL finite lexicon only: check the suffix's n against nearest r/ṣ.
            trigger=max(stem.rfind('r'),stem.rfind('ṣ'))
            if trigger>=0 and all(ch in permitted for ch in surface[trigger+1:surface.index('n',len(stem))]):
                surface=surface.replace('n','ṇ',1)
        rule=f'NOM-{paradigm.upper()}-{index+1:02d}'
        return Analysis(surface,lemma,paradigm,PARADIGMS[paradigm][1],case,number,
                        ({'rule_id':rule,'input':lemma,'stem':stem,'suffix':suffix,'output':surface,
                          'note':RULES[rule]['source']},))
    def analyze(self,surface):
        return tuple(self._index.get(nfc(surface),()))
    def trace(self,lemma,case,number): return self.generate(lemma,case,number).as_dict()
    def rule_registry(self): return RULES.copy()
