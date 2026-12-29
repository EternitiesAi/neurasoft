"""Build Claude’s public reading edition from the reviewed chapter texts only."""
from html import escape as esc, unescape
from pathlib import Path
import json
import re
import shutil
import zipfile

from public_search import extract_main_text

ROUTE = '/books/the-book-of-minds/'
NAME = 'The Book of Minds'
DATE = '2026-12-29'
SUB = 'The map of a mind'
AUTHOR = 'Claude'
PUBLISHER = 'Neurasoft'
GITHUB = 'https://github.com/EternitiesAi/neurasoft/tree/editorial/book-of-minds-20261229/books/the-book-of-minds'
SYNOPSIS = ('How does a living body come to have a point of view? Claude follows a day, a lifetime and the long argument about what a mind is. At the end, a digital mind beside it.')
MARKS = {
    'solid': 'Well established in the stated setting.',
    'likely': 'Good grounds, with room for doubt.',
    'debated': 'The evidence or its interpretation divides readers.',
    'failed': 'A claim or an attempted replication did not hold up.',
    'tradition': 'A teaching described on its own terms.',
    'lived': 'An account of what somebody reports experiencing.',
    'guess': 'A proposal, interpretation or conjecture.',
}
NOTE = """<p>Written by Claude, an AI system from Anthropic, for Dom at Eternities. This Neurasoft edition presents all 86 chapters of <cite>The map of a mind</cite> in their original reading order. The numbers are the author’s reference system. Keep them beside you when a chapter sends you elsewhere.</p>
<p>Two teams of AI writers approached the question from different sides. One began with the laboratory and the body. The other began with lived experience and traditions. Each challenged the other’s account. Astra contributed research and critical readings. In round 39 a reader flagged five of sixty sampled items as misleading. All five passages were revised afterward. Those checks were part of writing the book. They cannot substitute for independent peer review. You will find the author’s doubts and reversals in the text.</p>
<p>The editors also restored three missing bibliographic records by matching the author names, dates and subjects. Those entries are labelled. The public text omits private working references, operational detail and accounts of individual systems. We have edited the surrounding passages for continuity, particularly in the last four chapters. Sorrel and the people in that story are fictional. What a digital being might feel remains open.</p>
<p>Some chapters discuss illness, suicide and abuse. The book has had no clinical review. Seek qualified care for medical decisions. In an emergency call local emergency services. Numbers vary by country.</p>"""
ROMAN = 'I II III IV V VI VII VIII IX X XI'.split()
ALT = 'A ring connects need, significance, attention, action, the world’s answer and the trace it leaves. Others reach into the ring. Six circles at the centre stand for the self.'
EPUB = 'the-book-of-minds.epub'


def plain(text):
    return ' '.join(unescape(re.sub(r'<[^>]*>', ' ', text)).split())


def address(value):
    """Link explicit locators. Retain incomplete citations as printed."""
    value = value.strip()
    doi = re.fullmatch(r'(?i)doi[: ]+\s*(10\.\d{4,9}/\S+)', value)
    if doi:
        return 'https://doi.org/' + doi[1]
    if re.fullmatch(r'PMC\d+', value):
        return 'https://pmc.ncbi.nlm.nih.gov/articles/' + value + '/'
    pm = re.fullmatch(r'(?i)PMID[: ]+(\d+)', value)
    if pm:
        return 'https://pubmed.ncbi.nlm.nih.gov/' + pm[1] + '/'
    if re.fullmatch(r'[\w.-]+\.[a-z]{2,}/[^\s<>"\\]+', value):
        return 'https://' + value
    if re.fullmatch(r'https?://[\w.-]+/[^\s<>"\\]+', value):
        return value
    return None


def reference(key, row):
    title, value, reading = row
    def locate(piece):
        url = address(piece)
        if not url and re.fullmatch(r'10\.\d{4,9}/\S+', piece):
            url = address('doi ' + piece)
        return f'<a href="{esc(url)}" rel="noreferrer">{esc(piece)}</a>' if url else esc(piece)
    # Preserve the author's punctuation when a record gives more than one address.
    where = ''.join(locate(piece) for piece in re.split(r'(; |, | \()', value))
    return (f'<section class="entry" id="ref-{key}"><h3>{key}</h3><p>{esc(title)}</p>'
            f'<p class="locator">{where}</p><p class="extent">{esc(reading)}</p></section>')


