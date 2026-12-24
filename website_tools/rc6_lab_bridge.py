"""Browser adapter for released RC6 review APIs; no execution or network backend."""
import json
from rc5_lab_bridge import Lab
from rc6.runtime import (context_descriptor_v2, interpret_unified_prose,
    compile_document_v2, verify_document_v2, verify_contextual_workflow_v2,
    taxonomy_summary)
from rc6.review import Document
from rc6.workflow import Person
from rc6.clause import Entity
from rc6.clause_c5 import analyze_sanskrit

DOCS=[Document('brief','Brief',('brief',),'Tuesday','1',(),'demo:brief')]
PEOPLE=[Person('nora','Nora',('Nora',),'demo:nora'),Person('liam','Liam',('Liam',),'demo:liam')]
ENTITIES=[Entity('rama','person',('Rama','rāma'),'demo:rama'),
          Entity('sita','person',('Sita','sītā'),'demo:sita'),
          Entity('book','document',('book','pustaka'),'demo:book'),
          Entity('letter','document',('letter','patra'),'demo:letter')]
CLOCK='2027-02-10T19:00:00Z'
legacy=Lab()
current=None

def check(source, snapshot, zone):
    global current
    current=None
    if not isinstance(source,str) or not source.strip() or len(source)>4096:
        raise ValueError('Enter between 1 and 4,096 characters.')
    if snapshot not in ('contextual','free','sanskrit','workflow','math'):
        raise ValueError('Unknown fictional context.')
    if zone not in (None,'UTC','America/Vancouver','Asia/Kolkata'):
        raise ValueError('Unknown calendar zone.')
    options=dict(session='lab',snapshot='fictional')
    docs=people=()
    inherited=None
    if snapshot in ('workflow','math'):
        inherited=legacy.reset(source,snapshot,zone)
        packet=legacy.packet
    elif snapshot=='contextual':
        docs,people=DOCS,PEOPLE
        options.update(clock=CLOCK if zone else None,zone=zone)
        packet=dict(language='english',source=source,
                    context=context_descriptor_v2(docs,people,**options))
    elif snapshot=='sanskrit':
        packet=dict(language='sanskrit',source=source,context={})
        options['entities']=ENTITIES
        review=compile_document_v2(packet,**options)
        atomic=analyze_sanskrit(source,ENTITIES,session=options["session"],snapshot=options["snapshot"])
        wire=review['wire']
        verified=bool(wire and verify_document_v2(wire,packet,**options))
        return dict(report=dict(source=source,route='rc6_bounded_review' if verified else 'sanskrit_review_only',
                       document_review=review,atomic_clause=atomic,wire=wire if verified else None,
                       review_status=review['status'],authorized=False,executed=False),
                    replay_verified=verified,fallback=None,legacy=None)
    else:
        packet=dict(language='english',source=source,context={})
    received=[]
    def local_capture(original,context,annotations):
        # This is only an in-memory receiver; no LLM or external service.
        received.append(original)
        return dict(source=original,exact=original==source,annotations=annotations)
    result=interpret_unified_prose(packet,local_capture,docs,people,**options)
    r=result['report']
    verified=False
    if r['wire']:
        if r['route']=='rc6_contextual_review':
            verified=bool(verify_contextual_workflow_v2(r['wire'],packet,docs,people,**options))
        else:
            document_opts={k:v for k,v in options.items() if k not in ('clock','zone')}
            verified=bool(verify_document_v2(r['wire'],packet,docs,people,**document_opts))
    current=dict(report=r,replay_verified=verified,legacy=inherited,
                 fallback=None)
    # Verify the actual callback payload rather than synthesizing it.
    if result['backend_called']:
        # The inherited facade transports the advisory result in its own envelope.
        advisory=result.get('advisory')
        if received!=[source] or not isinstance(advisory,dict) or advisory.get('source')!=source or not advisory.get('exact'):
            raise ValueError('Fallback receiver did not preserve the source.')
        current['fallback']=advisory
    return current

def dispatch(raw):
    message=json.loads(raw)
    if message['action']=='check':
        result=check(message['source'],message['snapshot'],message.get('zone'))
    elif message['action']=='answer':
        if current is None or current['legacy'] is None:
            raise ValueError('Check an inherited RC5 example first.')
        current['legacy']=legacy.respond(message['token'],message['answer'])
        result=current
    elif message['action']=='taxonomy':
        result=taxonomy_summary()
    else: raise ValueError('Unknown review operation.')
    return json.dumps(result,ensure_ascii=False)
