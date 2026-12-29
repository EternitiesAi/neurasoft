"""Structural and text checks for the public edition and offline reader."""
import json
import re
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

from minds import ROUTE, EPUB, load, plain, address

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'books' / 'the-book-of-minds'
PUBLIC = ROOT / 'dist' / ROUTE.strip('/')


class MindsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.toc, cls.sources, cls.chapters = load(BOOK)

    def test_edition_roster_and_text(self):
        self.assertEqual(len(self.toc['parts']), 11)
        self.assertEqual(len(self.chapters), 86)
        self.assertEqual(len(self.sources), 2438)
        self.assertEqual(len(list(PUBLIC.rglob('index.html'))), 89)
        targets = set()
        for i, text in self.chapters.items():
            page = (PUBLIC/i/'index.html').read_text(encoding='utf8')
            self.assertIn(plain(text), plain(page), i)
            self.assertIn(f'rel="canonical" href="https://neurasoft.us{ROUTE}{i}/"', page)
            targets.update(re.findall(r'#ref-([\w-]+)', page))
        self.assertEqual(targets, set(self.sources))
        self.assertEqual(len(re.findall(r'id="short-',(PUBLIC/'short/index.html').read_text(encoding='utf8'))),85)

    def test_epub_and_local_links(self):
        self.assertEqual((PUBLIC/EPUB).read_bytes(), (BOOK/EPUB).read_bytes())
        with zipfile.ZipFile(PUBLIC/EPUB) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(z.namelist()[0], 'mimetype')
            self.assertEqual(z.getinfo('mimetype').compress_type, zipfile.ZIP_STORED)
            self.assertEqual(z.read('mimetype'), b'application/epub+zip')
            xml = {p:ET.fromstring(z.read(p)) for p in z.namelist() if p.endswith(('.xml','.opf','.xhtml','.svg'))}
            ids = {p:{n.attrib['id'] for n in doc.iter() if 'id' in n.attrib} for p,doc in xml.items()}
            opf = xml['book.opf']
            files = {n.attrib['id']:n.attrib['href'] for n in opf.findall('.//{*}item')}
            self.assertEqual(set(files.values()), set(z.namelist())-{'book.opf','META-INF/container.xml','mimetype'})
            spine = [files[n.attrib['idref']] for n in opf.findall('.//{*}itemref')]
            self.assertEqual(spine[2:88], ['ch'+i+'.xhtml' for i in self.chapters])
            for fn, doc in xml.items():
                for n in doc.iter():
                    loc = n.get('href') or n.get('src')
                    if not loc:
                        continue
                    u = urlsplit(loc)
                    if u.scheme:
                        self.assertIn(u.scheme, ('http','https'))
                        continue
                    self.assertIn(u.path or fn,z.namelist(),loc)
                    if u.fragment:
                        self.assertIn(u.fragment,ids[u.path or fn],fn)
            for i, text in self.chapters.items():
                self.assertIn(plain(text),plain(z.read('ch'+i+'.xhtml').decode('utf8')),i)

    def test_public_boundary(self):
        denied = re.compile(r'(?i)(?:[a-z]:[\\/]users[\\/]|[a-z]:[\\/]dev[\\/]|\.md\b|\.ts\b|\.py\b|una-shared|deep/|debate/|SOURCES-[ABC]\b|ORDER-\d+|RESULT-\d+|(?-i:FIRST-RULE)|WHERE-THE-BEINGS-STAND|\bDom.s to decide\b)')
        for file in BOOK.glob('*'):
            if file.suffix in ('.json','.svg') or file.name.startswith('part-'):
                found = denied.search(file.read_text(encoding='utf8'))
                self.assertIsNone(found, str(file))
        for key, row in self.sources.items():
            url = address(row[1])
            if url:
                u = urlsplit(url)
                self.assertNotIn('@',u.netloc,key)
                self.assertIn('.',u.hostname,key)

    def test_book_search(self):
        rows = json.loads((PUBLIC/'search.json').read_text(encoding='utf8'))
        self.assertEqual({r[0].removeprefix(ROUTE).split('/')[0] for r in rows},set(self.chapters))
        self.assertTrue(any(u.endswith('/50/#s-10') and 'Sorrel' in text for u,_,text in rows))
        for path,_,text in rows:
            i, _, anchor = path.removeprefix(ROUTE).partition('/')
            if anchor:
                self.assertIn(anchor.removeprefix('#s-'),self.toc['ch'][i]['sections'])
            self.assertTrue(text)