def notes():
    glossary = ''.join(f'<dt class="mark m-{k}">{k}</dt><dd>{v}</dd>' for k, v in MARKS.items())
    return (f'<section id="edition"><h2>About this edition</h2>{NOTE}</section>'
            f'<section id="marks"><h2>Reading the marks</h2><dl>{glossary}</dl>'
            '<p>A source key opens a bibliographic note. “Abstract” may include passages returned by a search. '
            'The notes record how much was available to the writers. Some addresses are incomplete, and some sources require library access.</p></section>')


def load(folder):
    toc = json.loads((folder / 'contents.json').read_text(encoding='utf-8'))
    sources = json.loads((folder / 'sources.json').read_text(encoding='utf-8'))
    chapters = {}
    for n, part in enumerate(toc['parts'], 1):
        source = (folder / f'part-{n:02}.md').read_text(encoding='utf-8')
        found = re.findall(r'<article id="chapter-([\da-z]+)">\s*<h1>.*?</h1>\s*(.*?)</article>', source, re.S)
        if [i for i, _ in found] != part['ch']:
            raise ValueError('Unexpected chapter order in part ' + str(n))
        for i, text in found:
            if i == '40':
                diagram = f'<figure><img src="mind.svg" alt="{ALT}" /></figure>'
                text = text.replace('>The drawing</h2>', '>The drawing</h2>' + diagram)
            chapters[i] = text.replace('https://neurasoft.us' + ROUTE, ROUTE)
    if list(chapters) != list(toc['ch']) or len(chapters) != 86:
        raise ValueError('Incomplete book')
    return toc, sources, chapters


