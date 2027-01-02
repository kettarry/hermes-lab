"""Build the bilingual journal from a single ordered catalog and trusted Markdown."""
from datetime import date
import json
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urlsplit

from markdown import Markdown


SRC = Path(__file__).resolve().parent
LANGUAGES = ('en', 'ru')
EXTRAS = ('later', 'sources')
NUMBER = re.compile(r'\{number:([a-z0-9-]+)\}')


def template(name, values):
    text = (SRC / 'templates' / f'{name}.html').read_text(encoding='utf8')
    return re.sub(r'\{\{(\w+)\}\}', lambda m: values[m[1]], text)


def url(slug, lang):
    suffix = '.ru.html' if lang == 'ru' else '.html'
    return slug + suffix


def plain(html):
    text = re.sub(r'<!--.*?-->|<[^>]+>', ' ', html, flags=re.S)
    return ' '.join(unescape(text).split())


class RecipeLinks(HTMLParser):
    """Check the label of each link before replacing catalog references."""

    def __init__(self, source, numbers):
        super().__init__()
        self.source = source
        self.numbers = numbers
        self.target = None
        self.label = []

    def handle_starttag(self, tag, attrs):
        if tag == 'a':
            path = urlsplit(dict(attrs).get('href', '')).path
            self.target = re.fullmatch(r'(?:\./)?recipe-([a-z0-9-]+)(?:\.ru)?\.html', path)
            self.label.clear()

    def handle_data(self, data):
        if self.target:
            self.label.append(data)

    def handle_endtag(self, tag):
        if tag != 'a' or not self.target:
            return
        slug = self.target[1]
        self.target = None
        label = ''.join(self.label).strip()
        if (any(ref != slug for ref in NUMBER.findall(label))
                or (label.isdecimal() and label != self.numbers.get(slug))):
            raise ValueError(f'Incorrect recipe number {label} for {slug} in {self.source}')


def read_article(folder, slug, lang, numbers):
    source = SRC / folder / slug / f'{lang}.md'
    if not source.is_file():
        raise ValueError(f'Missing translation: {source}')
    raw = source.read_text(encoding='utf8').strip()
    title, _, body = raw.partition('\n\n')
    html = Markdown(extensions=['tables', 'fenced_code', 'attr_list']).convert(body)
    if not title.startswith('# ') or '\n' in title or not title[2:].strip() or not plain(html):
        raise ValueError(f'Expected a title and body in {source}')
    links = RecipeLinks(source, numbers)
    links.feed(html)
    links.close()
    html = NUMBER.sub(lambda m: numbers[m[1]], html)
    if lang == 'ru':
        html = re.sub(r'href="(recipe-[a-z0-9-]+|sources|later|index)\.html([?#"])',
                      r'href="\1.ru.html\2', html)
    return title[2:].strip(), html


def load_catalog():
    groups = json.loads((SRC / 'catalog.json').read_text(encoding='utf8'))
    recipes = {}
    for group in groups:
        if not group['recipes'] or any(not group[lang].strip() for lang in LANGUAGES):
            raise ValueError('Expected a named section with recipes')
        for item in group['recipes']:
            slug = item['slug']
            if (not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug)
                    or slug in recipes or slug in EXTRAS):
                raise ValueError(f'Invalid or duplicate slug: {slug}')
            try:
                checked = date.fromisoformat(item['checked'])
            except (TypeError, ValueError) as error:
                raise ValueError(f'Invalid review date: {slug}') from error
            if checked.isoformat() != item['checked'] or not item['hermes'].strip():
                raise ValueError(f'Check review date and version: {slug}')
            recipes[slug] = item, group
    folders = {p.name for p in (SRC / 'recipes').iterdir() if p.is_dir()}
    if folders != set(recipes):
        raise ValueError(f'Catalog and recipe folders differ: {sorted(folders ^ set(recipes))}')
    for slug, (item, _) in recipes.items():
        if item['related'] == slug or item['related'] not in recipes:
            raise ValueError(f'Invalid related recipe for {slug}')
    numbers = {slug: f'{i:02}' for i, slug in enumerate(recipes, 1)}
    articles = {lang: {} for lang in LANGUAGES}
    for lang in LANGUAGES:
        for slug in recipes:
            articles[lang]['recipe-' + slug] = read_article('recipes', slug, lang, numbers)
        for slug in EXTRAS:
            articles[lang][slug] = read_article('pages', slug, lang, numbers)
    return groups, recipes, numbers, articles


