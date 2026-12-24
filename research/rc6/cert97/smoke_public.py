"""Executable public README example: context review and unchanged fallback."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from rc6.runtime import context_descriptor_v2, interpret_unified_prose, verify_contextual_workflow_v2
from rc6.review import Document
from rc6.workflow import Person

documents=[Document('brief','Brief',('brief',),'Tuesday','1',(),'demo:brief')]
people=[Person('nora','Nora',('Nora',),'demo:nora'),
        Person('liam','Liam',('Liam',),'demo:liam')]
options=dict(session='demo',snapshot='v1',clock='2027-02-10T19:00:00Z',zone='America/Vancouver')
source='Nora, read the brief. Then Liam, review it.'
packet=dict(language='english',source=source,
            context=context_descriptor_v2(documents,people,**options))
calls=[]
def ordinary(source,context,annotations):
    calls.append((source,context,annotations))
    return {'source':source}
result=interpret_unified_prose(packet,ordinary,documents,people,**options)
assert result['report']['route']=='rc6_contextual_review'
assert not result['backend_called'] and not calls
assert verify_contextual_workflow_v2(result['report']['wire'],packet,documents,people,**options)
assert not result['report']['authorized']
free='Explain whether elegance implies scientific truth.'
fallback=interpret_unified_prose(dict(language='english',source=free,context={}),ordinary)
assert fallback['backend_called'] and calls[-1][0]==free
print('Public examples passed: context-bound review, replay and exact-source fallback.')
