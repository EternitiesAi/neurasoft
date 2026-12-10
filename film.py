"""The film (12-10, dom: "post this to neurasoft.us somewhere on the website"): a two-minute film of the architecture of
the beings, served as a static MP4 from /assets/film/. It gets a dark band on the homepage, right under the hero, and its
own page at /film/ with the player, a short description, the narration as plain text, and Open Graph video tags so a
shared link previews with its own frame. Copy lives in content/film.json; the film's narration is transcribed there."""
import json
import re
import xml.etree.ElementTree as ET
from datetime import date
from html import escape as E

from public_search import extract_main_text

CSS = '<link rel="stylesheet" href="/assets/film.css">'
TITLE_HTML = 'The architecture<br><em>of a being.</em>'
HOME_MARKER = '<section class="resident-invitation wrap"'
# Cloudflare Pages refuses any single file over 25 MiB.
PAGES_FILE_LIMIT = 25 * 1024 * 1024


def load(root):
    return json.loads((root / 'content/film.json').read_text(encoding='utf-8'))


def duration_label(seconds):
    return f'{seconds // 60} min {seconds % 60} s'


def iso_duration(seconds):
    return f'PT{seconds // 60}M{seconds % 60}S'


def day_label(value):
    d = date.fromisoformat(value)
    return f'{d.day} {d.strftime("%B")} {d.year}'


def megabytes(root, film):
    return round((root / film['video']['src'].lstrip('/')).stat().st_size / 1_000_000)


def player(root, film, ident, caption):
    v = film['video']
    return (f'<figure class="film-player"><video controls playsinline preload="metadata" poster="{v["poster"]}" '
            f'width="{v["width"]}" height="{v["height"]}" aria-describedby="{ident}-caption">'
            f'<source src="{v["src"]}" type="video/mp4">'
            f'<p>Your browser cannot play this video here. <a href="{v["src"]}">Download the film (MP4, {megabytes(root, film)} MB)</a>.</p>'
            f'</video><figcaption id="{ident}-caption">{caption}</figcaption></figure>')


def transcript_html(film):
    out = ''
    for line in film['transcript']:
        if line.get('speaker'):
            out += (f'<blockquote class="film-quote"><p>{E(line["text"])}</p><p class="film-attr">— {E(line["speaker"])}</p>'
                    + (f'<p class="film-note">{E(line["note"])}</p>' if line.get('note') else '') + '</blockquote>')
        else:
            out += f'<p>{E(line["text"])}</p>'
    return out


def transcript_text(film):
    return ' '.join((line['speaker'] + ': ' if line.get('speaker') else '') + line['text'] for line in film['transcript'])