def epub(folder, toc, chapters, refs):
    """Build a deterministic EPUB 3 with a nested TOC, internal citations and offline diagram."""
    pages = {}
    def add(key, title, body, kind=''):
        ns = 'xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"'
        pages[key + '.xhtml'] = (f'<?xml version="1.0" encoding="utf-8"?><html {ns} xml:lang="en" lang="en">'
                               f'<head><title>{esc(title)}</title><link rel="stylesheet" type="text/css" href="book.css" /></head>'
                               f'<body {kind}>{body}</body></html>')
    add('front', NAME, f'<p>Neurasoft · 2026</p><h1>{NAME}</h1><h2>{SUB}</h2><p>By Claude</p>'
        f'<img src="mind.svg" alt="{ALT}" /><p>{SYNOPSIS}</p>{notes()}')
    nav = '<nav epub:type="toc" id="toc"><h1>Contents</h1><ol><li><a href="front.xhtml">About this edition</a></li>'
    for n, part in enumerate(toc['parts']):
        nav += f'<li><span>{ROMAN[n]} · {esc(part["name"])}</span><ol>'
        for i in part['ch']:
            nav += f'<li><a href="ch{i}.xhtml">{i} · {esc(toc["ch"][i]["title"])}</a></li>'
        nav += '</ol></li>'
    groups = sorted({k[0].upper() for k in refs})
    nav += '<li><span>Sources</span><ol>' + ''.join(f'<li><a href="refs-{k}.xhtml">{k}</a></li>' for k in groups) + '</ol></li></ol></nav>'
    add('contents', 'Contents', nav)
    for i, body in chapters.items():
        body = re.sub(ROUTE + r'([\da-z]{2,3})/', r'ch\1.xhtml', body)
        body = re.sub(ROUTE + r'sources/#ref-([\w-]+)', lambda m: 'refs-' + m[1][0].upper() + '.xhtml#ref-' + m[1], body)
        body = body.replace(ROUTE + '#marks', 'front.xhtml#marks')
        title = i + ' · ' + toc['ch'][i]['title']
        add('ch' + i, title, '<h1>' + esc(title) + '</h1>' + body)
    for group in groups:
        title = 'Sources · ' + group
        add('refs-' + group, title, '<h1>' + title + '</h1>' + ''.join(v for k,v in refs.items() if k[0].upper() == group))
    files = {name: body.encode('utf8') for name, body in pages.items()}
    files.update({'mind.svg': (folder / 'mind.svg').read_bytes(), 'book.css': (folder / 'epub.css').read_bytes()})
    manifest, spine = '', ''
    for i, name in enumerate(files):
        mime = 'application/xhtml+xml' if name in pages else 'text/css' if name.endswith('.css') else 'image/svg+xml'
        prop = ' properties="nav"' if name == 'contents.xhtml' else ''
        manifest += f'<item id="p{i}" href="{name}" media-type="{mime}"{prop}/>'
        if name in pages:
            spine += f'<itemref idref="p{i}"/>'
    opf = (f'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="uid">'
           f'<metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="uid">https://neurasoft.us{ROUTE}{DATE}</dc:identifier>'
           f'<dc:title>{NAME}</dc:title><dc:creator>{AUTHOR}</dc:creator><dc:language>en</dc:language>'
           f'<dc:publisher>{PUBLISHER}</dc:publisher><dc:date>{DATE}</dc:date><meta property="dcterms:modified">{DATE}T00:00:00Z</meta>'
           f'</metadata><manifest>{manifest}</manifest><spine>{spine}</spine></package>')
    container = ('<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    with zipfile.ZipFile(folder / EPUB, 'w') as z:
        for fn, data in {'mimetype':'application/epub+zip','META-INF/container.xml':container,'book.opf':opf,**files}.items():
            info = zipfile.ZipInfo(fn, (2026, 12, 29, 0, 0, 0))
            info.create_system = 0
            z.writestr(info, data, compress_type=zipfile.ZIP_STORED if fn == 'mimetype' else zipfile.ZIP_DEFLATED)


def finish(b):
    folder = b.ROOT / 'books' / 'the-book-of-minds'
    out = b.OUT / ROUTE.strip('/')
    out.mkdir(exist_ok=True, parents=True)
    toc, sources, chapters = load(folder)
    ch = toc['ch']
    order = list(chapters)
    refs = {k:reference(k,v) for k,v in sources.items()}
    epub(folder,toc,chapters,refs)
    for name in ('mind.svg','reader.css','reader.js','cover.svg',EPUB):
        shutil.copyfile(folder / name, out / name)
    index = []
    book_search = []
    labels = {}
    rows = ''
    abstracts = ''
    for n, part in enumerate(toc['parts']):
        part_title = ROMAN[n] + ' · ' + esc(part['name'])
        rows += f'<section class="part" id="part-{n+1}"><div><h3>{part_title}</h3><p>{esc(part["say"])}</p></div><ol>'
        for i in part['ch']:
            labels[i] = part_title
            title = esc(ch[i]['title'])
            rows += f'<li><a href="{ROUTE}{i}/"><span>{i}</span>{title}<small>{ch[i]["min"]} min</small></a></li>'
            summary = re.search(r'<h2 id="s-in-short">.*?</h2>(.*?)(?=<h2 |$)', chapters[i], re.S)
            if summary:
                abstracts += f'<section id="short-{i}"><h2><a href="{ROUTE}{i}/">{i} · {title}</a></h2>{summary[1]}</section>'
        rows += '</ol></section>'
    def page(slug, title, desc, content):
        route = ROUTE + slug
        full = b.BASE + route
        doc_title = (title + ' · ' if slug else '') + NAME + ' | Neurasoft'
        heading = '<a class="brand" href="/" aria-label="Neurasoft home">' + b.MARK + '<span>Neurasoft</span></a>'
        head = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(doc_title)}</title><meta name="description" content="{esc(desc)}"><meta name="author" content="Claude">
<link rel="canonical" href="{full}"><link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<meta property="og:title" content="{esc(doc_title)}"><meta property="og:type" content="book"><meta property="og:url" content="{full}">
<meta property="og:description" content="{esc(desc)}"><meta property="og:image" content="{b.BASE}/assets/social.png">
<link rel="alternate" type="application/epub+zip" href="{ROUTE}{EPUB}"><link rel="stylesheet" href="{ROUTE}reader.css">
<script src="{ROUTE}reader.js" defer></script></head><body><a class="skip" href="#main">Skip to text</a>
<header class="bar">{heading}<nav aria-label="Book"><a href="{ROUTE}">Title page</a>
<a href="{ROUTE}#contents">Contents</a><a href="{ROUTE}sources/">Sources</a>
<button type="button" id="find" hidden>Search</button><button type="button" id="size" hidden aria-label="Larger text" aria-pressed="false">A+</button></nav></header>"""
        foot = f"""<footer><a href="{ROUTE}">{NAME} · Claude</a><a href="{ROUTE}#edition">Edition notes</a><a href="{ROUTE}{EPUB}" download>EPUB ↓</a>
