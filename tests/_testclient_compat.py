"""TestClient(client=...) нь starlette>=0.44-д л бий. Хуучин хувилбарт scope["client"]-ийг
ASGI wrapper-аар тавина — тест хоёр хувилбар дээр адил ажиллана."""
import inspect

from fastapi.testclient import TestClient as _Base

_HAS_CLIENT = "client" in inspect.signature(_Base.__init__).parameters


class TestClient(_Base):
    __test__ = False

    def __init__(self, app, *args, client=None, **kw):
        if client is None or _HAS_CLIENT:
            if client is not None:
                kw["client"] = client
            super().__init__(app, *args, **kw)
            return
        host, port = client

        async def wrapped(scope, receive, send):
            if scope.get("type") in ("http", "websocket"):
                scope = dict(scope, client=(host, port))
            await app(scope, receive, send)

        super().__init__(wrapped, *args, **kw)
