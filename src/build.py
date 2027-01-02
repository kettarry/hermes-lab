"""Render trusted project Markdown into standalone, relative HTML pages."""
import json
import re
from html import escape
from pathlib import Path
from xml.etree import ElementTree as ET

from journal import journal
from markdown import Markdown
from markdown.extensions.toc import TocExtension, slugify_unicode

SRC = Path(__file__).resolve().parent
DOCS = SRC.parent / 'docs'


def load(path):
    start, header, body = path.read_text(encoding='utf8').split('---\n', 2)
    meta = {}
    for line in header.splitlines():
        key, value = line.split(': ', 1)
        meta[key] = value if key == 'slug' else json.loads(value)
    heading, meta['lead'], meta['body'] = body.strip().split('\n\n', 2)
    if start or meta['slug'] != path.stem or heading != '# ' + meta['title']:
        raise ValueError(f'Check slug and heading in {path}')
    return meta


def figure(match):
    src = f'assets/diagrams/{match[1]}.svg'
    svg = ET.parse(DOCS / src).getroot()
    title = escape(svg.findtext('{*}title') or match[1])
    caption = escape(svg.findtext('{*}desc') or title)
    return (f'<figure><a href="{src}"><img src="{src}" alt="{title}. Увеличить схему"></a>'
            f'<figcaption>{caption}</figcaption></figure>')


def render(template, pages, index):
    page = pages[index]
    anchors = {
        'workflow': {
            'Наблюдаемость: как понять, что работа идёт': 'monitoring',
            'Heartbeat, лог и артефакт': 'signals',
            'Вотчер и уведомления': 'watcher',
            'Что делать с блокировкой': 'blocked',
            'Почему исправления не приживаются': 'regression',
            'Чеклист координатора': 'checklist',
        },
        'decisions': {'08. Статус работы берём с доски Kanban': 'adr-08'},
    }.get(page['slug'], {})

    def slugify(title, separator):
        return anchors.get(title) or slugify_unicode(title, separator)

    md = Markdown(extensions=['tables', 'fenced_code', TocExtension(slugify=slugify)])
    lead = Markdown().convert(page['lead']).removeprefix('<p>').removesuffix('</p>')
    html = md.convert(re.sub(r'^\{\{diagram:([a-z0-9-]+)\}\}$', figure, page['body'], flags=re.M))
    html = html.replace('<table>', '<div class="table-wrap" role="region" aria-label="Таблица данных" tabindex="0"><table>')
    html = html.replace('</table>', '</table></div>')
    if page['slug'] == 'workflow':
        # Keep bookmarks to the former monitoring heading working.
        html = html.replace('<h2 id="monitoring">',
                            '<h2 id="monitoring"><span id="где-видно-почему-задача-ждёт"></span>')
    for label, style in [('Важно', 'warn'), ('Осторожно', 'danger'), ('Проверено', 'info')]:
        html = html.replace(f'<blockquote>\n<p><strong>{label}.', f'<blockquote class="callout {style}">\n<p><strong>{label}.')

    def link(n, before='', after=''):
        if not 0 <= n < len(pages):
            return ''
        target = pages[n]
        current = ' aria-current="page"' if n == index else ''
        return f'<a href="{target["slug"]}.html"{current}>{before}{escape(target["nav"])}{after}</a>'

    slots = dict(lang='ru', title=escape(page['title']), description=escape(page['description']),
                 lead=lead, eyebrow=f'{index+1:02} / {len(pages):02} · {escape(page["nav"])}',
                 content=html, nav='\n'.join(link(i) for i in range(len(pages))),
                 toc='\n'.join(f'<a href="#{t["id"]}">{t["name"]}</a>' for t in getattr(md, 'toc_tokens')),
                 prev=link(index-1, '← '), next=link(index+1, after=' →'), footer_note='')
    return re.sub(r'\{\{(\w+)\}\}', lambda m: slots[m[1]], template)


def main():
    template = (SRC / 'templates/page.html').read_text(encoding='utf8')
    pages = sorted(map(load, (SRC / 'content').glob('*.md')), key=lambda p: p['order'])
    if not pages or [p['order'] for p in pages] != list(range(1, len(pages)+1)):
        raise ValueError('Expected consecutive page order starting at 1')
    # Only the former home page changes address. Keep all other guide URLs and IDs.
    pages[0]['slug'] = 'archive'
    output = {}
    for i, page in enumerate(pages):
        text = render(template, pages, i).replace('href="index.html', 'href="archive.html')
        output[page['slug'] + '.html'] = text
    old_ids = re.findall(r'<h2 id="([^"]+)"', output['archive.html'])
    output.update(journal(old_ids + ['menu', 'count']))
    for name, text in output.items():
        (DOCS / name).write_text(text, encoding='utf8', newline='\n')
    print(f'Built {len(output)} pages ({len(pages)} in the archive)')


if __name__ == '__main__':
    main()