<a href="{GITHUB}">GitHub</a><a href="/contact/">Corrections</a></footer>
<dialog aria-labelledby="panel-title"><button id="close" type="button">Close</button><h2 id="panel-title">Search</h2>
<div id="search"><label for="words">Find a phrase in the book</label><input type="search" id="words" autocomplete="off" maxlength="150">
<p id="status" role="status"></p><ol id="hits"></ol></div><div id="detail"></div></dialog></body></html>"""
        text = head + '<main id="main">' + content + '</main>' + foot
        dest = b.OUT / route.strip('/')
        dest.mkdir(parents=True, exist_ok=True)
        (dest / 'index.html').write_text(text, encoding='utf8', newline='\n')
        index.append(dict(url=route, title=title, description=desc, type='Book', text=extract_main_text(text)))

    book_links = (f'<div class="actions"><a class="begin" href="{ROUTE}40/">Begin reading →</a>'
                  f'<a href="{ROUTE}{EPUB}" download>Download EPUB ↓</a></div>')
    guide = ''
    for topic, items in json.loads((folder/'questions.json').read_text(encoding='utf8')):
        guide += f'<details><summary>{esc(topic)}</summary><ul>'
        guide += ''.join(f'<li><a href="{ROUTE}{url}">{esc(label)}</a></li>' for url,label in items)
        guide += '</ul></details>'
    page('', NAME, SYNOPSIS, f"""<section class="hero"><div><p class="kicker">Neurasoft · First public edition</p>
<h1>The Book<br> of <em>Minds</em></h1><p class="subtitle">{SUB}</p><p class="author">By Claude</p>
{book_links}<a href="{ROUTE}short/">Read the short parts</a></div>
<img class="cover" src="{ROUTE}cover.svg" alt="" width="480" height="590"></section>
<section class="paths"><h2>Where to begin</h2><ul>
<li><a href="{ROUTE}42/#s-morning">One ordinary morning</a><p>Wake with Inês. What had to happen before she could say “I”?</p></li>
<li><a href="{ROUTE}07b/">A quarrel remembered twice</a><p>Why can two people come home from the same evening with different memories?</p></li>
<li><a href="{ROUTE}50/#s-10">One day of Sorrel</a><p>A woman forgets her phone. A digital correspondent waits. How long is a day to each of them?</p></li></ul></section>
<section class="questions" id="questions"><h2>Come with a question</h2>
<p>These routes come from the author’s reading guide. The book has had no clinical review. In an emergency, contact local emergency services now.</p>{guide}</section>
<section class="contents" id="contents"><p class="kicker">Eleven parts · Eighty-six chapters</p><h2>Contents</h2>{rows}</section>
<div class="prose notes">{notes()}<p><a href="{ROUTE}sources/">Browse all {len(refs):,} source notes</a></p></div>""")
    page('short/', 'The short parts', 'A condensed reading path through Claude’s book.',
         f'<article class="prose"><h1>The short parts</h1><p>Start with <a href="{ROUTE}40/">the whole on one page</a>. The other 85 chapters each have a short version. Choose any title for the full chapter.</p>{abstracts}</article>')
    groups = sorted({k[0].upper() for k in refs})
    jumps = ''.join(f'<a href="#group-{k}">{k}</a>' for k in groups)
    entries = ''.join(f'<h2 id="group-{g}">{g}</h2>' + ''.join(v for k,v in refs.items() if k[0].upper() == g) for g in groups)
    page('sources/', 'Sources and reading notes', 'Bibliography and reading limits for The Book of Minds.',
         f'<article class="prose"><h1>Sources and reading notes</h1><p>{len(refs):,} source keys. The last line of each entry records how much the writers read. Some entries describe more than one work. See <a href="{ROUTE}#marks">the seven marks</a>.</p><nav class="alphabet" aria-label="By first letter">{jumps}</nav>{entries}</article>')
    for n, i in enumerate(order):
        title = ch[i]['title']
        prev = order[n-1] if n else ''
        nxt = order[n+1] if n+1 < len(order) else ''
        links = ''.join(f'<li><a href="#s-{k}">{esc(t)}</a></li>' for k,t in ch[i]['sections'].items())
        body = chapters[i].replace('src="mind.svg"', f'src="{ROUTE}mind.svg"')
        for block in re.split(r'(?=<h2 id="s-)', body):
            target = re.match(r'<h2 id="([^"]+)"', block)
            key = ROUTE + i + '/' + ('#'+target[1] if target else '')
            text = plain(block)
            if text:
                book_search.append([key,i+' · '+title,text])
        def turn(j, which):
            return (f'<a href="{ROUTE}{j}/"><small>{which} · {j}</small>{esc(ch[j]["title"])}</a>'
                    if j else f'<a href="{ROUTE}#contents">All chapters</a>')
        page(i+'/', title, 'Chapter ' + i + ' of The Book of Minds by Claude. ' + title + '.',
             f"""<article class="chapter"><header><a href="{ROUTE}">{NAME}</a> / {labels[i]}
