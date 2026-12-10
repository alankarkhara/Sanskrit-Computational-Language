"""Executable release probes for compounds, inverse sandhi and nonfinite review."""
import argparse
import json
from pathlib import Path

from grammar.causal_roles_rc4 import analyze_cause
from grammar.compound_rc4 import analyze as compound, verify_report as verify_compound
from grammar.reverse_sandhi_rc4 import analyze as reverse, verify_report as verify_reverse


def run():
    sections={}
    targets=(("rājapuruṣaḥ","tatpuruṣa","person"),("nīlotpalam","karmadhāraya","lotus"),
             ("prāptodakaḥ","bahuvrīhi","village"),("pītāmbaraḥ","bahuvrīhi","wearer"))
    reports=[]
    for source,family,referent in targets:
        report=compound(source)
        reading,=report["readings"]
        assert verify_compound(report) and (reading["family"],reading["referent"]["kind"])==(family,referent)
        reports.append(report)
    for scope,expected in ((None,{"wearer","garment"}),("head",{"garment"}),("external",{"wearer"})):
        report=compound("pītāmbaram",referent_scope=scope)
        assert {r["referent"]["kind"] for r in report["readings"]}==expected
        assert bool(report["question"])==(scope is None)
        reports.append(report)
    assert compound("devapuruṣaḥ")["status"]=="unsupported"
    reports.append(compound("devapuruṣaḥ"))
    sections["compounds"]=reports
    reports=[]
    for token,left,right,sutra in (("dadhyatra","dadhi","atra","6.1.77"),
                                   ("dadhīndraḥ","dadhi","indraḥ","6.1.101"),
                                   ("rāmeti","rāma","iti","6.1.87"),("rāmaiva","rāma","eva","6.1.88")):
        report=reverse(token,[left,right])
        row,=report["readings"]
        assert verify_reverse(report) and row["parts"]==[left,right] and row["witness"]["rule"]==sutra
        reports.append(report)
    report=reverse("rāmātra",["rāma","rāmā","atra","rāmātra"])
    assert sorted(tuple(r["parts"]) for r in report["readings"])==sorted([("rāma","atra"),("rāmā","atra"),("rāmātra",)])
    assert report["status"]=="unresolved"
    reports.append(report)
    report=reverse("tatka",["tat","ka"])
    assert not report["readings"] and report["status"]=="no_licensed_split"
    reports.append(report)
    sections["reverse_sandhi"]=reports
    reports=[]
    for source,kind,affix in (
        ("rāmaḥ pustakam likhitum gacchati","purpose_in_text","tumun"),
        ("rāmaḥ patraṃ lekhituṃ icchati","desire_in_text","tumun"),
        ("pustakam likhitvā ; rāmaḥ gacchati","prior_event_before_main_event","ktvā"),
        ("patraṃ lekhitvā ; rāmau gacchataḥ","prior_event_before_main_event","ktvā"),
    ):
        report=analyze_cause(source)
        row,=report["readings"]
        assert (row["relation"]["kind"]==kind and report["state"]=="review_only" and not report["executable_candidates"]
                and not report["causal_link_verified"] and not report["event_truth_verified"])
        finite=row["infinitive"] if affix=="tumun" else row["grammatical_evidence"]["prior"]
        assert finite["formation"]["affix"]==affix and finite["independent_tense"] is None
        reports.append(report)
    sections["nonfinite"]=reports
    return {"counts":{key:len(rows) for key,rows in sections.items()},"checks":sections}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    report=run()
    if a.output:
        a.output.write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["counts"],sort_keys=True))


if __name__=="__main__":
    main()
