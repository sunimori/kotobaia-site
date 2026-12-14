"""Check publishable files, local links, labels and all website translations."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
from collections import Counter
import json
import re

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
keys, errors, pages = set(), [], {}
# Shared Sunimori language menu: the same order, native names and short codes on every Sunimori site.
LANGUAGES = [('en','English','EN'),('zh-Hans','简体中文','简中'),('zh-Hant','繁體中文','繁中'),('ja','日本語','JA'),('ko','한국어','KO'),('es','Español','ES'),('fr','Français','FR'),('de','Deutsch','DE'),('pt-BR','Português (Brasil)','PT'),('it','Italiano','IT'),('ru','Русский','RU'),('ar','العربية','AR')]

class Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.references = [], [], []
        self.elements, self.classes, self.dialogs, self.menu, self.in_item = {}, set(), 0, [], False
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
            self.elements[attrs['id']] = (tag, attrs)
        self.classes.update((attrs.get('class') or '').split())
        self.dialogs += tag == 'dialog'
        if tag == 'button' and 'data-language' in attrs:
            self.menu.append({'attrs': attrs, 'text': '', 'auto': False, 'icon': False})
            self.in_item = True
        elif self.in_item:
            self.menu[-1]['auto'] |= tag == 'span' and attrs.get('dir') == 'auto'
            self.menu[-1]['icon'] |= tag == 'svg'
        for name in ('data-en', 'data-i18n-aria', 'data-i18n-alt'):
            if name in attrs:
                keys.add(attrs[name])
        for name in ('aria-controls', 'aria-labelledby'):
            self.references.extend(attrs.get(name, '').split())
        if tag in ('a', 'link', 'script', 'img'):
            ref = attrs.get('href') or attrs.get('src')
            if ref:
                self.links.append(ref)
        if tag == 'img' and 'alt' not in attrs:
            errors.append('An image is missing its alt attribute')
    def handle_endtag(self, tag):
        if tag == 'button':
            self.in_item = False
    def handle_data(self, data):
        if self.in_item:
            self.menu[-1]['text'] += data

def check_language_menu(name, scan):
    """Every page carries the shared menu: a disclosure button and an always left-to-right list, English first."""
    tag, trigger = scan.elements.get('language', ('', {}))
    if tag != 'button' or trigger.get('aria-controls') != 'languages' or trigger.get('aria-expanded') != 'false' or not trigger.get('aria-label'):
        errors.append(f'{name}: needs the language button #language with aria-controls="languages", aria-expanded="false" and aria-label')
    if scan.elements.get('languages', ('', {}))[1].get('dir') != 'ltr':
        errors.append(f'{name}: the language list #languages must exist and be dir="ltr"')
    found = [(item['attrs'].get('data-language'), item['text'].strip(), item['attrs'].get('data-short')) for item in scan.menu]
    if found != LANGUAGES:
        errors.append(f'{name}: the language menu must list {ascii(LANGUAGES)} in that order, found {ascii(found)}')
    for item in scan.menu:
        code = item['attrs'].get('data-language')
        if item['attrs'].get('lang') != code or not item['auto'] or not item['icon']:
            errors.append(f'{name}: language item {code} needs lang="{code}", a dir="auto" native name and a check icon')
    if [item['attrs'].get('data-language') for item in scan.menu if item['attrs'].get('aria-current') == 'true'] != ['en']:
        errors.append(f'{name}: English must be the only current language before scripts run')
    if scan.dialogs or 'language-dialog' in scan.ids or {'language-open', 'language-grid', 'dialog-close'} & scan.classes:
        errors.append(f'{name}: the old language dialog is still present')

for path in DIST.rglob('*.html'):
    scan = Scan()
    scan.feed(path.read_text(encoding='utf-8'))
    pages[path] = scan
    check_language_menu(path.relative_to(DIST).as_posix(), scan)
    errors.extend(f'{path.name}: duplicate id {key}' for key, count in Counter(scan.ids).items() if count > 1)
    errors.extend(f'{path.name}: missing ARIA target {key}' for key in scan.references if key not in scan.ids)

for path, scan in pages.items():
    for reference in scan.links:
        url = urlsplit(reference)
        if url.scheme or url.netloc:
            continue
        target = DIST / url.path.lstrip('/') if url.path.startswith('/') else path.parent / url.path if url.path else path
        if target.is_dir():
            target /= 'index.html'
        if not target.exists():
            errors.append(f'{path.name}: missing {reference}')
        elif url.fragment and target in pages and url.fragment not in pages[target].ids:
            errors.append(f'{path.name}: missing anchor {reference}')

source = (DIST / 'locales.js').read_text(encoding='utf-8').removeprefix('window.KOTOBAIA_TRANSLATIONS = ').strip().removesuffix(';')
dictionaries = json.loads(source)
assert set(dictionaries) == {code for code, _, _ in LANGUAGES}
for locale, dictionary in dictionaries.items():
    for key in sorted(keys):
        if not dictionary.get(key):
            errors.append(f'{locale}: missing translation for {key}')
# English is the default: only ?lang= or the visitor's own saved choice may change it, never the browser language.
if re.search(r'navigator\.languages?\b', (DIST / 'app.js').read_text(encoding='utf-8')):
    errors.append('app.js must not pick the language from the browser; the default is English')

for path in DIST.rglob('*'):
    if path.is_symlink():
        errors.append(f'Publishable directory contains a symlink: {path.name}')
    if path.is_file() and path.suffix not in {'.html','.css','.js','.png','.jpg','.webp','.ttf','.woff2','.xml','.txt',''}:
        errors.append(f'Unexpected public file type: {path.name}')
    if path.is_file() and path.suffix in {'.html','.css','.js'}:
        text = path.read_text(encoding='utf-8')
        if re.search(r'(?:ghp_|github_pat_)[A-Za-z0-9_]{20,}|-----BEGIN .*PRIVATE KEY|sourceMappingURL|/Users/|eyJ[A-Za-z0-9_-]{40,}\.', text):
            errors.append(f'Potential private data or source map in {path.name}')

if errors:
    raise SystemExit('\n'.join(errors))
print(f'Validated {len(pages)} pages, {len(keys)} translated labels × {len(dictionaries)} languages, local links and public-file boundaries.')
