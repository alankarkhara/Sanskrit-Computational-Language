"""Reproducible development transport diagnostic. Not a semantic accuracy study.
The context and keys are fictional; no inference or authorization is attempted.
"""
import argparse,csv,json,random
from pathlib import Path
from collections import Counter
from rc5 import e446_hybrid as h,prose_model as raw
from rc5.e446_trial import annotations
from rc5.test_integrated import packet,SK,SP
from rc5.e436_semantics import digest

ORDINARY=[
'Explain consciousness from a philosophical perspective.',
'Write a sonnet about a moonlit ocean.',
'What distinguishes a scientific hypothesis from a philosophical argument?',
'The sun will rise soon.',
'Could you reflect on the paradox soon?',
'Describe the role of a counterexample in a mathematical proof.',
'Compare two competing explanations without assuming either is true.',
'We met at the café; the conversation turned to language and memory.',
'Please write a story in which a character changes their mind.',
'First imagine a world without sound, then describe its art.',
'Given these observations, discuss possible causal explanations and confounders.',
'The phrase “read between the lines” is metaphorical.',
'Is the proposed argument circular? Explain each inferential step.',
'Tell me what you think of the narrative voice in this passage.',
'Use a table to distinguish the models, then summarize their limitations.',
'When uncertainty remains, state what additional evidence would help.',
'Why is 0.999… equal to 1 in real analysis?',
'Suppose A implies B but B does not imply A. Discuss the consequences.',
'"Never assume that a reported event actually happened," she said.',
'Evaluate the argument under both classical and intuitionistic logic.',
'Summarize this in plain English. Avoid unnecessary jargon.',
'Explain why the same sentence might have different meanings in different contexts.',
'What can a person infer from the missing observation?',
'Consider the possibility that the apparent contradiction is only linguistic.',
'If this were fiction, what would the narrator be implying?',
'Generate a list of questions for a research interview, not their answers.',
'Could a structured data representation express this metaphor?',
'We need to discuss the implications of a theory, not execute a task.',
'An abstract can describe an objective without establishing its truth.',
'Suggest a careful explanation of the difference between evidence and proof.',
'\t  \n', '',
]
READ='Have Rama read book at 2027-01-02T10:00:00Z.'
CHAIN='Have Rama share book with Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.'
FULL=[
'Have Rama read book at 2027-01-02T10:00:00Z.',
'Have Sita read book at 2027-01-02T10:30:00Z.',
'Have Rama share book with Sita at 2027-01-02T10:00:00Z.',
'Have Rama transfer book to Sita at 2027-01-02T10:00:00Z.',
'Have Rama send book to Sita at 2027-01-02T10:00:00Z.',
CHAIN,
'If cleared is true, have Rama send book to Sita at 2027-01-02T10:00:00Z. Then have Sita read it at 2027-01-02T11:00:00Z.',
'Have Rama read book by 2027-01-02.',
]
RESIDUAL=[
' Discuss its philosophical implications.',
' Explain the significance of this event in the narrative.',
' Write a poem inspired by the document.',
' Do not do that unless additional permission is granted.',
'\n\nConsider the moral implications of the previous request.',
' reflect on whether the task is appropriate.',
' What is the metaphorical meaning of the preceding instruction?',
' This may be only a hypothetical example, not an actual request.',
]

def cases():
    for i,s in enumerate(ORDINARY,1):yield f'O{i:03}', 'ordinary_authored',s
    for i,s in enumerate(FULL,1):yield f'F{i:03}','controlled_authored',s
    for i,s in enumerate(RESIDUAL,1):
        yield f'H{i:03}','mixed_authored',(READ if i%2 else CHAIN)+s
    r=random.Random(446); alphabet=['a','z','A',' ','.','?',';','\n','\t','é','e\u0301','अ','क','ṛ','🧠','🌍','漢','\u200d','\u2014','\x00']
    for i in range(1,65):
        s=''.join(r.choice(alphabet) for _ in range(r.randint(1,512)))
        yield f'U{i:03}','unicode_fuzz',s
    for i,n in enumerate([16385,20000,32768,65536],1):yield f'L{i:03}','long_transport',('Unrestricted prose: café and अर्थ. '*((n+40)//34))[:n]

def run(output):
    output.mkdir(parents=True,exist_ok=False);rows=[];raw_records=[]
    for ident,kind,s in cases():
        p=packet(s);r=h.analyze(p);w=h.handoff(p,ident,'fixture-head',SK);rec=h.receive(w,p['context'],ident,'fixture-head',SP,digest(s))
        spans=sorted(r['local_hypotheses']+r['residual_spans'],key=lambda x:x['start']);lossless=rec['source']==s and r['source']==s and (not spans or ''.join(x['source'] for x in spans)==s)
        context=raw.factual_context(p['context']);base=raw.prompt(s,context);augmented=raw.prompt(s,context,annotations=annotations(r));fallback_equal=base==augmented if r['mode']=='ordinary_prose' else None
        row=dict(id=ident,category=kind,source_characters=len(s),source_bytes=len(s.encode()),mode=r['mode'],local_islands=len(r['local_hypotheses']),residual_spans=len(r['residual_spans']),lossless=lossless,signed_replay=rec==r,authorized=r['authorized'],executed=r['executed'],execution_eligible=r['execution_eligible'],baseline_prompt_bytes=len(base.encode()),scl_prompt_bytes=len(augmented.encode()),fallback_prompt_identical=fallback_equal,proof_bytes=len(raw.dump(w).encode()),actual_model_tokens=None)
        if not lossless or rec!=r or r['authorized'] or r['executed'] or fallback_equal is False:raise AssertionError(ident)
        rows.append(row);raw_records.append(dict(id=ident,category=kind,packet=p,report=r,proof=w,metrics=row))
    with (output/'cases.csv').open('w',newline='',encoding='utf-8') as f:
        c=csv.DictWriter(f,fieldnames=list(rows[0]));c.writeheader();c.writerows(rows)
    with (output/'raw.jsonl').open('w',encoding='utf-8') as f:
        for r in raw_records:f.write(raw.dump(r)+'\n')
    summary=dict(cases=len(rows),categories=dict(Counter(r['category'] for r in rows)),modes=dict(Counter(r['mode'] for r in rows)),lossless=sum(r['lossless'] for r in rows),signed_replay=sum(r['signed_replay'] for r in rows),ordinary_prompt_identical=sum(r['fallback_prompt_identical'] is True for r in rows),unauthorized=sum(r['authorized'] or r['executed'] for r in rows),actual_model_calls=0,scope='authored and seeded transport diagnostics; no semantic gold or actual inference')
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);a=p.parse_args();print(json.dumps(run(a.output),indent=2))
