"""Exercise the author workflow without writing into the published tree."""
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Journal(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        shutil.copytree(ROOT / 'src', self.root / 'src')
        self.docs = self.root / 'docs'
        shutil.copytree(ROOT / 'docs/assets', self.docs / 'assets')
        self.recipes = self.root / 'src/recipes'

    def build(self, expected_error=None):
        result = subprocess.run([sys.executable, '-B', 'src/build.py'], cwd=self.root,
                                capture_output=True, encoding='utf8')
        if expected_error is None:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(expected_error, result.stderr)
            self.assertFalse(list(self.docs.glob('*.html')))

    def read(self, name):
        return (self.docs / name).read_text(encoding='utf8')

    def test_journal_and_previous_guide(self):
        self.build()
        self.assertIn('href="recipe-handoff.html"', self.read('index.html'))
        self.assertIn('href="recipe-handoff.ru.html"', self.read('index.ru.html'))
        self.assertIn('id="что-удалось-проверить"', self.read('archive.html'))
        self.assertIn('id="monitoring"', self.read('workflow.html'))
        self.assertIn('id="note"', self.read('recipe-handoff.html'))
        self.assertEqual(self.read('recipe-handoff.ru.html').count('data-with="note"'), 2)

    def catalog(self):
        return json.loads((self.root / 'src/catalog.json').read_text(encoding='utf8'))

    def save(self, data):
        (self.root / 'src/catalog.json').write_text(json.dumps(data), encoding='utf8')

    def unused_slug(self):
        slug = 'query'
        while (self.recipes / slug).exists():
            slug += '-test'
        return slug

    def test_insert_in_middle(self):
        self.build()
        groups = self.catalog()
        section = groups[0]['recipes']
        before = re.findall(r'class="entry" href="([^"]+)"', self.read('index.html'))
        old = before[1].removeprefix('recipe-').removesuffix('.html')
        slug = self.unused_slug()
        folder = self.recipes / slug
        folder.mkdir()
        for lang, title in [('en', 'A new case'), ('ru', 'Новый пример')]:
            (folder / f'{lang}.md').write_text(f'# {title}\n\nTry `probe_word`.\n', encoding='utf8')
        section.insert(1, dict(section[0], slug=slug, related=old, keywords=''))
        self.save(groups)
        self.build()
        for suffix in ('.html', '.ru.html'):
            index = self.read('index' + suffix)
            names = re.findall(r'class="entry" href="([^"]+)"', index)
            expected = [n.removesuffix('.html') + suffix for n in before]
            new = 'recipe-' + slug + suffix
            expected.insert(1, new)
            self.assertEqual(names, expected)
            self.assertIn(f'id="recipe-{slug}"', self.read(new))
            self.assertRegex(index, r'data-find="[^"]*probe_word[^"]*"><span class="idx">02</span>')
            self.assertIn('/   03</span>', self.read('recipe-' + old + suffix).replace('\xa0', ' '))
            self.assertIn('href="recipe-' + old + suffix + '"', self.read(new))
            for target in ('empty', 'png'):
                name = 'recipe-' + target + suffix
                number = names.index(name) + 1
                self.assertIn(f'href="{name}">{number:02}</a>', self.read('sources' + suffix))

    def test_comment_is_not_a_translation(self):
        (self.recipes / 'handoff/ru.md').write_text(
            '# Test\n\n<!-- Draft only -->\n', encoding='utf8')
        self.build('Expected a title and body')

    def test_number_must_match_destination(self):
        cases = ('[{number:empty}](recipe-png.html)',
                 '[{number:empty}](recipe-png.html){: .ref}',
                 '[**{number:empty}**](recipe-png.html)',
                 '[№ {number:empty}](recipe-png.html?q=timeout)')
        for link in cases:
            with self.subTest(link=link):
                (self.recipes / 'handoff/en.md').write_text(
                    f'# Test\n\n{link}\n', encoding='utf8')
                self.build('Incorrect recipe number')

    def test_localize_search_link(self):
        for lang in ('en', 'ru'):
            (self.recipes / f'handoff/{lang}.md').write_text(
                '# Test\n\n[Search](index.html?q=timeout#catalog)\n', encoding='utf8')
        self.build()
        for suffix in ('.html', '.ru.html'):
            self.assertIn(f'href="index{suffix}?q=timeout#catalog"',
                          self.read('recipe-handoff' + suffix))

    def test_missing_translation(self):
        (self.recipes / 'handoff/ru.md').unlink()
        self.build('Missing translation')

    def test_unknown_related(self):
        data = self.catalog()
        data[0]['recipes'][0]['related'] = self.unused_slug()
        self.save(data)
        self.build('Invalid related')

    def test_duplicate_slug(self):
        data = self.catalog()
        data[0]['recipes'].append(data[0]['recipes'][0])
        self.save(data)
        self.build('Invalid or duplicate slug')

    def test_unregistered_recipe(self):
        (self.recipes / self.unused_slug()).mkdir()
        self.build('Catalog and recipe folders differ')

    def test_invalid_date(self):
        data = self.catalog()
        data[0]['recipes'][0]['checked'] = '2026-02-31'
        self.save(data)
        self.build('Invalid review date')
