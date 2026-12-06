"""Render the complete tagged RC4 inventory as a static, navigable site page."""
from argparse import ArgumentParser
from html import escape
from pathlib import Path
from posixpath import normpath
import re
from subprocess import check_output
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TAGGED = "8850fe17c86736ea3f61d2dd7bb830a15ae87021"
REPO = "https://github.com/alankarkhara/Sanskrit-Computational-Language"
BLOB = f"{REPO}/blob/{TAGGED}/"
SOURCE = "rc4/docs/RC4_RULE_AND_VOCABULARY_CATALOG.md"
OUT = ROOT / "docs/rule-catalog/index.html"
TOKEN = re.compile(r"`([^`]+)`|\[([^\]]+)\]\(([^\s)]+)\)|\*\*([^*]+)\*\*")

def inline(s):
    def token(m):
        code, label, url, bold = m.groups()
        if code is not None:
            return f"<code>{escape(code)}</code>"
        if bold is not None:
            return f"<strong>{escape(bold)}</strong>"
        if not urlsplit(url).scheme and not url.startswith("/"):
            u = urlsplit(url)
            f = normpath(f"rc4/docs/{u.path}")
            if not f.startswith("rc4/") or u.query:
                raise ValueError(url)
            url = BLOB + quote(f) + (f"#{u.fragment}" if u.fragment else "")
        elif urlsplit(url).scheme != "https" or urlsplit(url).hostname not in {"gretil.sub.uni-goettingen.de"}:
            raise ValueError(url)
        return f'<a href="{escape(url,quote=True)}">{escape(label)}</a>'
    out, cursor = [], 0
    for m in TOKEN.finditer(s):
        out += [escape(s[cursor:m.start()]), token(m)]
        cursor = m.end()
    return "".join(out) + escape(s[cursor:])

def cells(line):
    return [x.strip() for x in line.strip().strip("|").split("|")]

SECTIONS = [
    ("panini","Pāṇinian references surfaced by the RC4 source"),
    ("inherited-grammar","Inherited classical registry and derivation paths"),
    ("native","Native SCL rules"),
    ("rc4-predicates","RC4 library: [source](../language/rc4_rules.scl)"),
    ("inherited-rc3","Inherited RC3 library: [source](../language/rc3_rules.scl)"),
    ("implementation","RC4 implementation file index"),
    ("workflow-vocabulary","Workflow vocabulary"),
    ("math-vocabulary","Mathematics and computation vocabulary"),
]
CAPTIONS = {
    "panini":["RC4’s literal references, source locations and usage notes"],
    "inherited-grammar":["Inherited registry entries with declared implementation or scope"],
    "rc4-predicates":["RC4 native predicates and contrast vectors"],
    "inherited-rc3":["Inherited native RC3 predicates"],
    "implementation":["RC4 implementation files and their supported scope"],
    "workflow-vocabulary":["Workflow surface forms","Workflow nouns and phrases"],
    "math-vocabulary":["Math and computation terms and import requirements"],
}
LEVELS = {
    "bounded_executable":"Bounded executable",
    "bounded_recognizer":"Bounded recognizer",
    "context_only":"Context only",
    "dependency_only":"Dependency only",
}

