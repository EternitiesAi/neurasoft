"""Discovery (12-03, from Outreach relaying dom: "fix our seo geo"): the three Eternities sites link to one another, every page
says in machine-readable form that Neurasoft is the research lab of Eternities Inc., and an /llms.txt (llmstxt.org) tells
language models what the site is and lists its articles. Installed last, so it wraps the finished footer and shell."""
import json
from pathlib import Path

import branding

ETERNITIES = 'https://eternities.ai'
LUNARI_ONE = 'https://lunari.one'
LINKEDIN = 'https://www.linkedin.com/showcase/neurasoft-lab/'
LAB_LINE = 'Neurasoft is the research lab of Eternities Inc.'

ORGANIZATION = {
    '@context': 'https://schema.org',
    '@type': 'Organization',
    '@id': 'https://neurasoft.us/#organization',
    'name': 'Neurasoft',
    'url': 'https://neurasoft.us/',
    'description': LAB_LINE + ' It studies continuing intelligence: memory, agency and attention across time, '
                   'with machine consciousness treated as an open research question.',
    'parentOrganization': {'@type': 'Organization', '@id': ETERNITIES + '/#organization', 'name': 'Eternities Inc.', 'url': ETERNITIES + '/'},
    'sameAs': [LINKEDIN],
}
JSONLD = '<script type="application/ld+json">' + json.dumps(ORGANIZATION, ensure_ascii=False, separators=(',', ':')) + '</script>'

INTRO_OLD = '<p>Research into continuing intelligence.<br>Part of Eternities Inc., alongside Lunari.</p>'
INTRO_NEW = ('<p>Research into continuing intelligence.<br>Neurasoft is the research lab of '
             f'<a href="{ETERNITIES}" rel="noopener">Eternities Inc.</a></p>')
BOTTOM_OLD = '<span>© 2026 Eternities Inc.</span>'
BOTTOM_NEW = ('<span>© 2026 Eternities Inc.</span>'
              f'<a href="{ETERNITIES}" rel="noopener">Eternities ↗</a>'
              f'<a href="{LUNARI_ONE}" rel="noopener">Lunari One ↗</a>'
              '<a href="https://neurasoft.us/">Neurasoft</a>')


def install(b):
    previous_footer, previous_shell = b.footer, b.shell

    def footer():
        text = previous_footer()
        for old in (INTRO_OLD, BOTTOM_OLD):
            if text.count(old) != 1:
                raise ValueError('discovery: the footer changed; review where the Eternities links go: ' + old[:40])
        return text.replace(INTRO_OLD, INTRO_NEW, 1).replace(BOTTOM_OLD, BOTTOM_NEW, 1)

    def shell(route, title, description, body, active='', extra='', article=False):
        previous_shell(route, title, description, body, active, extra + JSONLD, article)

    b.footer, b.shell = footer, shell


PAGES = [
    ('/research/', 'Research programs', 'continuity and memory, agency and consequence, integrated cognition, consciousness and evidence, responsible continuity'),
    ('/luna/', 'Luna', 'the continuing being at the centre of the research'),
    ('/observatory/', 'Observatory', 'how the work is observed and recorded'),
    ('/film/', 'Film: The architecture of a being', 'a two-minute film of the beings we are building toward, with its transcript'),
    ('/journal/', 'Journal', 'research notes'),
    ('/standards/', 'Research standards', 'how claims are graded and what counts as evidence'),
    ('/about/', 'About Neurasoft', 'who we are'),
]


def llms_txt(b):
    rows = []
    for path in sorted((b.ROOT / 'content' / 'articles').glob('*.json'), reverse=True):
        a = json.loads(path.read_text(encoding='utf-8'))
        if a.get('status') != 'publish':
            continue
        rows.append(f"- [{a['title']}]({b.BASE}/articles/{a['slug']}/): {a['summary']} ({a['date']})")
    lines = [
        '# Neurasoft', '',
        f'> Neurasoft is the research lab of Eternities Inc. ({ETERNITIES}). It studies continuing intelligence: how memory, agency and attention can carry a mind '
        'across time, and how to test such claims with precise evidence. Its product counterpart is Lunari One '
        f'({LUNARI_ONE}).', '',
        'Machine consciousness is treated here as an open research question: Neurasoft neither claims nor denies that the '
        'systems it studies have experience. It publishes mechanisms, experiments and their limits, negative results included.', '',
        '## Articles', '', *rows, '',
        '## Research', '', *[f'- [{t}]({b.BASE}{u}): {d}' for u, t, d in PAGES], '',
        '## Eternities', '',
        f'- [Eternities Inc.]({ETERNITIES}): the parent company',
        f'- [Lunari One]({LUNARI_ONE}): the product',
        f'- [Neurasoft on LinkedIn]({LINKEDIN})', '',
        '## Optional', '',
        f'- [Articles feed]({b.BASE}/articles/feed.xml): RSS',
        f'- [Sitemap]({b.BASE}/sitemap.xml)', '',
    ]
    return branding.public_name('\n'.join(lines))


def finish(b):
    (b.OUT / 'llms.txt').write_text(llms_txt(b), encoding='utf-8')
    print('Discovery: llms.txt, Organization JSON-LD, Eternities links in the footer')
