# Task 2 - Web Search
#Sagnik Chatterjee task 2 Build search Engine
A small search engine for crawling and searching the pages of one website. It uses Python, BeautifulSoup, Whoosh and Flask.

## Files

- `crawler.py` - downloads HTML pages and follows links on the same server.
- `search_index.py` - creates the index, parses queries and ranks search results.
- `app.py` - Flask application with the home and search routes.
- `templates/search.html` - search form and results page.
- `static/style.css` - styling for the frontend.
- `demo_site/` - small example website for testing without internet access.
- `tests/test_project.py` - tests for crawling, searching and the frontend.

## 1. Setup

Python 3.11 or 3.12 is recommended (Whoosh is an older library). Open a terminal in the project folder.

Windows (Command Prompt):

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

After activation, `(.venv)` should appear in the terminal. Use `python -m pip` to install the requirements. On Windows, running `pip.exe` directly may be blocked by Device Guard. If PowerShell blocks activation, use Command Prompt instead, subject to your system’s security policy.

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## 2. Crawl a website

The crawler is a separate program. Flask does not have to be running for this step.

The HTTPS version of the CERN start page returned an SSL certificate expiration error during testing. Use the HTTP address explicitly instead of the default URL.

```bash
python crawler.py http://info.cern.ch/hypertext/WWW/TheProject.html --max-pages 50
```

It starts from the given URL, visits linked HTML pages on the same server and builds a Whoosh index in `indexdir/`. The same URL is not visited twice and URL fragments are removed. Links to other servers and non-HTML responses are skipped. There is a short delay between requests and failed requests are skipped.

The 50-page limit is useful for a demonstration because a crawl can otherwise take a long time. Wait until the terminal displays `Finished. Indexed ... pages.` before starting Flask.

To crawl all reachable HTML pages, omit the limit:

```bash
python crawler.py http://info.cern.ch/hypertext/WWW/TheProject.html
```

If CERN is unavailable, an alternative for scraping practice is:

```bash
python crawler.py https://quotes.toscrape.com/ --max-pages 50
```

SSL verification remains enabled for HTTPS requests. If neither website is accessible, use the local demonstration in section 4.

Without `--max-pages`, the crawler continues until there are no new links left in the queue. Use a small site that permits crawling; the crawler does not interpret robots.txt, so check the site's rules before running it. Only links in the downloaded HTML are followed (no JavaScript rendering). Running another successful crawl replaces the previous index. Stop the Flask server while rebuilding the index.

## 3. Start the frontend

```bash
python app.py
```

Open http://127.0.0.1:5000/ in a browser. Try searching for `hypertext`, `project` or `world wide web` after crawling CERN, or `love` and `life` after crawling Quotes to Scrape. Results have a title, a clickable link and a short excerpt. Stop Flask with Ctrl+C.

The index is saved on disk, so the crawler does not need to be running when the user searches.

## 4. Local demonstration

For a small complete crawl without a page limit, the included `demo_site` folder can be used as the website. Open three terminals in the project folder (activate the environment in each).

Terminal 1 - host the example website:

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory demo_site
```

Terminal 2 - crawl the example website:

```bash
python crawler.py http://127.0.0.1:8000/index.html
```

Terminal 3 - run the search engine:

```bash
python app.py
```

Go to http://127.0.0.1:5000/ and search. Keep terminal 1 running if you want to open the result links. The crawler in terminal 2 can finish and exit normally.

Expected results for the included website:

| Query | Match option | Expected result |
| --- | --- | --- |
| swimming | All words | Campus Sports (1) |
| library swimming | All words | No results |
| library swimming | Any word | 4 results |
| "computer science" | All words | 2 results |
| nonexistentword | All words | No results |

## 5. How it works

The crawler uses a queue for breadth-first traversal. For each page it extracts the title, visible text and links using BeautifulSoup. A set of discovered URLs prevents loops. After crawling, it sends the collected pages to the index writer.

Whoosh builds an inverted index: words are associated with the documents they occur in. It also stores the URL, title and full text for displaying the results. The query parser searches the title and content fields. By default all query terms must match (AND). Whoosh handles tokenization, case normalization and common stop words. Results are ordered using BM25F, which considers term frequency, document frequency and field length. Title matches get extra weight.

Flask has two GET routes:

- `/` displays the search form and number of indexed pages.
- `/search?q=library&mode=all` parses the query, reads the index and displays the results.

## 6. Extra features

Search: the user can choose between matching all words or any word. Quoted phrases are also supported (using the indexed tokens), and title matches are boosted. The result excerpt highlights matching words where possible.

Frontend: responsive layout, visible result count, query preserved after searching, clear empty-result messages and a match-mode selector. No JavaScript or external CSS library is needed.

## 7. Tests

```bash
python -m unittest discover -s tests -v
```

The tests start a temporary local HTTP server and crawl the sample site. They check that four HTML pages are found, including a page only reachable through another page, and that non-HTML and external links are skipped. The search/frontend test creates a temporary index and uses Flask's test client. No real website is needed for these tests.

Testing: the crawler test passed against the included local website and the Python files passed syntax checks. The search engine also ran locally on Windows after installing the requirements and resolving the crawl issue. The full automated test suite can be run with the command above.

## 8. Repository / submission

The generated `indexdir/` is excluded by `.gitignore` because it can be rebuilt with the crawler. Submit the project ZIP or commit these source files to a repository. To initialize a new local repository:

```bash
git init
git add .
git commit -m "Add search engine project"
```

For GitHub or GitLab, create an empty remote repository, add its URL as `origin`, and push your branch. For a private repository, invite `tthelen` as instructed. Deployment on the demo server is optional and is not included here.

## Documentation used

- [Requests](https://requests.readthedocs.io/)
- [BeautifulSoup](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Whoosh](https://whoosh.readthedocs.io/en/latest/intro.html)
- [Flask](https://flask.palletsprojects.com/)
