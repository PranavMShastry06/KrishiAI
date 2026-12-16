import unittest

from demo_wifi import DemoAccess, HOST


class WifiTests(unittest.IsolatedAsyncioTestCase):
    async def test_only_named_clients(self):
        async def app(scope, receive, send):
            await send({"status": 200})

        with self.assertRaises(ValueError):
            DemoAccess(app, "8.8.8.8")
        guard = DemoAccess(app, "192.168.31.19")
        for peer, status in [(HOST, 200), ("192.168.31.19", 200), ("192.168.31.18", 403)]:
            events = []

            async def collect(event):
                events.append(event)

            await guard({"type":"http", "client":(peer, 1234),
                         "headers":[(b"x-forwarded-for", HOST.encode())]}, None, collect)
            self.assertEqual(events[0]["status"], status)
