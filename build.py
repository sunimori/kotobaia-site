"""Build the standalone Kotobaia public website from checked-in assets and copy."""
from pathlib import Path
from html import escape
import json
import re

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist'
DIST.mkdir(exist_ok=True)

def t(text, tag='span', cls=''):
    return f'<{tag} class="{cls}" data-en="{escape(text, quote=True)}">{escape(text)}</{tag}>'

app_store = 'https://apps.apple.com/app/id6797514438'
arrow = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 19 19 5M5 5h14v14" stroke="currentColor" stroke-width="1.5"/></svg>'
globe = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3 12h18"/></svg>'
chevron = '<svg class="chevron" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m6 9 6 6 6-6" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"/></svg>'
check = '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="m4 12 5 5L20 6" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"/></svg>'
# Shared Sunimori language menu: the same order, native names and short codes on every Sunimori site.
languages = [('en','English','EN'),('zh-Hans','简体中文','简中'),('zh-Hant','繁體中文','繁中'),('ja','日本語','JA'),('ko','한국어','KO'),('es','Español','ES'),('fr','Français','FR'),('de','Deutsch','DE'),('pt-BR','Português (Brasil)','PT'),('it','Italiano','IT'),('ru','Русский','RU'),('ar','العربية','AR')]
# A disclosure button and a two-column list filled top to bottom. The list stays left-to-right, so English
# is always top-left; app.js handles opening, keyboard movement and the current language.
language_items = ''.join(f'<button type="button" lang="{code}" data-language="{code}" data-short="{short}" aria-current="{str(code == "en").lower()}"><span dir="auto">{name}</span>{check}</button>' for code,name,short in languages)
switcher = f'<div class="locale"><button id="language" type="button" aria-expanded="false" aria-controls="languages" aria-label="Language: English">{globe}<span class="language-current">EN</span>{chevron}</button><div id="languages" class="langs" role="group" dir="ltr" aria-label="Language" data-i18n-aria="Language">{language_items}</div></div>'

header = f'''<a class="skip" href="#main">{t('Skip to content')}</a>
<header class="site-header"><div class="nav wrap"><a class="brand" href="/" aria-label="Kotobaia"><img src="/assets/kotobaia-icon-small.png" width="42" height="42" alt="">Kotobaia</a>
<nav id="site-nav" aria-label="Kotobaia"><a href="/#experience">{t('Discover the app')}</a><a href="/support/">{t('Support')}</a><a href="https://sunimori.com/">Sunimori {arrow}</a></nav>
<div class="nav-actions">{switcher}<a class="nav-contact" href="mailto:support@sunimori.com?subject=Kotobaia%20Support">{t('Get in touch')} {arrow}</a><button class="menu-toggle" aria-controls="site-nav" aria-expanded="false" aria-label="Open navigation" data-i18n-aria="Open navigation"><span></span><span></span></button></div></div></header>'''

# The footer button opens the same menu in the sticky header.
footer = f'''<footer class="site-footer"><div class="wrap"><div class="footer-top"><div><a class="brand" href="/"><img src="/assets/kotobaia-icon-small.png" alt="" width="38" height="38">Kotobaia</a>{t('A Sunimori app.','p')}</div><div class="footer-links"><a href="/support/">{t('Support')}</a><a href="/privacy/">{t('Privacy policy')}</a><a href="/terms/">{t('Terms of use')}</a><button class="footer-language" type="button" aria-expanded="false" aria-controls="languages">{globe}{t('Language')}</button></div></div><div class="footer-bottom"><span>© 2026 Sunimori</span><a href="/website-privacy/">{t('Website privacy')}</a><a href="mailto:support@sunimori.com?subject=Kotobaia%20Support">support@sunimori.com {arrow}</a></div></div></footer>'''

