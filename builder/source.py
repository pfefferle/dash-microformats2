"""The microformats2 pages of the microformats wiki."""

import re
from html import escape
from urllib.parse import unquote, urldefrag, urljoin
from .common import Page, fetch, parse, read, save, text

DOCSET = 'Microformats2'
WIKI = 'https://microformats.org/wiki/'
START = 'microformats2'
PAGES = re.compile(re.escape(WIKI) + r'(h-[\w-]+|microformats2-[\w-]+)$')
IGNORED = re.compile(r'h-.*(feedback|issues|brainstorming|draft|-to-do)')

# The build fails if one of them is missing, because the markup of the wiki has changed then.
REQUIRED = ['#firstHeading', '#mw-content-text']
CHROME = '#toc, .mw-editsection, .mw-jump-link, .printfooter'


def download():
    queue, names = [START], []
    while queue:
        name = queue.pop(0)
        content = fetch(WIKI + name)
        save(content, 'wiki', name + '.html')
        names.append(name)
        for a in parse(content).select('#mw-content-text a[href]'):
            match = PAGES.match(urldefrag(urljoin(WIKI + name, a['href']).replace('http:', 'https:', 1))[0])
            if match and not IGNORED.match(match[1]) and match[1] not in names + queue:
                queue.append(match[1])
    save('\n'.join(sorted(names)).encode(), 'pages.txt')


def load_page(name):
    page = Page('wiki/%s.html' % name, name, WIKI + name, read('wiki', name + '.html'))
    soup = page.soup
    for selector in REQUIRED:
        if not soup.select_one(selector):
            raise SystemExit('%s: %s not found' % (name, selector))
    toc = {unquote(a['href'][1:]) for a in soup.select('#toc a[href^="#"]')}
    for tag in soup.select(CHROME):
        tag.extract()

    # only keep the content
    title, content = [soup.select_one(selector).extract() for selector in REQUIRED]
    soup.body.clear()
    soup.body.append(title)
    soup.body.append(content)
    page.name = text(title)
    is_object = page.name.startswith('h-')
    page.entries.append((page.name, 'Object' if is_object else 'Guide', page.path))

    sections = set()
    for tag in soup.select('.mw-headline[id]'):
        sections.add(tag['id'])
        tag.find_parent(re.compile('^h[1-6]$'))['id'] = tag['id']
        del tag['id']
    if toc - sections:
        raise SystemExit('%s: sections missing: %s' % (name, ', '.join(sorted(toc - sections))))

    # properties and objects, each one only at its first mention
    seen = set()
    for code in soup.find_all('code'):
        match = re.match(r'(?:(h)|p|e|dt|u)-[a-z][a-z0-9-]*', text(code))
        if match and match[0] not in seen:
            seen.add(match[0])
            type = 'Object' if match[1] else 'Property'
            page.terms.append((match[0], type, code, is_object and type == 'Property'))
    return page


def load():
    pages = [load_page(name) for name in read('pages.txt').split()]
    html = '<h1>Microformats2</h1>'
    for type, title in (('Guide', 'Guides'), ('Object', 'Objects')):
        html += '<h2>%s</h2><ul>%s</ul>' % (title, ''.join(
            '<li><a href="%s">%s</a></li>' % (page.path, escape(page.name)) for page in pages if page.entries[0][1] == type))
    return pages + [Page('index.html', 'Microformats2', None, html)]