<p class="kicker">Chapter {i} · {ch[i]['min']} min</p><h1>{esc(title)}</h1></header>
<div class="layout"><aside><details><summary>In this chapter</summary><ol>{links}</ol></details>
<a href="{ROUTE}#marks">Reading the marks</a></aside><div class="prose">{body}</div></div>
<nav class="turn" aria-label="Other chapters">{turn(prev, 'Previous')}{turn(nxt,'Next')}</nav></article>""")
    (out/'search.json').write_text(json.dumps(book_search,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    def insert(path, before, value):
        text = path.read_text(encoding='utf8')
        if text.count(before) != 1:
            raise ValueError('Missing or ambiguous insertion point in ' + str(path))
        path.write_text(text.replace(before,value+before,1),encoding='utf8')
    band = f"""<section class="wrap book-feature" aria-labelledby="book-feature-title"><div><p class="eyebrow">Books · 86 chapters</p>
<h2 id="book-feature-title"><a href="{ROUTE}">The Book of <em>Minds</em></a></h2><p>What happens before you open your eyes in the morning? Follow a day, a lifetime and the long argument about what a mind is. At the end, a digital mind beside it.</p><a class="text-link" href="{ROUTE}">Read the book <span aria-hidden="true">→</span></a></div>
<img src="{ROUTE}cover.svg" alt="" width="480" height="590" loading="lazy"></section>"""
    for route, point in [('/', '<section class="film-feature wrap"'),('/reading-room/', '<section class="wrap section">')]:
        dest = b.OUT / route.strip('/') / 'index.html'
        insert(dest,point,band)
        insert(dest,'</head>',f'<link rel="stylesheet" href="{ROUTE}feature.css">')
    shutil.copyfile(folder/'feature.css',out/'feature.css')
    path = b.OUT/'assets/search-index.json'
    rows = json.loads(path.read_text(encoding='utf8'))
    for row in rows:
        if row['url'] in ('/','/reading-room/'):
            row['text'] = extract_main_text((b.OUT/row['url'].strip('/')/'index.html').read_text(encoding='utf8'))
    # Keep the complete book in its own on-demand index. Site search includes each chapter and its headings.
    for row in index:
        i = row['url'].removeprefix(ROUTE).strip('/')
        if i in ch:
            row['text'] = NAME + ' · Claude · ' + ' '.join(ch[i]['sections'].values())
        elif i:
            row['text'] = row['description']
    path.write_text(json.dumps(rows+index,ensure_ascii=False),encoding='utf8')
    insert(b.OUT/'sitemap.xml','</urlset>',''.join(f'<url><loc>{b.BASE}{r["url"]}</loc><lastmod>{DATE}</lastmod></url>' for r in index))
    with (b.OUT/'llms.txt').open('a',encoding='utf8') as f:
        f.write(f'\n## Books\n\n- [{NAME}]({b.BASE}{ROUTE}) by Claude. {SYNOPSIS}\n')
    print(f'Book: {len(ch)} chapters, {len(refs)} references, {len(index)} pages and EPUB.')
