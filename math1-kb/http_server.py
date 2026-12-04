"""Authenticated, read-only Streamable HTTP wrapper for the bundled Math I MCP."""
from contextlib import nullcontext
from hmac import compare_digest
import os
from urllib.parse import urlsplit

import uvicorn
from mcp.server.transport_security import TransportSecuritySettings
from starlette.responses import JSONResponse, PlainTextResponse
import mcp_server
from bundle import bundled_source

def create_app(path, token, allowed_hosts):
    if len(token) < 32 or not token.isascii() or any(c.isspace() for c in token):
        raise ValueError("MATH1_MCP_TOKEN must be a private ASCII token, 32+ characters")
    expected = ("Bearer " + token).encode("ascii")
    # The data has already been expanded and hash-checked once at startup.
    mcp_server.bundled_source = lambda: nullcontext(path)
    server = mcp_server.server
    server.settings.stateless_http = True
    server.settings.json_response = True
    server.settings.max_request_body_size = 16384
    # The wrapper below explicitly checks exact Host and Origin values.
    server.settings.transport_security = TransportSecuritySettings(enable_dns_rebinding_protection=False)
    inner = server.streamable_http_app()

    async def app(scope, receive, send):
        if scope["type"] != "http":
            return await inner(scope, receive, send)
        route, method = scope["path"], scope["method"]
        if route == "/healthz" and method in {"HEAD", "GET"}:
            return await PlainTextResponse("ok")(scope, receive, send)
        if route != "/mcp":
            return await JSONResponse({"error": "not found"}, status_code=404)(scope, receive, send)
        headers = dict(scope["headers"])
        host = headers.get(b"host", b"").lower().decode("latin1")
        origin = headers.get(b"origin", b"").lower().decode("latin1")
        scheme = "http" if host.startswith(("127.0.0.1:", "localhost:")) else "https"
        if host not in allowed_hosts or (origin and origin != f"{scheme}://{host}"):
            return await JSONResponse({"error": "forbidden host or origin"}, status_code=403)(scope, receive, send)
        if not compare_digest(headers.get(b"authorization", b""), expected):
            return await JSONResponse({"error": "authorization required"}, status_code=401, headers={"WWW-Authenticate": "Bearer"})(scope, receive, send)
        # This stateless server doesn't push unsolicited events.
        if method not in {"POST", "DELETE"}:
            return await JSONResponse({"error": "method not allowed"}, status_code=405, headers={"Allow": "POST, DELETE"})(scope, receive, send)
        return await inner(scope, receive, send)
    return app

def main():
    port = int(os.environ.get("PORT", 10000))
    host = os.environ.get("BIND_HOST", "127.0.0.1")
    domains = {f"127.0.0.1:{port}", f"localhost:{port}"}
    external = os.environ.get("RENDER_EXTERNAL_URL", "").strip()
    if external:
        address = urlsplit(external)
        if address.scheme != "https" or not address.netloc or address.username:
            raise ValueError("Expected a valid HTTPS service origin")
        domains.add(address.netloc.lower())
    max_concurrency = int(os.environ.get("MATH1_MCP_CONCURRENCY", 8))
    with bundled_source() as path:
        app = create_app(path, os.environ.get("MATH1_MCP_TOKEN", ""), domains)
        uvicorn.run(app, host=host, port=port, access_log=False,
                    proxy_headers=False, limit_concurrency=max_concurrency)
if __name__ == "__main__":
    main()
