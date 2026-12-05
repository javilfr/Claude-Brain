import http.server, io, os, sys, tempfile, threading, unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "kits", "research"))
import claimcheck  # noqa: E402

PAGES = {
    "/ok": (200, "text/html", b"<html><p>The tower is <b>330</b> metres tall, built in 1889.</p></html>"),
    "/pdf": (200, "application/pdf", b"%PDF-1.4 binary"),
    "/wall": (403, "text/html", b"<html>Access denied</html>"),
    "/captcha": (200, "text/html", b"<html>Please complete the CAPTCHA</html>"),
}


class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        st, ct, body = PAGES.get(self.path, (404, "text/html", b"nope"))
        self.send_response(st); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)

    def log_message(self, *a):
        pass


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown(); cls.srv.server_close()

    def run_memo(self, lines, offline=False, cache=None):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "memo.md")
        with open(p, "w") as f:
            f.write("\n".join(lines))
        out = io.StringIO()
        args = [p, "--cache", cache or os.path.join(d, "c")] + (["--offline"] if offline else [])
        with redirect_stdout(out):
            code = claimcheck.main(args)
        return code, out.getvalue()

    def test_reachable_quote_present(self):
        code, out = self.run_memo([f'C1 | {self.base}/ok | "the TOWER is 330 metres tall," | Tower is 330 m (1889)'])
        self.assertEqual(code, 0, out); self.assertIn("PASS 1/1", out)

    def test_quote_absent(self):
        code, out = self.run_memo([f'| C2 | {self.base}/ok | "The tower is blue" |'])
        self.assertEqual(code, 1); self.assertIn("quote absent", out); self.assertIn("FAIL 1/1 C2", out)

    def test_number_absent(self):
        code, out = self.run_memo([f'C3 {self.base}/ok "built in 1889" Tower is 324 metres'])
        self.assertEqual(code, 1); self.assertIn("number absent: 324", out)

    def test_unreachable(self):
        code, out = self.run_memo([f'C4 | {self.base}/missing | "x"'])
        self.assertEqual(code, 1); self.assertIn("unreachable 404", out)

    def test_pdf_unchecked(self):
        code, out = self.run_memo([f'C5 | {self.base}/pdf | "anything 42"'])
        self.assertEqual(code, 0, out); self.assertIn("UNCHECKED", out)

    def test_wall_flagged(self):
        code, out = self.run_memo([f'C6 | {self.base}/wall | "a"', f'C7 | {self.base}/captcha | "b"'])
        self.assertEqual(code, 0, out); self.assertEqual(out.count("WALL"), 2)

    def test_offline_cache(self):
        cache = tempfile.mkdtemp()
        self.run_memo([f'C1 | {self.base}/ok | "330 metres"'], cache=cache)
        code, out = self.run_memo([f'C1 | {self.base}/ok | "330 metres"'], offline=True, cache=cache)
        self.assertEqual(code, 0, out)
        code, out = self.run_memo([f'C9 | {self.base}/never | "x"'], offline=True, cache=cache)
        self.assertEqual(code, 1); self.assertIn("offline", out)


if __name__ == "__main__":
    unittest.main()
