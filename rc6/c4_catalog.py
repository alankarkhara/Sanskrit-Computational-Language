"""Cumulative edition register; separate reused profiles from new local operations."""
import csv,json,sys
from rc6.c3_catalog import build as c3
RULES={
 "6.1.77":("inherited_boundary_replay","yaṇ","sandhi_c4.py","test_inherited_vowel_and_consonant"),
 "6.1.101":("inherited_boundary_replay","same-family contraction","sandhi_c4.py","test_ambiguous_whole_and_splits"),
 "6.1.87":("inherited_boundary_and_trace","vowel guṇa; ordinary aḥ net trace","sandhi_c4.py","test_multi_boundary_spaced;test_inherited_vowel_and_consonant"),
 "6.1.88":("inherited_boundary_replay","vṛddhi","sandhi_c4.py","test_inherited_vowel_and_consonant"),
 "8.2.39":("inherited_boundary_replay","final stop to vowel","sandhi_c4.py","test_inherited_vowel_and_consonant"),
 "8.4.40":("inherited_boundary_replay","bounded palatalization","sandhi_c4.py","test_inherited_vowel_and_consonant"),
 "8.3.23":("new_bounded_surface_operation","final m before consonant","sandhi_c4.py","test_multi_boundary_spaced"),
 "6.1.114":("new_bounded_net_operation","ordinary admitted aḥ nominal before voiced consonant","sandhi_c4.py","test_multi_boundary_spaced"),
 "2.2.8":("inherited_compound_profile_bridge","genitive head","clause_c4.py","test_compound_grounding_required"),
 "2.1.57":("inherited_compound_profile_review","qualification head","clause_c4.py","test_compound_head_and_external_preserved"),
 "2.2.24":("inherited_compound_profile_bridge","external referent","clause_c4.py","test_external_compound_grounded"),
 "2.2.29":("inherited_compound_profile_review","group review only","clause_c4.py","test_group_and_lexical_negative_not_direct_action"),
 "2.2.6":("inherited_compound_profile_review","lexical negation review only","clause_c4.py","test_group_and_lexical_negative_not_direct_action"),
 "3.4.21":("bounded_event_relation_bridge","same overt agent, relative prior event","clause_c4.py","test_nonfinite_prior_and_purpose"),
 "3.3.10":("bounded_event_relation_bridge","purpose, noncompletion","clause_c4.py","test_nonfinite_prior_and_purpose"),
 "7.1.37":("inherited_prepared_form_trace","prefixed absolutive, no full derivation","clause_c4.py","test_lyap_and_writing"),
}
def build():
    rows=c3()
    assert set(RULES)<={r["sutra_id"] for r in rows}
    for r in rows:
        status,scope,code,test=RULES.get(r["sutra_id"],("unchanged","","",""))
        r.update(c4_status=status,c4_scope=scope,c4_code="rc6/"+code if code else "",c4_test="rc6/test_c4.py:"+test if test else "",
                 c4_source=("https://sanskritdictionary.com/panini/"+r["sutra_id"].replace(".","-")) if code else "")
    return rows
def summary(rows):
    before=lambda r:r["c2_status"]!="indexed_only" or r["c3_status"]!="unchanged"
    linked=sum(before(r) or r["c4_status"]!="unchanged" for r in rows)
    return dict(edition_ids=len(rows),c4_linked_ids=len(RULES),c4_new_source_linked_ids=sum(not before(r) and r["c4_status"]!="unchanged" for r in rows),
                cumulative_source_linked_ids=linked,indexed_only=len(rows)-linked,fully_implemented_sutras_claimed=0,
                new_ids=[r["sutra_id"] for r in rows if not before(r) and r["c4_status"]!="unchanged"])
if __name__=="__main__":
    rows=build()
    if len(sys.argv)>1:
        with open(sys.argv[1],"w",newline="",encoding="utf-8") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(json.dumps(summary(rows),indent=2))
