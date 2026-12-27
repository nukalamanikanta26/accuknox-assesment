import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

# Run from the repository root
sys.path.insert(0, "scripts")
from app_health_checker import check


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
