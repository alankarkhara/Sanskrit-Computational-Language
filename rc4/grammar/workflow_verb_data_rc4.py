"""Source-checked workflow lexicon proposals, not grammar or authority.

A modern simulator operation is an SCL policy choice, not a historical
translation of terms such as 'retry a failed job'. The exact surface evidence
below distinguishes original lexical/teaching records, text occurrence, local
realization of a documented paradigm, and constructed workflow phrases.
'forms' contains present indicative anchors only. Other forms are metadata.
'parse_supported' means suitable for a bounded finite-token proposal; this
module does not register a parser rule, operation, or permission.
"""
from __future__ import annotations


def _mw(page, entry):
    return {'title': f'Monier–Williams, Sanskrit–English Dictionary, {entry}',
            'url': f'https://sanskrit.uohyd.ac.in/SKT/MW/{page}.html',
            'kind': 'lexicon'}


def _teaching():
    return {
        'title': 'Samskrita Bharati, beginner verb tables, p. 6',
        'url': 'https://who.rocq.inria.fr/Ramakrishna.Upadrasta/Sanskrit/AVG-WKND-FILES/SamskritaBharatiHandout-1.pdf#page=6',
        'kind': 'teaching-paradigm',
    }


def _whitney(section, chapter):
    return {'title': f'Whitney, Sanskrit Grammar, {section}',
            'url': f'https://en.wikisource.org/wiki/Sanskrit_Grammar_(Whitney)/Chapter_{chapter}',
            'kind': 'grammar'}