def render(markdown):
    starts = list(re.finditer(r"^#{2,3} ([^\n]+)$", markdown, re.MULTILINE))
    assert [m[1] for m in starts] == [title for _, title in SECTIONS]
    html, totals = [], {}
    for (sid,title), m, end in zip(SECTIONS, starts, [x.start() for x in starts[1:]]+[len(markdown)]):
        html.append(f'<section id="{sid}" class="inventory" aria-labelledby="{sid}-title"><h2 id="{sid}-title">{inline(title)}</h2>')
        content = markdown[m.end():end].strip()
        blocks = re.split(r"\n\s*\n", content)
        tab_no = 0
        for block in blocks:
            if not block.startswith("|"):
                html.append(f"<p>{inline(' '.join(block.splitlines()))}</p>")
                continue
            lines = block.splitlines()
            heads = cells(lines[0])
            assert all(re.fullmatch(r":?-+:?", x) for x in cells(lines[1]))
            data = [cells(x) for x in lines[2:]]
            assert all(len(row)==len(heads) for row in data),sid
            totals[(sid,tab_no)] = data
            caption = CAPTIONS[sid][tab_no]
            tab_no += 1
            html.append(f'<div class="tablewrap" tabindex="0" role="region" aria-label="{escape(caption,quote=True)}"><table><caption>{escape(caption)}</caption><thead><tr>')
            html.extend(f'<th scope="col">{inline(h)}</th>' for h in heads)
            html.append("</tr></thead><tbody>")
            for row in data:
                attr = ""
                if sid == "rc4-predicates":
                    name = row[0].lstrip("`").split("(")[0]
                    assert re.fullmatch(r"[a-z_]+",name)
                    attr = f' id="predicate-{name}"'
                html.append(f"<tr{attr}>")
                for i, cell in enumerate(row):
                    fmt = inline(cell)
                    key = cell.partition(":")[0]
                    if sid == "inherited-grammar" and i == 2 and key in LEVELS:
                        fmt = f'<span class="level">{LEVELS[key]}</span> {inline(cell.partition(":")[2].strip())}'
                    label = escape(heads[i],quote=True)
                    if i == 0:
                        html.append(f'<th scope="row" data-label="{label}">{fmt}</th>')
                    else:
                        html.append(f'<td data-label="{label}">{fmt}</td>')
                html.append("</tr>")
            html.append("</tbody></table></div>")
        assert tab_no == len(CAPTIONS.get(sid, [])), sid
        html.append("</section>")
    refs = len(set(row[0] for row in totals[("panini",0)]))
    predicates = totals[("rc4-predicates",0)]
    contrasts = sum(int(row[2]) for row in predicates)
    assert (refs, len(predicates), contrasts) == (53,29,102)
    return "\n".join(html), (refs,len(predicates),contrasts,sum(map(len,totals.values())))

