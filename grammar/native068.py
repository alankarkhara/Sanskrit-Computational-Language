"""v0.6.8 source-bound nominal and verbal AST certificate gate.
No external Sanskrit scholarship or proof-assistant verification is claimed.
"""
from __future__ import annotations
import hashlib, json, unicodedata
from dataclasses import asdict
from scl import lex, Parser, compile_source
from grammar.native064 import walk_ast, evidence as sandhi_evidence
from grammar.assurance067 import nominal, sha, AdmissionError
from grammar.verbal_059 import derive as derive059, verify as verify059
from morphology.engine import MorphologyEngine

SCHEMA='SCL-NativeGrammarIR/0.6.8'
def nfc(x):
    if type(x) is not str or unicodedata.normalize('NFC',x)!=x:raise AdmissionError('requires NFC literal')
    return x
def literal(node,typ):
    if not isinstance(node,tuple) or node[0]!='literal' or type(node[1]) is not typ:raise AdmissionError('native certification requires typed literal arguments')
    return node[1]
def certify_node(node,path):
    name=node[1][1]; args=node[2]; kwargs=node[3]
    if kwargs:raise AdmissionError('named arguments unsupported by evidence gate')
    if name=='rūpam':
        if len(args)!=3:raise AdmissionError('rūpam arity')
        lemma,case,number=(literal(a,str) for a in args)
        surface=MorphologyEngine().generate(lemma,case,number).surface
        ev=asdict(nominal(surface,lemma,case,number))
        kind='nominal-generation'
        provenance={'method':'finite nominal paradigm reconstruction','sourced_classical_steps':False}
    elif name=='rūpasaṅkhyā':
        if len(args)!=1:raise AdmissionError('rūpasaṅkhyā arity')
        surface=literal(args[0],str)
        analyses=MorphologyEngine().analyze(surface)
        ev={'surface':surface,'count':len(analyses),'alternatives':[asdict(nominal(surface,a.lemma,a.vibhakti,a.vacana)) for a in analyses]}
        kind='nominal-analysis';provenance={'method':'ambiguity-preserving finite lexicon','sourced_classical_steps':False}
    elif name=='tiṅrūpam':
        if len(args)!=3:raise AdmissionError('tiṅrūpam arity')
        root=literal(args[0],str);person=literal(args[1],int);number=literal(args[2],str)
        cert=derive059(root,person,number)
        if not verify059(cert):raise AdmissionError('verbal replay failed')
        steps=cert['payload']['steps']
        if any(step['rule'] in ('BOUNDARY_A',) or (not step['source'] and step['rule']!='LINEARIZE') for step in steps):
            raise AdmissionError('unsourced operation in verbal derivation; cannot certify')
        ev={'root':root,'person':person,'number':number,'surface':cert['payload']['result'],'derivation_sha256':cert['sha256'],'rules':[step['rule'] for step in steps]}
        kind='verbal-generation';provenance={'method':'restricted 0.5.9 generator replay','sourced_classical_steps':'selected transitions only; LINEARIZE is structural','external_review':False}
    else:raise AdmissionError('unknown native grammar call')
    return {'kind':kind,'path':list(path),'ast_sha256':sha(node),'evidence':ev,'provenance':provenance}
def certificate(source):
    nfc(source)
    ast=Parser(lex(source)).program()
    compiled=compile_source(source,rewrite_policy='certified')
    sandhi=sandhi_evidence(source)
    nodes=[]
    for path,node in walk_ast(ast):
        if isinstance(node,tuple) and len(node)==4 and node[0]=='call' and node[1][0]=='name' and node[1][1] in ('rūpam','rūpasaṅkhyā','tiṅrūpam'):
            nodes.append(certify_node(node,path))
    nodes.extend({'kind':'sandhi','path':item['path'],'ast_sha256':item['ast_sha256'],'evidence':item['analysis']} for item in sandhi['nodes'])
    paths=[tuple(n['path']) for n in nodes]
    if len(set(paths))!=len(paths):raise AdmissionError('duplicate AST node')
    payload={'schema':SCHEMA,'source_sha256':hashlib.sha256(source.encode()).hexdigest(),
             'compiler_ir_sha256':sha(compiled),'ast_sha256':sha(ast),
             'nodes':nodes,'assurance':'bounded replay, no independent linguistic approval or formal compiler proof'}
    return {'payload':payload,'sha256':sha(payload)}
def verify(source,cert):
    try:return cert==certificate(source)
    except (ValueError,KeyError,TypeError,AttributeError):return False