def page(route, title, description, content, body_class='', head_extra=''):
    canonical = 'https://kotobaia.com' + route
    filename = DIST / (route.lstrip('/') + 'index.html')
    if route == '/404.html': filename = DIST / '404.html'
    filename.parent.mkdir(parents=True, exist_ok=True)
    filename.write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(title)}</title><meta name="description" content="{escape(description,quote=True)}"><meta name="theme-color" content="#f6f8fc"><link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:site_name" content="Kotobaia"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{canonical}"><link rel="icon" href="/assets/kotobaia-icon-small.png" type="image/png"><link rel="stylesheet" href="/style.css?v=3"><script defer src="/locales.js?v=1"></script><script defer src="/app.js?v=2"></script>{head_extra}</head><body class="{body_class}">{header}<main id="main">{content}</main>{footer}</body></html>''', encoding='utf-8')

panels = [
    ('words','Your words','Start with something useful.','Build a collection of words you want to use. Hear them, follow the pronunciation, and find meaning in the example.','app-words.png','The Kotobaia vocabulary screen, showing pronunciation, meaning and an example sentence.','ありがとう','arigatō'),
    ('today','Daily rhythm','Make room for a little, every day.','Return to what you have learned with daily practice and reviews that fit your routine.','app-today.png','The Kotobaia daily learning screen.','少しずつ','sukoshi zutsu'),
    ('library','Your library','Follow your curiosity.','Explore word lists, Japanese levels and the language you want to learn next.','app-library.png','The Kotobaia word library.','好奇心','kōkishin'),
]
tabs = ''.join(f'<button id="tab-{key}" role="tab" aria-controls="panel-{key}" aria-selected="{str(i==0).lower()}" tabindex="{0 if i==0 else -1}" data-experience="{key}"><span class="tab-number">0{i+1}</span>{t(label)}</button>' for i,(key,label,*_) in enumerate(panels))
panel_html = ''.join(f'''<section role="tabpanel" id="panel-{key}" aria-labelledby="tab-{key}" tabindex="0" {'hidden' if i else ''}><div class="experience-copy"><p class="eyebrow">KOTOBAIA / 0{i+1}</p>{t(title,'h3')}{t(body,'p')}<div class="specimen" aria-hidden="true"><span lang="ja">{word}</span><span>{reading}</span></div><div class="device-list"><span>iPhone</span><span>iPad</span><span>Mac</span></div></div><figure class="app-shot"><div class="shot-surface"><img src="/assets/{asset}" width="1206" height="2622" loading="lazy" alt="{alt}" data-i18n-alt="{alt}"></div><figcaption>{t('App preview')}</figcaption></figure></section>''' for i,(key,label,title,body,asset,alt,word,reading) in enumerate(panels))

home = f'''<section class="hero wrap"><div class="hero-copy"><p class="eyebrow">{t('A language, closer to you.')}</p><h1>{t('A little language.')}<em>{t('A larger world.')}</em></h1>{t('A word you hear. A sentence you understand. A conversation you make your own. Let Japanese become part of your everyday.','p','intro')}<a class="button" href="{app_store}" data-app-store>{t('Get Kotobaia on the App Store')} {arrow}</a><p class="release">{t('Available on iPhone, iPad & Mac')} · <a href="#experience">{t('Explore the experience')} <span aria-hidden="true">↓</span></a></p></div><figure class="hero-art"><div class="hero-photo"><img src="/showcase/cover.webp" width="1536" height="1024" fetchpriority="high" alt="Sunlight falls through maple leaves into a quiet courtyard." data-i18n-alt="Sunlight falls through maple leaves into a quiet courtyard."><div class="hero-device" aria-hidden="true"><img src="/assets/app-words.png" width="1206" height="2622" alt=""></div><span class="photo-label">{t('A moment in Japanese')}</span></div><figcaption class="word-caption"><div><span class="word" lang="ja">木漏れ日</span><span class="reading">komorebi</span></div>{t('Sunlight filtering through the leaves.','p')}</figcaption></figure></section>
<div class="brand-strip wrap"><a class="launch-label" href="{app_store}">{t('Now on the App Store')} <span aria-hidden="true">↗</span></a><span class="strip-line" aria-hidden="true"></span><span>日本語 · 中文 · English · 한국어</span></div>
<section id="experience" class="experience-section wrap"><div class="section-heading"><div><p class="eyebrow">01 / {t('Discover the app')}</p><h2>{t('From a word to a world.')}</h2></div>{t('Your listening, vocabulary and practice, together.','p')}</div><div class="experience-tabs" role="tablist" aria-label="Kotobaia">{tabs}</div><div class="experience-panels">{panel_html}</div></section>
<section class="learning-section"><div class="wrap"><div class="section-heading"><div><p class="eyebrow">02 / KOTOBAIA</p><h2>{t('Made for the way you learn.')}</h2></div>{t('Listen. Understand. Make it yours.','p')}</div><div class="learning-grid">
<article><span class="feature-glyph" aria-hidden="true">聴</span><p class="index">01</p>{t('Listen with context.','h3')}{t('Explore listening and reading material, follow spoken language, and revisit the parts you want to understand better.','p')}</article>
<article><span class="feature-glyph" aria-hidden="true">語</span><p class="index">02</p>{t('Keep useful words close.','h3')}{t('Collect vocabulary, study word lists, review what you have learned and check your understanding with quizzes.','p')}</article>
<article><span class="feature-glyph" aria-hidden="true">話</span><p class="index">03</p>{t('Find your voice.','h3')}{t('Use optional AI explanations, conversation and pronunciation practice when you want extra help. Cloud features and membership allowances are explained in the app.','p')}</article></div></div></section>
<section class="ai-section wrap"><div class="ai-panel"><div><p class="eyebrow">03 / {t('Put language into practice')}</p><h2>{t('With a little help from AI.')}</h2>{t('Bring listening, vocabulary, review and optional AI practice together. Build your own language routine, one useful moment at a time.','p')}<p class="ai-note">{t('Optional AI and speech features. Availability and allowances are shown in the app.')}</p></div><div class="companion"><img src="/assets/neko-wave.png" width="500" height="500" loading="lazy" alt="こにゃん"><p lang="ja">こにゃん</p>{t('Meet your everyday companion.','span')}</div></div></section>
<section class="account-section wrap"><div><p class="eyebrow">04 / {t('Clear choices.')}</p><h2>{t('Your account.')}<br><em>{t('Clear choices.')}</em></h2></div><div>{t('You can buy a membership without an account. Sign in to sync your learning across devices and keep purchases with your Kotobaia account. Google sign-in is used to identify your account using basic profile information; Kotobaia does not receive your Google password.','p')}{t('The privacy policy explains account data, optional cloud processing, storage and account deletion.','p')}<a class="text-link" href="/privacy/">{t('Read the privacy policy')} {arrow}</a></div></section>
<section class="closing-section"><div class="wrap"><p class="eyebrow">{t('Small steps. New possibilities.')}</p><h2>{t('A little language can take you somewhere new.')}</h2><div class="closing-actions"><a class="button white" href="{app_store}" data-app-store>{t('Get Kotobaia on the App Store')} {arrow}</a><a class="text-link" href="/support/">{t('Visit support')} {arrow}</a><a class="text-link" href="mailto:support@sunimori.com?subject=Kotobaia%20Support">{t('Get in touch')} {arrow}</a></div><p class="closing-note">{t('Now on the App Store')} · iPhone · iPad · Mac</p></div></section>'''
page('/', 'Kotobaia — A little language. A larger world.', 'A language, closer to you. Discover Japanese listening, vocabulary, daily review and optional AI practice with Kotobaia, a Sunimori app for iPhone, iPad and Mac.', home, 'home-page')

routes = [('/', 'Home')]
for route,title,description in [
    ('privacy','Kotobaia Privacy Policy','How Kotobaia handles account information, Google sign-in, learning data, purchases, optional AI and speech processing.'),
    ('support','Kotobaia Support','Help with Kotobaia accounts, purchases, restoration and learning features.'),
    ('terms','Kotobaia Terms of Use','Kotobaia app license, subscriptions, service access and AI content.'),
    ('website-privacy','Kotobaia Website Privacy','Privacy information for this website and your language preferences.'),
]:
    article=(ROOT/'content'/f'{route}.html').read_text(encoding='utf-8')
    page('/'+route+'/',title,description,'<div class="wrap document-wrap">'+article+'</div>','document-page')
    routes.append(('/'+route+'/',title))
not_found=f'<div class="wrap not-found"><p class="eyebrow">404 / KOTOBAIA</p><h1>{t("Page not found")}</h1><a class="button" href="/">Kotobaia {arrow}</a></div>'
page('/404.html','Page Not Found — Kotobaia','Return to the Kotobaia website.',not_found,'document-page')

# Shared wordbook / friend-invite landing pages. The app puts the deck data or invite code after "#",
# which browsers never send to the server; dist/share.js reads it on the visitor's device.
# With the app installed, iOS/macOS open these links in the app directly (universal links, see the AASA below).
share_head = '<meta name="robots" content="noindex"><script defer src="/share.js?v=1"></script>'
share_actions = f'''<div class="share-actions"><a class="button" data-open-app href="#">{t('Open in Kotobaia')} {arrow}</a><a class="button outline" data-app-store href="{app_store}">{t('Get Kotobaia on the App Store')} {arrow}</a></div>'''
deck_page = f'''<div class="wrap share-page" data-share-page="deck"><p class="eyebrow">SHARED / KOTOBAIA</p><h1>{t('A wordbook for you')}</h1>{t('A friend shared this Kotobaia wordbook with you.','p','share-lead')}
<section class="share-card share-ready" hidden><h2 class="deck-name"></h2><p class="deck-meta"><span class="deck-count"></span> {t('words')}</p><ol class="deck-words"></ol></section>
<p class="share-note share-nopreview" hidden>{t("Preview isn't available in this browser, but the wordbook will open in the app.")}</p><p class="share-error" hidden>{t('This link looks incomplete. Ask your friend to share it again.')}</p>
{share_actions}{t('Already have Kotobaia? Tap “Open in Kotobaia” to import this wordbook.','p','share-hint')}{t("The word list travels inside this link. It isn't stored on our servers or published anywhere.",'p','share-note')}</div>'''
page('/d/', 'Shared wordbook — Kotobaia', 'A Kotobaia wordbook shared with you. Open it in the app or get Kotobaia on the App Store.', deck_page, 'document-page share-body', share_head)
invite_page = f'''<div class="wrap share-page" data-share-page="friend"><p class="eyebrow">INVITE / KOTOBAIA</p><h1>{t("You're invited")}</h1>{t('A friend invited you to learn Japanese together on Kotobaia.','p','share-lead')}
<section class="share-card share-ready" hidden>{t('Invite code','p','invite-label')}<p class="invite-code" translate="no"></p></section>
<p class="share-error" hidden>{t('This invite link looks incomplete. Ask your friend to share it again.')}</p>
{share_actions}{t('With Kotobaia installed, tap “Open in Kotobaia” to add your friend, or enter the code on the Friends page.','p','share-hint')}</div>'''
page('/f/', 'Friend invite — Kotobaia', 'A friend invited you to Kotobaia. Open the invite in the app or get Kotobaia on the App Store.', invite_page, 'document-page share-body', share_head)
# Universal links: Apple's CDN fetches this file (https, no redirect, no extension). Only /d/ and /f/ open the app.
association = {'applinks': {'details': [{'appIDs': ['96S67W899L.com.sunimori.kotobaia.app'], 'components': [
    {'/': '/d/*', 'comment': 'Shared wordbooks; the deck data is in the URL fragment'},
    {'/': '/f/*', 'comment': 'Friend invites'},
]}]}}
(DIST/'.well-known').mkdir(exist_ok=True)
(DIST/'.well-known'/'apple-app-site-association').write_text(json.dumps(association, indent=2)+'\n', encoding='utf-8')
(DIST/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://kotobaia.com/sitemap.xml\n', encoding='utf-8')
(DIST/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>https://kotobaia.com{route}</loc></url>' for route,_ in routes)+'</urlset>\n', encoding='utf-8')
(DIST/'.nojekyll').touch()
base=(ROOT/'content/base-locales.js').read_text(encoding='utf-8').strip().removeprefix('window.SUNIMORI_TRANSLATIONS = ').removesuffix(';')
dictionaries=json.loads(base)
extra=ROOT/'content/translations.json'
if extra.exists():
    additions=json.loads(extra.read_text(encoding='utf-8'))
    for locale in dictionaries: dictionaries[locale].update(additions[locale])
(DIST/'locales.js').write_text('window.KOTOBAIA_TRANSLATIONS = '+json.dumps(dictionaries,ensure_ascii=False,separators=(',',':'))+';\n', encoding='utf-8')
print('Built Kotobaia homepage, four supporting pages, share/invite pages, 404, sitemap, app-site association and translations.')

# Keep the static product document as a fallback. The localized, interactive
# homepage ships with its own runtime. Other routes retain the site scripts.
landing = DIST / 'index.html'
markup = landing.read_text(encoding='utf-8')
import re
markup, count = re.subn(r'<script [^>]*src="/(?:locales|app)\.js[^"]*"[^>]*></script>', '', markup)
assert count == 2, 'Review homepage script tags before replacing them'
import hashlib
# Browsers keep files for a while, so the showcase script and stylesheet are linked with a hash of their content
# (line endings ignored, so every platform builds the same page): a new showcase never meets an old file.
def showcase(name):
    data = (DIST / 'showcase' / name).read_bytes().replace(b'\r\n', b'\n')
    return f'/showcase/{name}?v={hashlib.sha256(data).hexdigest()[:10]}'
landing.write_text(markup.replace('</head>', f'<link rel="preload" as="image" href="/showcase/cover.webp"><link rel="stylesheet" data-showcase media="not all" href="{showcase("home.css")}"><script src="{showcase("home.js")}" defer></script></head>'), encoding='utf-8')

# Use the same copy, translations and metadata for the support and policy layout.
from help_center import build_documents
build_documents(DIST, "kotobaia", "Kotobaia")
