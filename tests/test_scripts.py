import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

# Run from the repository root
sys.path.insert(0, "scripts")
from app_health_checker import check
from log_analyzer import analyze


class LogAnalyzerTest(unittest.TestCase):
    def test_sample_log(self):
        with open("tests/data/access.log") as log_file:
            ips, pages, statuses = analyze(log_file)

        self.assertEqual(statuses.total(), 10)
        self.assertEqual(statuses["404"], 3)
        self.assertEqual(pages["/products"], 3)
        self.assertEqual(ips["192.0.2.99"], 4)


class FakeApp(BaseHTTPRequestHandler):
    """Answers /200 with status 200, /500 with status 500, and so on."""

    def do_GET(self):
        self.send_response(int(self.path[1:]))
        self.end_headers()

    def log_message(self, *args):
        pass  # keep the test output clean


class HealthCheckerTest(unittest.TestCase):
    def test_up_and_down(self):
        server = HTTPServer(("127.0.0.1", 0), FakeApp)  # 0 = any free port
        url = f"http://127.0.0.1:{server.server_port}"
        threading.Thread(target=server.serve_forever).start()

        self.assertTrue(check(url + "/200")[0])
        self.assertFalse(check(url + "/404")[0])
        self.assertFalse(check(url + "/500")[0])

        # Once the server is stopped, nothing answers
        server.shutdown()
        server.server_close()
        self.assertFalse(check(url + "/200")[0])


if __name__ == "__main__":
    unittest.main()
