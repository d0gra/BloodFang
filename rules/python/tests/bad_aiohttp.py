from aiohttp import web
from aiohttp_session import session_middleware

# expect: py.aiohttp.csrf-middleware-missing
app = web.Application(middlewares=[
    session_middleware(storage),
])
