"""Exercise API metadata and middleware without loading model weights."""
import unittest

from starlette.requests import Request
from starlette.responses import Response

from backend.app import main


class ContractTests(unittest.IsolatedAsyncioTestCase):
    async def test_private_headers_cover_redirects_and_errors(self):
        for path, status in [("/scan", 307), ("/history", 307), ("/scan/", 400),
                             ("/history/1/explanation", 200), ("/history/2", 404),
                             ("/history/3", 500), ("/health", 200), ("/scanner", 200)]:
            request = Request({"type": "http", "path": path, "headers": []})

            async def respond(_):
                return Response(status_code=status)

            with self.subTest(path=path):
                response = await main.private_responses(request, respond)
                self.assertEqual(response.status_code, status)
                if path in ("/health", "/scanner"):
                    self.assertNotIn("Cache-Control", response.headers)
                else:
                    self.assertEqual(response.headers["Cache-Control"], "private, no-store")
                    self.assertEqual(response.headers["X-Content-Type-Options"], "nosniff")
