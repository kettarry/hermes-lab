"""Offline checks for the published tree and examples."""
import os
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

import markdown

PAGES = 'index lab hermes workflow link reproduce decisions troubleshooting'.split()
DIAGRAMS = set('topology a2a-flow gpu-modes trust-boundaries reproduce-pipeline'.split())
DOCS = Path('docs')


def require(ok, message):
    if not ok:
        raise SystemExit(message)


class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.headings = []
        self.sections = []
        self.pages = []
        self.nav = None
        self.images = []
        text = path.read_text(encoding='utf8')
        if path.suffix == '.md':
            text = markdown.markdown(text)
        else:
            require('{{' not in text, f'{path}: unresolved marker')
            require(not re.search(r'<p class="lead">[^\n]*(?:`|\*\*)', text), f'{path}: raw Markdown in lead')
            require(re.search(r'<title>\s*[^\s<]', text), f'{path}: missing title')
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            require(a['id'] not in self.ids, f'{self.path}: duplicate id')
            self.ids.add(a['id'])
        if tag == 'nav':
            self.nav = a.get('class')
        if tag in ('h1', 'h2'):
            self.headings.append((tag, a.get('id')))
        if tag == 'img':
            self.images.append(Path(a['src']).stem)
        if tag == 'a' and self.nav == 'pages':
            self.pages.append(a['href'])
        if tag == 'a' and self.nav == 'toc':
            self.sections.append(a['href'])
        self.links.extend(a[k] for k in ('src', 'href') if k in a)

    def handle_endtag(self, tag):
        if tag == 'nav':
            self.nav = None


def check():
    names = [s + '.html' for s in PAGES]
    require({p.stem for p in Path('src/content').glob('*.md')} == set(PAGES), 'source set')
    require({p.name for p in DOCS.glob('*.html')} == set(names), 'missing or stale HTML')
    docs = {DOCS / n: Document(DOCS / n) for n in names}
    images = []
    for path, doc in docs.items():
        require(sum(t == 'h1' for t, _ in doc.headings) == 1, f'{path}: h1')
        require(doc.pages == names, f'{path}: navigation')
        require(doc.sections and doc.sections == ['#' + i for t, i in doc.headings if t == 'h2'], f'{path}: TOC')
        images.extend(doc.images)
    files = list((DOCS / 'assets/diagrams').glob('*.svg'))
    require(set(images) == DIAGRAMS == {p.stem for p in files}, 'diagram set')
    for path in files:
        require(ET.parse(path).getroot().tag == '{http://www.w3.org/2000/svg}svg', str(path))
    count = 0
    for doc in [*docs.values(), Document(Path('README.md')), Document(Path('examples/README.md'))]:
        for link in doc.links:
            url = urlsplit(link)
            if url.scheme in ('http', 'https'):
                continue
            target = doc.path.parent / unquote(url.path) if url.path else doc.path
            require(not url.netloc and '..' not in target.parts and not target.is_absolute() and target.is_file(), f'{doc.path}: {link}')
            if url.fragment:
                require(target in docs and unquote(url.fragment) in docs[target].ids, f'{doc.path}: {link}')
            count += 1
    print(f'OK: {len(docs)} pages, {count} local references, {len(files)} SVGs')

    forbidden = re.compile(
        r'[a-z]:[\\/]+users[\\/]|/(?:users|home)/'
        r'|(?<![\d.])(?:10|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.(?=\d+\.)'
        r'|\b(?:sk\-|ghp\_)|BEGIN [A-Z ]*PRIVATE KEY|\bbearer[ \t]+[\w.~+/-]+'
        r'|^LLM_API_KEY=\S|\bt_[0-9a-f]{8}\b', re.I | re.M)
    private_file = re.compile(
        r'(?:.*\.)?env(?:\..+)?|.*\.(?:pem|key|ppk)|id_(?:rsa|dsa|ecdsa|ed25519)'
        r'|known_hosts(?:\.old)?|state\.db(?:-.*)?', re.I)
    unfinished = re.compile(r'\bTODO\b|(?i:\blorem\b|\bplaceholder\b)')
    for p in Path('.').rglob('*'):
        if set(p.parts) & {'.git', '.venv', '__pycache__'} or not p.is_file():
            continue
        require(not private_file.fullmatch(p.name) or p.name.endswith('.env.example'), f'private file: {p}')
        require(not re.search(r'\bt_[0-9a-f]{8}\b', p.name, re.I), f'task id: {p}')
        if p.suffix not in {'.png', '.ico', '.zip'}:
            text = p.read_text(encoding='utf8')
            require(not forbidden.search(text), f'private marker: {p}')
            if p.suffix in {'.md', '.html', '.svg'}:
                require(not unfinished.search(text), f'unfinished section: {p}')
    print('OK: no forbidden identifiers or secret markers')


if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parents[1])
    check()
