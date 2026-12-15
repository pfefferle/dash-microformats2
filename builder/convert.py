"""Turn the downloaded documents into pages of the docset."""

import posixpath, re
from urllib.parse import quote, unquote, urldefrag, urljoin
from bs4 import Comment
from .common import slugify, text

# Replaced by the sidebar of Dash, or useless offline.
CHROME = 'script, style, link, iframe, object, embed, form, base'


def normalize(url):
    url = re.sub(r'^https?://(www\.)?', '', urldefrag(url)[0])
    return re.sub(r'(/index)?(\.html)?/?$', '', url)


def local_paths(pages):
    """The pages of the docset by their online versions."""
    return {normalize(url): page.path for page in pages if page.url for url in (page.url, *page.aliases)}


def add_toc_entry(soup, tag, type, name):
    """Add an entry to the table of contents of Dash."""
    anchor = soup.new_tag('a', attrs={'name': '//apple_ref/cpp/%s/%s' % (type, quote(name, '')), 'class': 'dashAnchor'})
    link = tag.find_parent('a')
    if link:
        link.insert_before(anchor)  # links must not be nested
    else:
        tag.insert(0, anchor)


def rewrite_links(page, local):
    root = posixpath.dirname(page.path)
    for a in page.soup.find_all('a', href=True):
        href = a['href'].strip()
        if href.startswith('#') or not page.url:
            continue
        url = urljoin(page.url, href)
        path = local.get(normalize(url))
        if path:
            anchor = urldefrag(url)[1]
            url = posixpath.relpath(path, root or '.') + ('#' + anchor if anchor else '')
        a['href'] = url


def convert(page, local):
    if page.html:
        return  # complete already
    soup = page.soup
    for tag in soup.select(CHROME):
        tag.extract()
    for tag in soup.find_all(True):
        for attribute in [name for name in tag.attrs if name.lower().startswith('on')]:
            del tag[attribute]
    for a in soup.find_all('a', href=re.compile(r'^\s*(javascript|vbscript|data):', re.I)):
        del a['href']
    rewrite_links(page, local)

    # sections and definitions
    ids = {tag['id'] for tag in soup.find_all(id=True)}
    headings = [tag for tag in soup.body.find_all(['h1', 'h2', 'h3', 'h4']) if text(tag)]
    if headings and headings[0].name == 'h1':
        headings = headings[1:]  # the title of the page
    for name, type, tag, searchable in [(text(tag), 'Section', tag, page.sections) for tag in headings] + page.terms:
        if not tag.get('id'):
            slug = id = slugify(name)
            number = 0
            while id in ids:
                number += 1
                id = '%s-%d' % (slug, number)
            tag['id'] = id
            ids.add(id)
        add_toc_entry(soup, tag, type, name)
        entry = (name, type, '%s#%s' % (page.path, quote(tag['id'])))
        if searchable and entry not in page.entries:
            page.entries.append(entry)
    for name, _, path in page.entries:
        anchor = unquote(path.partition('#')[2])
        if anchor and anchor not in ids:
            raise ValueError('no section found for %s' % name)

    for tag in soup.head.find_all(['title', 'meta']):
        tag.extract()
    soup.head.append(soup.new_tag('meta', charset='utf-8'))
    title = soup.new_tag('title')
    title.string = page.name
    soup.head.append(title)
    root = posixpath.relpath('.', posixpath.dirname(page.path) or '.')
    soup.head.append(soup.new_tag('link', rel='stylesheet', href=posixpath.normpath(posixpath.join(root, 'style.css'))))
    if page.url:
        # "Open Online Page" in Dash
        soup.html.insert(0, Comment(' Online page at %s ' % page.url))
    page.html = str(soup)