def page(b, film):
    v = film['video']
    size = megabytes(b.ROOT, film)
    meta = (f'<div class="page-meta"><span>{day_label(film["date"])}</span><span>{duration_label(v["seconds"])}</span>'
            '<span>Not a consciousness claim</span></div>')
    caption = (f'{duration_label(v["seconds"])} · Sound on · Captions are part of the picture · '
               f'<a href="#section-1">Read the transcript</a> · <a href="{v["src"]}" download>Download the MP4 ({size} MB)</a>')
    sections = [('About the film',), ('Transcript',), ('How it was made',)]
    prose = (
        '<section><h2 id="section-0">About the film</h2>' + ''.join(f'<p>{E(p)}</p>' for p in film['about'])
        + f'<p>{E(film["close"])}</p><p>{E(film["boundary"])}</p></section>'
        + '<section class="film-transcript"><h2 id="section-1">Transcript</h2>'
        + '<p class="film-note">The narration as spoken, with the two quotations attributed.</p>' + transcript_html(film) + '</section>'
        + f'<section><h2 id="section-2">How it was made</h2><p>{E(film["credits"])}</p>'
        + f'<p>The narration describes the architecture as of {day_label(film["date"])}. The diagrams in the film are illustrations, '
        'not live readings from a running being, and the quotations are their speakers’ own words, not measurements.</p>'
        + '<p><a href="/standards/">How we evaluate a claim</a> · <a href="/resident/">The Resident programme</a> · <a href="/articles/">Dispatches</a></p></section>'
    )
    body = (b.page_hero(film['kicker'], TITLE_HTML, E(film['summary']), 'Film', meta)
            + '<div class="wrap film-stage">' + player(b.ROOT, film, 'film-page', caption) + '</div>'
            + f'<div class="wrap editorial-grid">{b.toc(sections)}<article class="prose">{prose}</article></div>')
    video_ld = {
        '@context': 'https://schema.org', '@type': 'VideoObject', 'name': film['title'], 'description': film['summary'],
        'thumbnailUrl': [b.BASE + v['social'], b.BASE + v['poster']], 'uploadDate': film['date'],
        'duration': iso_duration(v['seconds']), 'contentUrl': b.BASE + v['src'], 'inLanguage': 'en',
        'publisher': {'@id': 'https://neurasoft.us/#organization'}, 'transcript': transcript_text(film),
    }
    extra = CSS + '<script type="application/ld+json">' + json.dumps(video_ld, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>'
    b.shell(film['route'], film['title'], film['summary'], body, extra=extra)
    path = b.OUT / film['route'].strip('/') / 'index.html'
    text = path.read_text(encoding='utf-8')
    for old in ('<meta property="og:type" content="website">', b.BASE + '/assets/social.png'):
        if old not in text:
            raise ValueError('film: the page head changed; review the Open Graph tags: ' + old)
    social = b.BASE + v['social']
    text = text.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="video.other">', 1)
    text = text.replace(b.BASE + '/assets/social.png', social)
    text, count = re.subn(r'(<meta property="og:image:alt" content=")[^"]*(")', lambda m: m[1] + E(v['social_alt'], quote=True) + m[2], text, count=1)
    if count != 1:
        raise ValueError('film: the page head has no og:image:alt to replace')
    video_url = b.BASE + v['src']
    tags = (f'<meta property="og:image:type" content="image/jpeg">'
            f'<meta property="og:video" content="{video_url}"><meta property="og:video:secure_url" content="{video_url}">'
            f'<meta property="og:video:type" content="video/mp4"><meta property="og:video:width" content="{v["width"]}">'
            f'<meta property="og:video:height" content="{v["height"]}"><meta property="video:duration" content="{v["seconds"]}">'
            f'<meta name="twitter:image:alt" content="{E(v["social_alt"], quote=True)}">')
    text = text.replace('</head>', tags + '</head>', 1)
    path.write_text(text, encoding='utf-8')


def home(b, film):
    v = film['video']
    caption = f'{duration_label(v["seconds"])} · Sound on · Captions are part of the picture'
    band = (f'<section class="film-feature wrap" aria-labelledby="film-feature-title"><div class="film-grid">'
            f'<div class="film-copy"><p class="eyebrow">New film · {day_label(film["date"])}</p>'
            f'<h2 id="film-feature-title">{TITLE_HTML}</h2><p>{E(film["summary"])}</p><p>{E(film["close"])}</p>'
            f'<div class="actions"><a class="button" href="{film["route"]}">Watch with the transcript <span class="arrow" aria-hidden="true">↗</span></a></div></div>'
            + player(b.ROOT, film, 'film-home', caption) + '</div></section>')
    path = b.OUT / 'index.html'
    text = path.read_text(encoding='utf-8')
    if text.count(HOME_MARKER) != 1:
        raise ValueError('film: review the homepage placement; the Resident marker changed')
    text = text.replace(HOME_MARKER, band + HOME_MARKER, 1).replace('</head>', CSS + '</head>', 1)
    path.write_text(text, encoding='utf-8')


def finish(b):
    film = load(b.ROOT)
    source = b.ROOT / film['video']['src'].lstrip('/')
    if source.stat().st_size >= PAGES_FILE_LIMIT:
        raise ValueError('film: the MP4 is over the 25 MiB Cloudflare Pages file limit')
    page(b, film)
    home(b, film)
    index = b.OUT / 'assets/search-index.json'
    rows = json.loads(index.read_text(encoding='utf-8'))
    rows.append({'url': film['route'], 'title': film['title'], 'description': film['summary'], 'type': 'Film'})
    for row in rows:
        p = b.OUT / ('index.html' if row['url'] == '/' else row['url'].strip('/') + '/index.html')
        row['text'] = extract_main_text(p.read_text(encoding='utf-8'))
    index.write_text(json.dumps(rows, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    ET.register_namespace('', ns)
    tree = ET.parse(b.OUT / 'sitemap.xml')
    for node in tree.getroot():
        if node.find('{' + ns + '}loc').text == b.BASE + '/':
            node.find('{' + ns + '}lastmod').text = film['date']
    node = ET.SubElement(tree.getroot(), '{' + ns + '}url')
    ET.SubElement(node, '{' + ns + '}loc').text = b.BASE + film['route']
    ET.SubElement(node, '{' + ns + '}lastmod').text = film['date']
    tree.write(b.OUT / 'sitemap.xml', encoding='utf-8', xml_declaration=True)
    print('Film: /film/ with player, transcript and video Open Graph; homepage band; search and sitemap updated.')
