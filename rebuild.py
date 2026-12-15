#!/usr/bin/env python3
"""Generate the docset from the wiki pages that sync.sh mirrored to cache/site."""

import os, re, shutil, sqlite3, sys
from urllib.parse import quote, unquote
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.abspath(__file__))
WIKI = 'microformats.org/wiki'
SOURCE_DIR = os.path.join(ROOT, 'cache', 'site', WIKI)
STATIC_DIR = os.path.join(ROOT, 'static')
DOCSET_DIR = os.path.join(ROOT, 'Microformats2.docset')
CONTENTS_DIR = os.path.join(DOCSET_DIR, 'Contents')
RESOURCES_DIR = os.path.join(CONTENTS_DIR, 'Resources')
TARGET_DIR = os.path.join(RESOURCES_DIR, 'Documents', WIKI)
INDEX = os.path.join(RESOURCES_DIR, 'docSet.dsidx')

# Wiki navigation, which is useless offline. The page TOC moves to the sidebar of Dash.
# The build fails if a required element is missing, because the wiki markup has changed then.
REQUIRED_CHROME = ['#mw-navigation', '#footer']
OPTIONAL_CHROME = ['#toc', '#mw-page-base', '#mw-head-base', '#siteNotice', '#jump-to-nav', '.mw-jump-link', 'script', 'style']

DASH_STYLE = '.mw-body { margin: 0; border: 0; }'


def add_anchor(soup, tag, type, name):
    """Add an entry to the table of contents of Dash and return its anchor."""
    anchor = '//apple_ref/cpp/%s/%s' % (type, quote(name, ''))
    tag.insert(0, soup.new_tag('a', attrs={'name': anchor, 'class': 'dashAnchor'}))
    return anchor


def convert(filename):
    """Convert one page and return its HTML and its search index entries."""
    with open(os.path.join(SOURCE_DIR, filename), encoding='utf-8') as fp:
        soup = BeautifulSoup(fp, 'html5lib')

    heading = soup.find(id='firstHeading')
    title = heading.text.strip() if heading else ''
    if not title:
        raise ValueError('no title found')

    path = WIKI + '/' + filename
    is_object = title.startswith('h-')
    entries = [(title, 'Object' if is_object else 'Guide', path)]

    toc = {unquote(a['href'][1:]) for a in soup.select('#toc a[href^="#"]')}

    for selector in REQUIRED_CHROME:
        if not soup.select_one(selector):
            raise ValueError('%s not found' % selector)
    for tag in soup.select(', '.join(REQUIRED_CHROME + OPTIONAL_CHROME)):
        tag.extract()

    # only keep the mirrored stylesheet
    stylesheets = 0
    for link in soup.find_all('link'):
        href = link.get('href', '').split('?')[0]
        if 'stylesheet' in link.get('rel', []) and os.path.isfile(os.path.join(SOURCE_DIR, href)):
            link['href'] = href
            stylesheets += 1
        else:
            link.extract()
    if not stylesheets:
        raise ValueError('no local stylesheet found')

    style = soup.new_tag('style', id='dash-style')
    style.append(DASH_STYLE)
    soup.head.append(style)

    # sections
    sections = set()
    for tag in soup.find_all(class_='mw-headline'):
        sections.add(tag.get('id'))
        add_anchor(soup, tag, 'Section', tag.text.strip())
    if toc - sections:
        raise ValueError('sections missing: %s' % ', '.join(sorted(toc - sections)))

    # properties and objects, each one only at its first mention
    seen = set()
    for code in soup.find_all('code'):
        match = re.match(r'(?:(h)|p|e|dt|u)-[a-z][a-z0-9-]*', code.text.strip())
        if not match or match.group() in seen:
            continue
        name = match.group()
        seen.add(name)
        type = 'Object' if match.group(1) else 'Property'
        anchor = add_anchor(soup, code, type, name)
        if is_object and type == 'Property':
            entries.append((name, type, path + '#' + anchor))

    return str(soup), entries


def main():
    files = sorted(os.listdir(SOURCE_DIR)) if os.path.isdir(SOURCE_DIR) else []
    names = [name for name in files if name.endswith('.html')]
    if not names:
        sys.exit('no pages found, run sync.sh first')

    # convert everything first, so that a failure leaves the docset untouched
    pages, entries, errors = {}, [], []
    for name in names:
        try:
            pages[name], found = convert(name)
            entries += found
        except ValueError as error:
            errors.append('%s: %s' % (name, error))
    if errors:
        sys.exit('\n'.join(errors))

    shutil.rmtree(DOCSET_DIR, ignore_errors=True)
    os.makedirs(TARGET_DIR)
    shutil.copy(os.path.join(STATIC_DIR, 'icon.png'), DOCSET_DIR)
    shutil.copy(os.path.join(STATIC_DIR, 'Info.plist'), CONTENTS_DIR)
    for name, html in pages.items():
        with open(os.path.join(TARGET_DIR, name), 'w', encoding='utf-8') as fp:
            fp.write(html)
    for name in files:
        if name.endswith('.css'):
            with open(os.path.join(SOURCE_DIR, name), encoding='utf-8') as fp:
                css = fp.read()
            # no remote images, the docset has to work offline
            css = re.sub(r'url\(\s*["\']?(?:https?:)?//[^)]*\)', 'none', css)
            with open(os.path.join(TARGET_DIR, name), 'w', encoding='utf-8') as fp:
                fp.write(css)

    db = sqlite3.connect(INDEX)
    db.execute('CREATE TABLE searchIndex(id INTEGER PRIMARY KEY, name TEXT, type TEXT, path TEXT);')
    db.execute('CREATE UNIQUE INDEX anchor ON searchIndex (name, type, path);')
    db.executemany('INSERT INTO searchIndex(name, type, path) VALUES (?,?,?)', entries)
    db.commit()
    db.close()

    print('%d pages, %d index entries' % (len(pages), len(entries)))


if __name__ == '__main__':
    main()