def page(tables, figures):
    refs, preds, vectors, rows = figures
    return f'''<!doctype html>
<!-- Generated by website_tools/generate_rc4_rule_catalog.py from pinned RC4. -->
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="Browse the pinned SCL RC4 Pāṇinian rule references, native predicates, test evidence, and vocabulary.">
<title>Rule Catalog | Sanskrit Computational Language</title>
<link rel="icon" href="../scl-logo.jpg" type="image/jpeg">
<link rel="stylesheet" href="../simulator/simulator.css?v=20261206-guide1">
<link rel="stylesheet" href="catalog.css?v=20261206-1">
<script src="catalog.js?v=20261206-1" defer></script>
</head>
<body><a class="skip" href="#main">Skip to the catalog</a>
<header class="wrap top"><a class="site-brand" href="../"><img src="../scl-logo.jpg" width="44" height="44" alt=""><span>Sanskrit Computational Language</span></a>
<nav aria-label="Project links"><a href="../simulator/">Try the simulator</a><a href="{REPO}/releases/tag/v1.0.0-rc.4">Release notes</a><a href="{BLOB}{SOURCE}">Source catalog</a></nav></header>
<main id="main">
<section class="hero" aria-labelledby="page-title"><div class="wrap">
<p class="eyebrow"><span class="gold-dot" aria-hidden="true"></span> SCL · v1.0.0-rc.4 · technical reference</p>
<h1 id="page-title">Rule Catalog</h1><p class="lede">See what Pāṇinian grammar contributes, what SCL adds, and where the implementation and tests live.</p>
<div class="safety-tags" aria-label="RC4 catalog counts"><span>{refs} distinct Pāṇinian references</span><span>{preds} native RC4 predicates</span><span>{vectors} predicate contrast vectors</span></div>
<div class="hero-links"><a href="#panini">Pāṇinian references</a><a href="#rc4-predicates">SCL extensions</a><a href="../simulator/#guide">Worked simulator cases</a></div>
</div></section>
<div class="wrap stage">
<section aria-labelledby="read-title" class="panel read"><h2 id="read-title">Read the counts correctly</h2><p><strong>{refs} sūtra references does not mean {refs} fully implemented sūtras.</strong> The RC4 reference inventory mixes executable subcases, interpretation evidence, exceptions and dependencies. Its source notes explain the scope; inherited registry entries are shown separately below. The {preds} count covers native RC4 predicates, not every RC4 extension or inherited SCL rule.</p>
<dl class="legend"><div><dt>Bounded executable</dt><dd>Runs for the stated fragment and conditions.</dd></div><div><dt>Bounded recognizer</dt><dd>Checks supplied premises rather than deriving them.</dd></div><div><dt>Context or dependency</dt><dd>Documents supporting context without asserting a stand-alone implementation.</dd></div><div><dt>Native SCL predicate</dt><dd>Makes an SCL decision explicit; it is not a historical sūtra or an approval.</dd></div></dl>
<p><a href="#inherited-grammar">Inherited grammar registry</a> · <a href="{BLOB}rc4/validation_rc4/predicate_contrasts.py">Predicate contrast tests</a> · <a href="#implementation">Implementation file index</a></p></section>
<section class="guide-cards" aria-labelledby="try-title"><h2 id="try-title">Three distinctions to try</h2><div class="lessons">
<article><h3><a href="#predicate-fits_window">Deadline scope</a></h3><p>Applying 18:00 UTC to both steps makes an 18:15 read conflict. Applying it to the share only does not move the read.</p></article>
<article><h3><a href="#predicate-unique_binding">Object identity</a></h3><p>Identical text does not identify a document. Select an exact ID and compare the last step in the two reviewed plans.</p></article>
<article><h3><a href="#predicate-required_status">Verified success</a></h3><p>Scheduled order does not prove the earlier action succeeded. Compare both readings in the simulator.</p></article>
</div><p><a href="../simulator/#guide">Follow the six simulator runs</a>. A reviewable plan is not approval or execution.</p></section>
<div class="panel filter" id="catalog-filter" hidden><label for="catalog-query">Find a rule, sūtra number, or vocabulary term</label><div class="searchbar"><input id="catalog-query" type="search" placeholder="Try 6.1.77, required_status, or paṭhati"><button type="button" id="catalog-clear">Clear</button></div><p id="catalog-status" role="status" aria-live="polite">{rows} entries across all tables</p></div>
<nav class="contents" aria-label="Catalog sections"><a href="#panini">Pāṇinian references</a><a href="#inherited-grammar">Inherited grammar</a><a href="#rc4-predicates">RC4 predicates</a><a href="#inherited-rc3">Inherited SCL</a><a href="#implementation">Source files</a><a href="#workflow-vocabulary">Workflow vocabulary</a><a href="#math-vocabulary">Math vocabulary</a></nav>
{tables}
<section class="method" aria-labelledby="provenance-title"><h2 id="provenance-title">Version and provenance</h2><p>This page is generated from the <a href="{BLOB}{SOURCE}">tagged Markdown inventory</a> at commit <code>{TAGGED}</code>. Regenerate it with <code>python -B website_tools/generate_rc4_rule_catalog.py</code>; use <code>--check</code> to detect drift. Cite the <a href="https://doi.org/10.5281/zenodo.24884508">RC4 archive</a> when reporting results.</p></section>
</div></main><footer><div class="wrap">Sanskrit Computational Language · Natural Philosophy Research Centre <a href="../">Project home</a></div></footer></body></html>
'''

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    markdown = check_output(["git","show",f"{TAGGED}:{SOURCE}"],cwd=ROOT).decode()
    inventory, counts = render(markdown)
    generated = page(inventory,counts)
    if args.check:
        if OUT.read_text(encoding="utf-8") != generated:
            raise SystemExit("Website catalog has drifted from the RC4 source")
    else:
        OUT.write_text(generated,encoding="utf-8")
    print(f"Verified {counts[0]} sūtra references, {counts[1]} RC4 predicates, {counts[2]} contrast vectors and {counts[3]} rendered inventory rows.")

if __name__ == "__main__":
    main()
