"""Review-only JSON CLI; original RC4 CLI remains unchanged."""
import argparse,json
from rc5.context_review import compound_review,reference_review,quantity_review,guard_review

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('kind',choices=('compound','reference','quantity','guard'));p.add_argument('input',help='JSON object of named arguments');a=p.parse_args()
    try:
        r={'compound':compound_review,'reference':reference_review,'quantity':quantity_review,'guard':guard_review}[a.kind](**json.loads(a.input))
    except (ValueError,TypeError,KeyError) as e: r=dict(status='unsupported',reason=str(e),authorized=False,executed=False)
    print(json.dumps(r,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
