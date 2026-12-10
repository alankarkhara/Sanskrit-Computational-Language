"""Reviewed lexical seed data, not a workflow-intent parser or capability grant.

Headword evidence is from Monier-Williams (1899), digitized by Cologne and
mirrored by GRETIL. The project handles are contextual sense selections;
they are not historical attestations of modern software terminology.
"""

from urllib.parse import quote


_MW_GRETIL = (
    "https://gretil.sub.uni-goettingen.de/gretil/6_sres/2_dict/mwse_u.htm"
)


def _mw(entry_text: str) -> str:
    # These short text fragments identify the relevant attested sense, not a
    # generic search or a potentially unrelated homograph.
    return f"{_MW_GRETIL}#:~:text={quote(entry_text, safe='')}"


NOUN_RECORDS: list[dict[str, str | None]] = [
    {
        "lemma": "lekha", "paradigm": "a_m", "concept": "document",
        "gloss": "written document; writing",
        "source": _mw("a writing, letter, manuscript, written document"),
        "note": "Sense selected in workflow context; the headword also denotes a line or stroke.",
    },
    {
        "lemma": "patra", "paradigm": "a_n", "concept": "document",
        "gloss": "letter; document",
        "source": _mw("a letter, document Kāv."),
        "note": "Retains SCL's existing patra spelling; MW's cited document sense is under pattra. Not restricted to digital files.",
    },
    {
        "lemma": "pattra", "paradigm": "a_n", "concept": "document",
        "gloss": "letter; document",
        "source": _mw("a letter, document Kāv."),
        "note": "MW headword spelling; classical leaf and other senses are not workflow predicates.",
    },
    {
        "lemma": "saṃdeśa", "paradigm": "a_m", "concept": "message",
        "gloss": "message; communication",
        "source": _mw("communication of intelligence, message"),
        "note": "MW anusvāra spelling. No inference of email, channel, sender, content, or command.",
    },
    {
        "lemma": "preṣaka", "paradigm": "a_m", "concept": "sender",
        "gloss": "sender",
        "source": _mw("sending, directing, commanding"),
        "note": "Contextual substantivization of an attested adjective; this is the selected masculine nominal paradigm, not a gender constraint on agent identity.",
    },
    {
        "lemma": "pratigrāhaka", "paradigm": "a_m", "concept": "recipient",
        "gloss": "receiver; recipient",
        "source": _mw("prati-grāhaka"),
        "note": "The source sense is one who receives or accepts. This masculine template is not a gender constraint or proof of delivery/acceptance.",
    },
    {
        "lemma": "maryādā", "paradigm": "ā_f", "concept": "deadline",
        "gloss": "limit; temporal boundary",
        "source": _mw("extreme point, goal (in space and time)"),
        "note": "SCL selects the temporal-limit sense when workflow context explicitly provides the bound; not intrinsically a date, time zone, or deadline.",
    },
    {
        "lemma": "samaya", "paradigm": "a_m", "concept": "appointed_time",
        "gloss": "appointed time; occasion",
        "source": _mw("appointed or proper time"),
        "note": "Could be a scheduled time rather than a latest permissible time; do not equate it with deadline.",
    },
    {
        "lemma": "kālāvadhi", "paradigm": None, "concept": "time_period",
        "gloss": "fixed period of time",
        "source": _mw("a fixed period of time"),
        "note": "Masculine i-stem; reference only. A period is not an instant, and this stem is outside the current productive paradigms.",
    },
    {
        "lemma": "anujñā", "paradigm": "ā_f", "concept": "permission",
        "gloss": "permission; assent",
        "source": _mw("assent, assenting, permission"),
        "note": "Lexical selection only; permission must be verified against the actual workflow authority policy.",
    },
    {
        "lemma": "anumati", "paradigm": None, "concept": "approval",
        "gloss": "assent; approval",
        "source": _mw("assent, permission, approbation"),
        "note": "Feminine i-stem; reference only. Semantic overlap with permission is classical, not license to collapse distinct workflow states.",
    },
    {
        "lemma": "anumatipattra", "paradigm": "a_n", "concept": "approval_document",
        "gloss": "document recording assent",
        "source": _mw("a deed expressing assent"),
        "note": "An attested lexical compound with a legal sense. Treated as one declared stem; not an implementation of general compound derivation.",
    },
    {
        "lemma": "nirṇaya", "paradigm": "a_m", "concept": "decision",
        "gloss": "determination; decision",
        "source": _mw("complete ascertainment, decision, determination"),
        "note": "Selection of a classical sense; lexeme alone does not identify decision maker, alternatives, or outcome.",
    },
    {
        "lemma": "parīkṣā", "paradigm": "ā_f", "concept": "verification",
        "gloss": "inspection; examination; test",
        "source": _mw("inspection, investigation, examination"),
        "note": "Modern workflow verification is a contextual use of an examination word. The noun does not imply a passed check, proof, or certificate.",
    },
]


# Illustrative, source-linked phrases only. They are not independent
# primitives, date parsers, or assertions of completed work.
PHRASE_RECORDS: list[dict[str, str]] = [
    {
        "phrase": "samaye", "concept": "at_the_appointed_time",
        "gloss": "at the appointed or right time",
        "source": _mw("at the appointed time or at the right moment"),
        "note": "Attested locative use; no timing value can be computed without a separately supplied time.",
    },
    {
        "phrase": "pattram āropya", "concept": "having_committed_to_writing",
        "gloss": "having put it in writing",
        "source": _mw('pattram āropya, "having committed to paper"'),
        "note": "MW cites Śakuntalā for this example. Not itself a typed workflow state transition.",
    },
]
