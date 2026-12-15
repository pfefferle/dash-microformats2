"""Helpers for downloading and parsing."""

import os, re, shutil, subprocess, time
from urllib.request import Request, urlopen
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'cache')


def retry(url, download):
    for attempt in range(3):
        try:
            return download()
        except (OSError, subprocess.SubprocessError) as error:
            if attempt == 2:
                raise SystemExit('%s: %s' % (url, error))
            time.sleep(5 * (attempt + 1))


def fetch(url):
    def download():
        with urlopen(Request(url, headers={'User-Agent': 'dash-microformats2'}), timeout=60) as response:
            return response.read()
    print('fetch', url, flush=True)
    return retry(url, download)


def clone(url, *path, options=()):
    target = os.path.join(CACHE, *path)

    def download():
        shutil.rmtree(target, ignore_errors=True)  # left over from a failed attempt
        subprocess.run(command, check=True, timeout=300)

    print('clone', url, flush=True)
    # without symlinks, because they could point to files outside of the repository
    command = ['git', 'clone', '--quiet', '--depth', '1', '--config', 'core.symlinks=false',
               '--config', 'advice.detachedHead=false', *options, url, target]
    retry(url, download)
    return target


def save(content, *path):
    target = os.path.join(CACHE, *path)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'wb') as fp:
        fp.write(content)


def cached(*path):
    """The path of a downloaded file. The documents must not reference files outside of the cache."""
    file = os.path.normpath(os.path.join(CACHE, *path))
    if not file.startswith(CACHE + os.sep) or not os.path.isfile(file):
        raise ValueError('file not found: %s' % os.path.join(*path))
    return file


def read(*path):
    with open(cached(*path), encoding='utf-8') as fp:
        return fp.read()


def parse(html):
    return BeautifulSoup(html, 'html5lib')


def text(tag):
    return ' '.join(tag.get_text().split())


def slugify(value):
    """The same IDs as GitHub, because the documents link to them."""
    return re.sub(r'[^\w\- ]', '', value.lower()).strip().replace(' ', '-') or 'section'


class Page:
    def __init__(self, path, name, url, html, entries=(), sections=False, aliases=()):
        self.path = path          # relative to the Documents folder
        self.name = name
        self.url = url            # online version
        self.soup = parse(html)   # replaced by the html after the conversion
        self.html = None
        self.entries = list(entries)  # search index: (name, type, path)
        self.sections = sections  # add the sections to the search index
        self.aliases = aliases    # more URLs of the online version
        self.terms = []           # definitions: (name, type, tag, add to the search index)
        self.files = {}           # files to copy: target => source
