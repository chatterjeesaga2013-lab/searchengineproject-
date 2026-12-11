import functools
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from crawler import crawl


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class ProjectTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        site = Path(__file__).resolve().parents[1] / 'demo_site'
        handler = functools.partial(QuietHandler, directory=str(site))
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.pages = crawl(f'http://127.0.0.1:{cls.server.server_port}/index.html', delay=0)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_crawler(self):
        self.assertEqual(len(self.pages), 4)
        self.assertEqual({p['title'] for p in self.pages}, {
            'Campus Guide', 'University Library', 'Campus Sports', 'Computer Science Courses'})
        self.assertTrue(all('#' not in p['url'] for p in self.pages))

    def test_search_and_frontend(self):
        from search_index import build_index, search, page_count
        from app import app
        with tempfile.TemporaryDirectory() as directory:
            build_index(self.pages, directory)
            self.assertEqual(page_count(directory), 4)
            self.assertEqual(len(search('library swimming', 'all', directory)), 0)
            self.assertEqual(len(search('library swimming', 'any', directory)), 4)
            self.assertEqual(len(search('"computer science"', 'all', directory)), 2)
            self.assertEqual(search('nonexistentword', directory=directory), [])
            app.config.update(TESTING=True, INDEX_DIR=directory)
            client = app.test_client()
            self.assertEqual(client.get('/').status_code, 200)
            response = client.get('/search?q=swimming')
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'Campus Sports', response.data)
            self.assertIn(b'1 result', response.data)
            self.assertIn(b'No matching pages', client.get('/search?q=nonexistentword').data)
            self.assertIn(b'Enter something', client.get('/search?q=').data)
            app.config['INDEX_DIR'] = Path(directory) / 'missing'
            self.assertIn(b'No pages indexed yet', client.get('/').data)


if __name__ == '__main__':
    unittest.main()
