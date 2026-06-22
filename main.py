"""Cumulocity microservice entry point — MaStR MCP Server over HTTP."""

from contextlib import asynccontextmanager

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.routing import Route, Mount
from starlette.responses import JSONResponse

from mastr_mcp import mcp

# FastMCP defaults to host="127.0.0.1" which auto-enables DNS rebinding protection
# (only allows localhost as Host header). Running behind Cumulocity's proxy the Host
# header is the internal Kubernetes service name, so we disable this here.
mcp.settings.transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=False
)

# Calling streamable_http_app() here creates and stores the session manager
# on the mcp instance (mcp.session_manager), which we then start via lifespan.
_mcp_asgi = mcp.streamable_http_app()


async def health(request):
    return JSONResponse({"status": "ok"})


@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield


app = Starlette(lifespan=lifespan, routes=[
    Route("/health", health),
    Mount("/", app=_mcp_asgi),
])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=80)
