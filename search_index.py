from pathlib import Path

from whoosh import index
from whoosh.fields import Schema, ID, TEXT
from whoosh.qparser import MultifieldParser, AndGroup, OrGroup
from whoosh.scoring import BM25F

INDEX_DIR = Path(__file__).resolve().parent / 'indexdir'


def build_index(pages, directory=INDEX_DIR):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    schema = Schema(url=ID(stored=True, unique=True),
                    title=TEXT(stored=True), content=TEXT(stored=True))
    # Each crawl replaces the old index with the new collection of pages.
    ix = index.create_in(str(directory), schema)
    writer = ix.writer()
    try:
        for page in pages:
            writer.add_document(**page)
        writer.commit()
    except Exception:
        writer.cancel()
        raise


def open_index(directory):
    if not Path(directory).is_dir() or not index.exists_in(str(directory)):
        return None
    return index.open_dir(str(directory))


def page_count(directory=INDEX_DIR):
    ix = open_index(directory)
    return ix.doc_count() if ix is not None else 0


def search(query, mode='all', directory=INDEX_DIR):
    ix = open_index(directory)
    if ix is None or not query.strip():
        return []

    # Search in both fields and give title matches a higher weight.
    group = OrGroup if mode == 'any' else AndGroup
    parser = MultifieldParser(['title', 'content'], ix.schema,
                              fieldboosts={'title': 2.0}, group=group)
    parsed = parser.parse(query)
    results = []
    with ix.searcher(weighting=BM25F()) as searcher:
        hits = searcher.search(parsed, limit=None)
        for hit in hits:
            # Whoosh returns an escaped HTML excerpt with matching words marked.
            excerpt = hit.highlights('content', top=1)
            text = hit['content']
            results.append({'title': hit['title'], 'url': hit['url'],
                            'highlight': excerpt,
                            'teaser': text[:200] + ('…' if len(text) > 200 else '')})
    return results
