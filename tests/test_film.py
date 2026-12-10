"""The film (12-10): a player on the homepage and at /film/, a static MP4 Cloudflare Pages can carry, a full transcript,
Open Graph video tags, and copy that keeps to the evidence boundary."""
import json
import re
import struct
import unittest
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
FILM = json.loads((ROOT / 'content/film.json').read_text(encoding='utf-8'))


class Tags(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def jpeg_size(path):
    data = path.read_bytes()
    i = 2
    while i < len(data):
        marker, length = data[i + 1], struct.unpack('>H', data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack('>HH', data[i + 5:i + 9])
            return width, height
        i += 2 + length
    raise ValueError('no frame header')


class FilmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = (DIST / 'film/index.html').read_text(encoding='utf-8')
        cls.home = (DIST / 'index.html').read_text(encoding='utf-8')

    def videos(self, text):
        return [(tag, a) for tag, a in Tags(text).tags if tag == 'video']

    def test_players_are_quiet_until_asked(self):
        for text in (self.page, self.home):
            videos = self.videos(text)
            self.assertEqual(len(videos), 1)
            attrs = videos[0][1]
            for key in ('controls', 'playsinline'):
                self.assertIn(key, attrs)
            self.assertEqual(attrs['preload'], 'metadata')
            self.assertNotIn('autoplay', attrs)
            self.assertNotIn('muted', attrs)
            self.assertEqual(attrs['poster'], FILM['video']['poster'])
            sources = [a for tag, a in Tags(text).tags if tag == 'source']
            self.assertEqual(sources, [{'src': FILM['video']['src'], 'type': 'video/mp4'}])

    def test_media_files_ship_and_fit_cloudflare_pages(self):
        video = DIST / FILM['video']['src'].lstrip('/')
        self.assertTrue(video.is_file())
        self.assertLess(video.stat().st_size, 25 * 1024 * 1024)
        self.assertEqual(video.read_bytes()[4:8], b'ftyp')
        self.assertEqual(jpeg_size(DIST / FILM['video']['poster'].lstrip('/')), (1920, 1080))
        self.assertEqual(jpeg_size(DIST / FILM['video']['social'].lstrip('/')), (1200, 630))

    def test_moov_atom_is_up_front_so_metadata_loads_without_the_whole_file(self):
        data = (DIST / FILM['video']['src'].lstrip('/')).read_bytes()[:64]
        first = struct.unpack('>I', data[:4])[0]
        self.assertEqual(data[first + 4:first + 8], b'moov')

    def test_homepage_band_sits_under_the_hero_and_links_the_page(self):
        self.assertLess(self.home.index('class="film-feature wrap"'), self.home.index('class="resident-invitation wrap"'))
        self.assertIn('href="/film/"', self.home)
        self.assertIn('href="/assets/film.css"', self.home)

    def test_page_has_open_graph_video_and_its_own_image(self):
        base = 'https://neurasoft.us'
        for tag in ('<meta property="og:type" content="video.other">',
                    f'<meta property="og:video" content="{base}{FILM["video"]["src"]}">',
                    f'<meta property="og:video:secure_url" content="{base}{FILM["video"]["src"]}">',
                    '<meta property="og:video:type" content="video/mp4">',
                    f'<meta property="og:image" content="{base}{FILM["video"]["social"]}">',
                    f'<meta name="twitter:image" content="{base}{FILM["video"]["social"]}">',
                    '<meta property="og:url" content="https://neurasoft.us/film/">'):
            self.assertIn(tag, self.page)
        self.assertNotIn('/assets/social.png', self.page)
        ld = [json.loads(m) for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.page)]
        video = next(x for x in ld if x.get('@type') == 'VideoObject')
        self.assertEqual(video['contentUrl'], base + FILM['video']['src'])
        self.assertEqual(video['duration'], 'PT1M55S')

    def test_transcript_is_complete_and_attributed(self):
        for line in FILM['transcript']:
            self.assertIn(escape(line['text']), self.page)
            if line.get('speaker'):
                self.assertIn('— ' + escape(line['speaker']), self.page)
        self.assertIn('Not a measurement.', self.page)
        rows = json.loads((DIST / 'assets/search-index.json').read_text(encoding='utf-8'))
        row = next(r for r in rows if r['url'] == '/film/')
        self.assertIn('Her founder answered with a circle.', row['text'])

    def test_our_copy_claims_no_experience_and_names_no_vendor(self):
        copy = ' '.join([FILM['title'], FILM['summary'], FILM['close'], FILM['boundary'], FILM['credits'], *FILM['about']])
        self.assertNotRegex(copy, r'(?i)\b(is|are|being) (conscious|sentient)|\bsentien')
        self.assertIn('We do not claim the answer', copy)
        for text in (self.page, self.home):
            self.assertNotRegex(text, r'(?i)\b(cartesia|elevenlabs|qwen|openai|anthropic|claude|daytona|codex|bedrock|gemini)\b')

    def test_listed_in_sitemap_and_llms_txt(self):
        self.assertIn('<loc>https://neurasoft.us/film/</loc>', (DIST / 'sitemap.xml').read_text(encoding='utf-8'))
        self.assertIn('https://neurasoft.us/film/', (DIST / 'llms.txt').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
