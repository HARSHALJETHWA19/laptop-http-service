import json
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread

from service import RequestHandler


class ServiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), RequestHandler)
        cls.addClassCleanup(cls.server.server_close)
        thread = Thread(target=cls.server.serve_forever)
        thread.start()
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(cls.server.shutdown)

    def assert_response(self, path, status, payload):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        self.addCleanup(connection.close)
        connection.request("GET", path)
        response = connection.getresponse()
        self.assertEqual(response.status, status)
        self.assertEqual(response.getheader("Content-Type"), "application/json")
        self.assertEqual(json.loads(response.read()), payload)

    def test_health(self):
        self.assert_response("/healthz", 200, {"status": "ok"})

    def test_home_links_to_both_endpoints(self):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=2)
        self.addCleanup(connection.close)
        connection.request("GET", "/")
        response = connection.getresponse()
        self.assertEqual(response.status, 200)
        self.assertEqual(response.getheader("Content-Type"), "text/html; charset=utf-8")
        page = response.read().decode("utf-8")
        self.assertIn('href="/healthz"', page)
        self.assertIn('href="/hello"', page)

    def test_routes(self):
        for path, status, payload in (
            ("/hello", 200, {"message": "Hello from the laptop service!"}),
            ("/missing", 404, {"error": "not found"}),
        ):
            with self.subTest(path=path):
                self.assert_response(path, status, payload)


if __name__ == "__main__":
    unittest.main()
