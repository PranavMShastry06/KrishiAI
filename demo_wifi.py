"""Optional local Wi-Fi mode for non-sensitive samples on a trusted network."""
from ipaddress import IPv4Address, IPv4Network
import sys

from starlette.responses import PlainTextResponse

HOST = "192.168.31.239"


class DemoAccess:
    def __init__(self, app, phone=None):
        self.app = app
        self.allowed = {HOST}
        if phone is not None:
            address = IPv4Address(phone)
            if (address not in IPv4Network("192.168.31.0/24") or
                    str(address).endswith((".0", ".255"))):
                raise ValueError("Use the phone's IPv4 address on the demo Wi-Fi network")
            self.allowed.add(str(address))

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            return await self.app(scope, receive, send)
        if (scope.get("client") or (None,))[0] not in self.allowed:
            if scope["type"] == "websocket":
                return await send({"type":"websocket.close", "code":1008})
            return await PlainTextResponse("Private demo", 403)(scope, receive, send)
        return await self.app(scope, receive, send)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m demo_wifi PHONE_IPV4")
    import uvicorn
    from backend.app.main import app
    print("Use only trusted Wi-Fi and non-sensitive demo photos. Stop with Ctrl+C.")
    uvicorn.run(DemoAccess(app, sys.argv[1]), host=HOST, port=8000, proxy_headers=False,
                access_log=False)
