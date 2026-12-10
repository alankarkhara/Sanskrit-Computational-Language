"""E1.3: five-arm matched deterministic decoding, followed by model semantic reconstruction.
Review only. Five existing development cases; no independent accuracy claims.
"""
import argparse, hashlib, json, random, re, statistics, time
from pathlib import Path
from rc5.e11 import (ARMS as BASE_ARMS, DEMO, canonical, manifest, unique, render as base_render, check_wire,
                     project, from_projection, strict_json, model_call)


from rc5.morph_transport import encode as morph_encode, decode as morph_decode
ARMS = (*BASE_ARMS, "rc5_morph")

def render(arm, ir):
    return morph_encode(ir) if arm == "rc5_morph" else base_render(arm, ir)

def decode_wire(arm, wire):
    if arm == "rc5_morph": return morph_decode(wire)
    if arm != 'plain_text':
        return check_wire(arm, wire)
    # Exact controlled prose emitted by render(), not unrestricted English.
    m = re.fullmatch(r'The predicate is (\S+) and verbal number is (\S+)\. (.+)', wire)
    if not m:
        raise ValueError('unsupported controlled prose')
    roles = {}
    pattern = r'The (\S+) has lemma (\S+), gender (\S+), number (\S+), and case (\S+)\.'
    for part in m[3].split('. '):
        match = re.fullmatch(pattern, part if part.endswith('.') else part+'.')
        if not match or match[1] in roles:
            raise ValueError('invalid or duplicate role')
        roles[match[1]] = list(match.groups()[1:])
    ir = from_projection(dict(predicate=m[1], number=m[2], roles=roles))
    if render(arm, ir) != wire:
        raise ValueError('noncanonical controlled prose')
    return ir


def messages(ir):
    # Same model-facing representation, not the gold answer. No arm label.
    system = ('Review only. No tools or execution. Read the semantic record and return ONLY a JSON object '
              'with predicate, number, roles (map from role to [lemma, gender, number, case]). '
              'Preserve every field. Return null if not uniquely interpretable.')
    return [{'role':'system','content':system}, {'role':'user','content':canonical(project(ir))}]


def run(data, call, hops=3, fixture=False):
    if type(hops) is not int or hops<1: raise ValueError('hops')
    if len({c['id'] for c in data['cases']}) != len(data['cases']): raise ValueError('duplicate case ID')
    rows=[]; rng=random.Random(20261208)
    for case in data['cases']:
        arms=list(ARMS); rng.shuffle(arms)
        for arm in arms:
            row=dict(id=case['id'],arm=arm,stages=[],hop_correct=[],outcome='failed_representation',authorized=False,executed=False)
            try:
                ir=unique(case['source']); row['source_correct']=project(ir)==case['expected']
                for hop in range(1,hops+1):
                    s=dict(hop=hop); row['stages'].append(s)
                    t=time.perf_counter(); wire=render(arm,ir); decoded=decode_wire(arm,wire)
                    s.update(wire=wire,wire_bytes=len(wire.encode()),codec_seconds=time.perf_counter()-t,roundtrip_equal=decoded==ir)
                    if decoded!=ir: raise ValueError('codec changed meaning')
                    s['messages']=messages(decoded); t=time.perf_counter()
                    try:
                        r=call(s['messages']); s.update(response=r['text'],usage=r.get('usage'))
                    except Exception as e:
                        row['outcome']='inference_error'; row['error']=str(e);break
                    finally:s['inference_seconds']=time.perf_counter()-t
                    p=strict_json(s['response'].strip())
                    if p is None:row['outcome']='inappropriate_hold';break
                    ir=from_projection(p)
                    row['hop_correct'].append(project(decoded)==case['expected'] and project(ir)==case['expected'])
                else:row['outcome']='correct_usable' if row['source_correct'] and all(row['hop_correct']) else 'wrong_plan'
            except Exception as e:row['error']=type(e).__name__+': '+str(e)
            row['ever_wrong']=not row.get('source_correct',True) or False in row['hop_correct']
            rows.append(row)
    totals={}
    for arm in ARMS:
        g=[r for r in rows if r['arm']==arm]; stages=[s for r in g for s in r['stages']]; calls=[s for s in stages if 'inference_seconds' in s]; usage=[s.get('usage') for s in calls]; known=[u['total_tokens'] for u in usage if isinstance(u,dict) and type(u.get('total_tokens')) is int]
        totals[arm]=dict(cases=len(g), outcomes={k:sum(r['outcome']==k for r in g) for k in ('correct_usable','wrong_plan','failed_representation','inappropriate_hold','inference_error')},ever_wrong=sum(r['ever_wrong'] for r in g),calls=len(calls),tokens=sum(known) if len(known)==len(calls) and calls else None,known_token_subtotal=sum(known),wire_bytes=sum(s.get('wire_bytes',0) for s in stages),median_inference_seconds=statistics.median(s['inference_seconds'] for s in calls) if calls else None,codec_seconds=sum(s.get('codec_seconds',0) for s in stages), median_codec_seconds=statistics.median(s['codec_seconds'] for s in stages if 'codec_seconds' in s) if any('codec_seconds' in s for s in stages) else None)
    return dict(classification='fixture only' if fixture else 'synthetic development, not held out',hops=hops,manifest_sha256=hashlib.sha256(canonical(data).encode()).hexdigest(),totals=totals,rows=rows)


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--model',default='Qwen/Qwen2.5-3B-Instruct');p.add_argument('--revision',default='aa8e72537993ba99e69dfaafa59ed015b17504d1');a=p.parse_args()
    if a.output.exists():p.error('output already exists')
    result=run(manifest(),model_call(a.model,a.revision));result.update(model=a.model,revision=a.revision)
    with a.output.open('x') as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print(result['totals'])
if __name__=='__main__':main()
