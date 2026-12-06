"""A closed, typed pipeline over document capabilities. Definitions are JSON data."""
import re


def identifier(value):
    return isinstance(value, str) and value.isidentifier()


def catalog(definitions, reserved):
    if not isinstance(definitions, list):
        raise ValueError("expected definition list")
    forms = {}
    verbs = {}
    for d in definitions:
        if not isinstance(d, dict) or set(d) != {"name","forms","arguments","body"}:
            raise ValueError("invalid definition")
        name, aliases, args, body = (d[k] for k in ("name","forms","arguments","body"))
        if not identifier(name) or not isinstance(aliases,list) or name not in aliases:
            raise ValueError("invalid verb name or forms")
        for alias in aliases:
            if not identifier(alias) or alias in forms or alias in reserved:
                raise ValueError("invalid or ambiguous verb form")
            forms[alias] = name
        if not isinstance(args,list) or not isinstance(body,list):
            raise ValueError("expected argument and operation lists")
        types, markers = {}, set()
        for arg in args:
            kind = arg["type"]
            keys = {"type","name","marker","question"}
            if kind == "enum":
                keys.add("values")
                values = arg["values"]
                if not isinstance(values,list) or not values or not all(identifier(v) for v in values):
                    raise ValueError("invalid enum")
            elif kind != "new_document":
                raise ValueError("unknown argument type")
            field, marker = arg["name"], arg["marker"]
            if (set(arg)!=keys or not identifier(field) or field in types or field in {"actor","verb","object","recipient"}
                or not identifier(marker) or marker in markers or not isinstance(arg["question"],str) or not arg["question"]):
                raise ValueError("invalid argument")
            types[field] = kind
            markers.add(marker)
        used = set()
        stage = "source"
        for op in body:
            name_op = op["op"]
            if name_op=="read_text" and stage=="source" and set(op)=={"op"}:
                stage="text"
            elif name_op=="lookup_translation" and stage=="text" and set(op)=={"op","language"} and types.get(op["language"])=="enum":
                used.add(op["language"])
            elif name_op=="create_document" and stage=="text" and set(op)=={"op","output"} and types.get(op["output"])=="new_document":
                used.add(op["output"])
                stage="created"
            else:
                raise ValueError("ill-typed or unknown operation")
        if stage!="created" or used!=set(types):
            raise ValueError("incomplete pipeline")
        verbs[name]=d
    return forms, verbs


def parse_clause(clause, forms, verbs):
    head = re.fullmatch(r"(\w+) (\w+) (the letter|\w+)(.*)",clause)
    if not head or head[2] not in forms:
        return None
    actor, verb, obj, tail = head.groups()
    markers={a["marker"]:a["name"] for a in verbs[forms[verb]]["arguments"]}
    tokens=tail.split()
    step=dict(actor=actor,verb=verb,object=obj)
    if len(tokens)%2:
        raise ValueError("expected argument marker and value")
    for marker,value in zip(tokens[::2],tokens[1::2]):
        if marker not in markers or markers[marker] in step:
            raise ValueError("unexpected or repeated argument")
        step[markers[marker]]=value
    return step


def invoke(definition, step, documents, actor_grants, primitive_grants, translations):
    """Stage the result locally. Only a completed pipeline publishes a document."""
    actor, source = step["actor"],step["object"]
    trace=[]
    text=None
    for op in definition["body"]:
        name=op["op"]
        if name=="read_text":
            authorized=("read",actor,source,None) in actor_grants
        else:
            arg=step[op["language"] if name=="lookup_translation" else op["output"]]
            authorized=(name,actor,source,arg) in primitive_grants
        if not authorized:
            return dict(status="denied",reason="missing permission",operation=name,trace=trace)
        if name=="read_text":
            text=documents[source]
        elif name=="lookup_translation":
            table=translations.get(arg,{})
            if text not in table:
                return dict(status="failed",reason="no registered translation",operation=name,trace=trace)
            text=table[text]
        else:
            if arg in documents:
                raise ValueError("output collision")
            trace.append(name)
            return dict(status="completed",trace=trace,result=dict(document=arg,source=source,text=text))
        trace.append(name)
    raise ValueError("incomplete pipeline")
