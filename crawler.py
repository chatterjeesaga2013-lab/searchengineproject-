import argparse
import time
from collections import deque
from urllib.parse import urljoin, urlsplit, urldefrag

import requests
from bs4 import BeautifulSoup

START_URL = 'https://info.cern.ch/hypertext/WWW/TheProject.html'


def clean_url(base, link):
    url = urldefrag(urljoin(base, link))[0]
    parts = urlsplit(url)
    if parts.scheme in ('http', 'https') and parts.netloc and not parts.username:
        return url
    return None


def crawl(start_url, max_pages=None, delay=0.2):
    start_url = clean_url(start_url, start_url)
    if not start_url:
        raise ValueError('Enter an HTTP or HTTPS start URL.')
    server = urlsplit(start_url).netloc.lower()
    queue = deque([start_url])
    seen = {start_url}
    pages = []

    with requests.Session() as session:
        session.headers['User-Agent'] = 'UniversitySearchProject/1.0'
        while queue and (max_pages is None or len(pages) < max_pages):
            url = queue.popleft()
            try:
                # Handle redirects ourselves so external servers are never requested.
                response = session.get(url, timeout=10, allow_redirects=False)
                if response.is_redirect:
                    links = [response.headers['Location']]
                else:
                    response.raise_for_status()
                    content_type = response.headers.get('Content-Type', '').split(';')[0].strip().lower()
                    if content_type not in ('text/html', 'application/xhtml+xml'):
                        continue
                    soup = BeautifulSoup(response.content, 'html.parser')
                    links = [a['href'] for a in soup.find_all('a', href=True)]
                    title = soup.title.get_text(' ', strip=True) if soup.title else url
                    for tag in soup(['script', 'style', 'noscript']):
                        tag.decompose()
                    body = soup.body or soup
                    content = ' '.join(body.get_text(' ', strip=True).split())
                    pages.append({'url': url, 'title': title or url, 'content': content})
                    print(f'[{len(pages)}] {url}')

                # Add newly discovered links from the same server to the queue.
                for link in links:
                    try:
                        target = clean_url(url, link)
                        if target and urlsplit(target).netloc.lower() == server and target not in seen:
                            seen.add(target)
                            queue.append(target)
                    except ValueError:
                        continue
            except requests.RequestException as error:
                print(f'Skipped {url}: {error}')
            finally:
                time.sleep(delay)
    return pages


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Crawl a website and build its search index.')
    parser.add_argument('url', nargs='?', default=START_URL)
    parser.add_argument('--max-pages', type=int, default=None, help='Optional limit on HTML pages')
    parser.add_argument('--delay', type=float, default=0.2, help='Delay between requests in seconds')
    args = parser.parse_args()
    if args.delay < 0 or (args.max_pages is not None and args.max_pages < 1):
        parser.error('Delay must be non-negative and max-pages must be positive.')
    pages = crawl(args.url, args.max_pages, args.delay)
    if not pages:
        raise SystemExit('No HTML pages found. Existing index was not changed.')
    from search_index import build_index
    build_index(pages)
    print(f'Finished. Indexed {len(pages)} pages.')
