"""What the local web server refuses, and where a saved API key may go. Offline: the only servers are local."""

import http.client
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

import helpers  # noqa: F401  (puts the repo on sys.path)

from app.core import App
from app.server import HEADERS, MAX_JSON, make_handler
from memengine import llm, net


def serve(test, handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    test.addCleanup(server.server_close)
    test.addCleanup(server.shutdown)
    return server.server_address[1]


class ServerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = App(tmp.name)
        self.port = serve(self, make_handler(self.app))

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=10)
        self.addCleanup(connection.close)
        connection.request(method, path, body, headers or {})
        response = connection.getresponse()
        return response, response.read()

    def test_every_answer_carries_the_security_headers(self):
        for path in ("/", "/app.js", "/api/status", "/api/nothing-here"):
            response, _ = self.request("GET", path)
            for name, value in HEADERS.items():
                self.assertEqual(response.headers[name], value, path)
            self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
            self.assertIn("script-src 'self';", response.headers["Content-Security-Policy"])
            self.assertIn("frame-ancestors 'none'", response.headers["Content-Security-Policy"])

    def test_uploads_at_the_same_moment_do_not_replace_each_other(self):
        ready = threading.Barrier(4)

        def to_wav(source, target):
            Path(target).write_bytes(Path(source).read_bytes())
            return 1.0

        def upload(sound, fragment):
            ready.wait(5)
            self.app.save_audio(sound, "2026-10-26T09:00:00-07:00", fragment=fragment)

        self.app.update_settings({"auto_transcribe": False, "omit_silence": False})
        with mock.patch("app.transcribe.to_wav", to_wav):
            threads = [threading.Thread(target=upload, args=job)
                       for job in ((b"one", "f-1"), (b"one", "f-1"), (b"two", "f-2"), (b"three", "f-3"))]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(10)
        saved = sorted(path.read_bytes() for path in (self.app.data / "audio").glob("*.wav"))
        self.assertEqual(saved, [b"one", b"three", b"two"])

    def test_a_path_outside_the_page_folder_gets_the_page(self):
        _, page = self.request("GET", "/")
        for path in ("/../server.py", "/..%2fserver.py", "/../../README.md"):
            self.assertEqual(self.request("GET", path)[1], page)

    def test_an_oversized_request_is_refused_before_it_is_read(self):
        response, body = self.request("POST", "/api/settings", headers={"Content-Length": str(MAX_JSON + 1)})
        self.assertEqual(response.status, 413)
        self.assertIn("larger than", json.loads(body)["error"])

    def test_malformed_requests_are_a_plain_400(self):
        for method, path, body in (("PUT", "/api/settings", b"[1]"), ("PUT", "/api/settings", b"{"),
                                   ("GET", "/api/batch-export?from=../x&to=2026-09-01", None),
                                   ("POST", "/api/memories/mem_99999/edit", b'{"content": "x"}')):
            response, answer = self.request(method, path, body)
            self.assertEqual(response.status, 400, path)
            self.assertNotIn("Traceback", answer.decode())

    def test_an_unexpected_error_stays_in_the_terminal(self):
        with mock.patch.object(self.app, "status", side_effect=RuntimeError("/private/detail")), \
                mock.patch("traceback.print_exc"):
            response, body = self.request("GET", "/api/status")
        self.assertEqual(response.status, 500)
        self.assertNotIn("/private/detail", body.decode())

    def test_audio_ranges(self):
        (self.app.data / "audio").mkdir(exist_ok=True)
        (self.app.data / "audio" / "a.wav").write_bytes(b"0123456789")
        self.app.put_asset({"id": "a", "start": "2026-09-01T10:00:00+08:00", "path": "a.wav"})
        for value, status, body in (("bytes=2-4", 206, b"234"), ("bytes=-3", 206, b"789"),
                                    ("bytes=8-99", 206, b"89"), ("bytes=10-", 416, b"")):
            response, got = self.request("GET", "/api/audio/a", headers={"Range": value})
            self.assertEqual((response.status, got), (status, body), value)


class KeyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.app = App(tmp.name)
        self.app.update_settings({"provider": "openai", "base_url": "https://one.test/v1", "api_key": "k-1"})

    def test_a_saved_key_stays_with_the_host_it_was_entered_for(self):
        masked = self.app.public_settings()["api_key"]
        self.app.update_settings({"base_url": "https://one.test/v2", "api_key": masked})
        self.assertEqual(self.app.settings()["api_key"], "k-1")
        self.app.update_settings({"base_url": "https://two.test/v1", "api_key": masked})
        self.assertEqual(self.app.settings()["api_key"], "")

    def test_a_key_entered_together_with_a_new_host_is_kept(self):
        self.app.update_settings({"base_url": "https://two.test/v1", "api_key": "k-2"})
        self.assertEqual(self.app.settings()["api_key"], "k-2")

    def test_the_environment_key_only_goes_to_its_own_service(self):
        keys = {"OPENAI_API_KEY": "env-openai", "ANTHROPIC_API_KEY": "env-anthropic", "AUDAY_SECRETS": os.devnull}
        with mock.patch.dict(os.environ, keys):
            self.assertEqual(llm.OpenAICompatibleProvider("m", llm.OPENAI_URL).api_key, "env-openai")
            self.assertNotEqual(llm.OpenAICompatibleProvider("m", "https://two.test/v1").api_key, "env-openai")
            self.assertEqual(llm.AnthropicProvider("m").api_key, "env-anthropic")
            with self.assertRaises(ValueError):
                llm.AnthropicProvider("m", base_url="https://two.test")

    def test_an_api_call_never_follows_a_redirect(self):
        seen = []

        class Redirect(BaseHTTPRequestHandler):
            def do_GET(self):
                seen.append(self.path)
                self.send_response(302)
                self.send_header("Location", "/elsewhere")
                self.end_headers()

            def log_message(self, *args):
                pass

        port = serve(self, Redirect)
        with self.assertRaises(urllib.error.HTTPError) as caught:
            net.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}/v1"), 10)
        caught.exception.close()
        self.assertEqual((caught.exception.code, seen), (302, ["/v1"]))

    def test_a_service_that_hangs_up_is_an_unreachable_service(self):
        class HangUp(BaseHTTPRequestHandler):
            def do_GET(self):
                self.close_connection = True

            def log_message(self, *args):
                pass

        with self.assertRaises(urllib.error.URLError) as caught:
            net.urlopen(urllib.request.Request(f"http://127.0.0.1:{serve(self, HangUp)}/v1"), 10)
        self.assertIn("did not answer", net.explain(caught.exception, "AI service"))

    def test_a_blocked_or_empty_answer_says_what_to_do(self):
        answers = ((llm.OpenAICompatibleProvider("m", "https://one.test/v1", "k"), {"choices": []}),
                   (llm.OpenAICompatibleProvider("m", "https://one.test/v1", "k"),
                    {"choices": [{"message": {"content": None}}]}),
                   (llm.AnthropicProvider("m", "k"), {"content": []}),
                   (llm.GeminiProvider("m", "k"), {"promptFeedback": {"blockReason": "SAFETY"}}))
        for provider, answer in answers:
            with mock.patch.object(llm, "_post", return_value=answer), self.assertRaises(ValueError) as caught:
                provider.complete("s", "u")
            self.assertIn("empty answer", str(caught.exception))

    def test_an_unreachable_service_is_explained_in_plain_words(self):
        with mock.patch.object(net, "urlopen", side_effect=urllib.error.URLError("[Errno 61] refused")):
            result = self.app.check_connection()
        self.assertFalse(result["ok"])
        self.assertIn("did not answer", result["error"])
        self.assertNotIn("Errno", result["error"])


if __name__ == "__main__":
    unittest.main()
