import argparse, json
from .engine import MorphologyEngine, MorphologyError

def main():
    ap=argparse.ArgumentParser(description='SCL v0.5-alpha nominal morphology')
    sub=ap.add_subparsers(dest='command',required=True)
    a=sub.add_parser('analyze'); a.add_argument('surface')
    g=sub.add_parser('generate'); g.add_argument('lemma');g.add_argument('case');g.add_argument('number')
    sub.add_parser('rules')
    args=ap.parse_args(); engine=MorphologyEngine()
    try:
        if args.command=='analyze': result={'surface':args.surface,'analyses':[x.as_dict() for x in engine.analyze(args.surface)]}
        elif args.command=='generate': result=engine.generate(args.lemma,args.case,args.number).as_dict()
        else: result=engine.rule_registry()
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except MorphologyError as exc:
        ap.error(str(exc))
if __name__=='__main__':main()