def cover(labels, lang, catalog, old_ids):
    groups, recipes, numbers, articles = catalog
    titles = {slug: escape(articles[lang]['recipe-' + slug][0]) for slug in recipes}
    rows = []
    for group in groups:
        rows.append(f'<div class="group"><h2>{escape(group[lang])}</h2><div>')
        for item in group['recipes']:
            slug = item['slug']
            key = 'recipe-' + slug
            terms = [slug, item.get('keywords', '')]
            for locale in LANGUAGES:
                title, html = articles[locale][key]
                commands = re.findall(r'<code[^>]*>(.*?)</code>', html, re.S)
                terms.extend([group[locale], title, plain(' '.join(commands))])
            search = escape(' '.join(' '.join(terms).split()))
            rows.append(f'<a class="entry" href="{url(key, lang)}" data-find="{search}">'
                        f'<span class="idx">{numbers[slug]}</span>'
                        f'<span class="name">{titles[slug]}</span></a>')
        rows.append('</div></div>')
    picks = [f'<a href="{url("recipe-" + slug, lang)}"><span>{titles[slug]}</span></a>'
             for slug in ('check-draft', 'parallel', 'empty')]
    legacy = [f'<a id="{i}" href="archive.html#{i}">{labels["archive"]} →</a>' for i in old_ids]
    return template('cover', dict(labels, count=str(len(recipes)), rows='\n'.join(rows),
                                  headline=titles['handoff'], featured=url('recipe-handoff', lang),
                                  picks='\n'.join(picks), legacy='\n'.join(legacy)))


def article(labels, key, lang, catalog):
    _, recipes, numbers, articles = catalog
    slug = key.removeprefix('recipe-')
    section = labels['journal']
    meta = related = ''
    if key.startswith('recipe-'):
        item, group = recipes[slug]
        section = escape(group[lang]) + '   /   ' + numbers[slug]
        checked = escape(item['checked'])
        meta = (f'<p class="stamp">{labels["reviewed"]} <time datetime="{checked}">{checked}</time>'
                f' · Hermes Agent {escape(item["hermes"])}</p>')
        target = 'recipe-' + item['related']
        related = (f'<a class="related" href="{url(target, lang)}">{labels["related_label"]}: '
                   f'{escape(articles[lang][target][0])} →</a>')
    end = labels['home'] if key == 'sources' else labels['sources']
    end_label = labels['journal'] if key == 'sources' else labels['refs']
    return template('article', dict(labels, key=key, section=section, meta=meta, related=related,
                                    text=articles[lang][key][1], end=end, end_label=end_label + ' →'))


def journal(old_ids):
    catalog = load_catalog()
    pages = {}
    for lang in LANGUAGES:
        ui = json.loads((SRC / 'pages' / f'{lang}.json').read_text(encoding='utf8'))
        articles = catalog[3][lang]
        for key in ['index', *articles]:
            title, text = articles.get(key, (ui['home_title'], ui['intro']))
            labels = dict(ui, title=escape(title), description=escape(plain(text)[:180]), lang=lang,
                          home=url('index', lang), catalog=url('index', lang) + '#catalog',
                          sources=url('sources', lang), later=url('later', lang),
                          english=url(key, 'en'), russian=url(key, 'ru'),
                          current_en='', current_ru='')
            labels['current_' + lang] = ' aria-current="page"'
            if key == 'index':
                labels['catalog'] = '#catalog'
                labels['content'] = cover(labels, lang, catalog, old_ids)
            else:
                labels['content'] = article(labels, key, lang, catalog)
            pages[url(key, lang)] = template('journal', labels)
    return pages
