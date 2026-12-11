from flask import Flask, render_template, request
from search_index import INDEX_DIR, page_count, search

app = Flask(__name__)
app.config['INDEX_DIR'] = INDEX_DIR


@app.get('/')
def home():
    return render_template('search.html', q='', mode='all', results=None,
                           count=page_count(app.config['INDEX_DIR']))


@app.get('/search')
def search_page():
    q = request.args.get('q', '').strip()
    mode = request.args.get('mode', 'all')
    if mode not in ('all', 'any'):
        mode = 'all'
    directory = app.config['INDEX_DIR']
    results = search(q, mode, directory) if q else []
    return render_template('search.html', q=q, mode=mode, results=results,
                           count=page_count(directory))


if __name__ == '__main__':
    app.run()