VERB_RECORDS = [
    {
        'operation': 'send', 'predicate': 'preṣayati', 'dhātu': 'iṣ',
        'upasarga': 'pra', 'derivation': 'causative', 'present_stem': 'preṣaya',
        'future_stem': 'preṣayiṣya', 'pada': 'parasmaipada',
        'forms': ['preṣayati'], 'imperative_forms': ['preṣayatu'],
        'future_forms': ['preṣayiṣyati'],
        'form_evidence': dict.fromkeys(('preṣayati', 'preṣayatu', 'preṣayiṣyati'), 'exact-teaching-form'),
        'sources': [_mw(175, 'pra-√iṣ'), _teaching()],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Historically dispatch or send word, among other senses. SCL uses explicit payload and recipient; a stated directive is not a grant.',
    },
    {
        'operation': 'receive', 'predicate': 'pratigṛhṇāti', 'dhātu': 'grah',
        'upasarga': 'prati', 'pada': 'parasmaipada',
        'forms': ['pratigṛhṇāti'], 'form_evidence': {'pratigṛhṇāti': 'exact-lexicon-form'},
        'sources': [{'title': 'Monier–Williams, Sanskrit–English Dictionary, prati-√grah, p. 665',
                     'url': 'https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/MWScanpdf/mw0665-pratikSepaNa.pdf#page=1',
                     'kind': 'lexicon'}],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Receive or accept a transfer. In SCL, receipt is not assent to the content and does not approve downstream execution. Non-thematic form.',
    },
    {
        'operation': 'read', 'predicate': 'paṭhati', 'dhātu': 'paṭh',
        'present_stem': 'paṭha', 'future_stem': 'paṭhiṣya', 'pada': 'parasmaipada',
        'forms': ['paṭhati'], 'imperative_forms': ['paṭhatu'],
        'future_forms': ['paṭhiṣyati'],
        'form_evidence': dict.fromkeys(('paṭhati', 'paṭhatu', 'paṭhiṣyati'), 'exact-teaching-form'),
        'sources': [_teaching()],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Read a named text or artifact. No write, transfer, or disclosure is implied.',
    },
    {
        'operation': 'write', 'predicate': 'likhati', 'dhātu': 'likh',
        'present_stem': 'likha', 'future_stem': 'lekhiṣya', 'pada': 'parasmaipada',
        'forms': ['likhati'], 'imperative_forms': ['likhatu'],
        'future_forms': ['lekhiṣyati'],
        'form_evidence': dict.fromkeys(('likhati', 'likhatu', 'lekhiṣyati'), 'exact-teaching-form'),
        'sources': [_teaching()],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Write or inscribe. SCL distinguishes draft/write from transmit/publish and requires an explicit destination object.',
    },
    {
        'operation': 'verify', 'predicate': 'parīkṣate', 'dhātu': 'īkṣ',
        'upasarga': 'pari', 'pada': 'ātmanepada',
        'forms': ['parīkṣate'], 'form_evidence': {'parīkṣate': 'exact-lexicon-form'},
        'sources': [{'title': 'Monier–Williams, Sanskrit–English Dictionary, pari-√īkṣ, p. 605',
                     'url': 'https://www.sanskrit-lexicon.uni-koeln.de/scans/MWScan/MWScanpdf/mw0605-parihAra.pdf#page=1',
                     'kind': 'lexicon'}],
        'surface_status': 'lexical-form', 'parse_supported': False,
        'sense_note': 'Examine or test. A verifier must return separate evidence against an explicit criterion. The lexical form is middle, outside the active thematic engine.',
    },
    {
        'operation': 'approve', 'predicate': 'anumodayati', 'dhātu': 'mud',
        'upasarga': 'anu', 'derivation': 'causative',
        'present_stem': 'anumodaya', 'pada': 'parasmaipada',
        'forms': ['anumodayati'], 'imperative_forms': ['anumodayatu'],
        'form_evidence': {'anumodayati': 'exact-lexicon-form', 'anumodayatu': 'local-paradigm-realization',
                          'anumoditam': 'exact-text-form', 'anumodayitavyam': 'local-paradigm-realization'},
        'construction_forms': {'finite_statement': 'anumodayati', 'finite_request': 'anumodayatu',
                               'reported_approval': 'anumoditam', 'obligation_statement': 'anumodayitavyam'},
        'sources': [
            {'title': 'Sanskrit Heritage Dictionary, anu-mud, p. 59',
             'url': 'https://sanskrit.uohyd.ac.in/SKT/Heritage.pdf#page=59', 'kind': 'lexicon'},
            {'title': 'Mahābhārata 5.192.3, Sanskrit verse',
             'url': 'https://enjoylearningsanskrit.com/scriptures/mahabharata/book-5/chapter-192/verse-3/',
             'kind': 'text'},
            _whitney('§739, thematic imperative', 'IX'),
            _whitney('§1051, causative gerundive', 'XIV'),
        ],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'The root covers rejoicing or assent; the causative has an approval/permission sense. Treat imperative, reported approval, and obligation as distinct utterance types. The last two are neuter singular participial forms, not finite verbs. Neither text nor grammatical force authenticates an approval or grants authority.',
    },
    {
        'operation': 'decline', 'predicate': 'pratyākhyāti', 'dhātu': 'khyā',
        'upasarga': 'prati-ā', 'pada': 'parasmaipada',
        'forms': ['pratyākhyāti'], 'form_evidence': {'pratyākhyāti': 'exact-lexicon-form'},
        'sources': [_mw(168, 'prati-ā-√khyā')],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Refuse or reject in the specified frame; also has unrelated senses. A declined request is not the withdrawal of an already scheduled event. Non-thematic form.',
    },
    {
        'operation': 'schedule', 'predicate': 'kālam niścinoti', 'dhātu': 'ci',
        'upasarga': 'niś', 'pada': 'parasmaipada', 'finite_verb': 'niścinoti',
        'forms': ['kālam niścinoti'],
        'form_evidence': {'kālam niścinoti': 'SCL-constructed-phrase'},
        'sources': [_mw(141, 'niś-√ci')],
        'surface_status': 'controlled-construction', 'parse_supported': False,
        'sense_note': 'Controlled phrase for fixing a time, not an ancient scheduler operation. An SCL scheduler additionally needs the event and a normalized time specification.',
    },
    {
        'operation': 'cancel', 'predicate': 'pratyāharati', 'dhātu': 'hṛ',
        'upasarga': 'prati-ā', 'present_stem': 'pratyāhara', 'pada': 'parasmaipada',
        'forms': ['pratyāharati'], 'form_evidence': {'pratyāharati': 'exact-lexicon-form'},
        'sources': [_mw(168, 'prati-ā-√hṛ')],
        'surface_status': 'lexical-form', 'parse_supported': True,
        'sense_note': 'Draw back or withdraw, among other senses. SCL narrows it to withdrawing an explicitly identified pending item; not deleting history or reversing an accomplished effect.',
    },
    {
        'operation': 'retry', 'predicate': 'punar yatate', 'dhātu': 'yat',
        'pada': 'ātmanepada', 'finite_verb': 'yatate', 'forms': ['punar yatate'],
        'form_evidence': {'punar yatate': 'SCL-constructed-phrase'},
        'sources': [_mw(159, 'punar'), _mw(209, '√yat')],
        'surface_status': 'controlled-construction', 'parse_supported': False,
        'sense_note': 'Controlled phrase meaning tries again. A workflow retry needs a named prior attempt and an explicit bounded retry policy; the phrase alone supplies neither.',
    },
]
