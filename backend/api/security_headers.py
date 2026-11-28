from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

SECURITY_HEADERS = (
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "DENY"),
    ("Referrer-Policy", "same-origin"),
    ("Permissions-Policy", "camera=(), microphone=(), geolocation=()"),
)
CONTENT_SECURITY_POLICY = "default-src 'none'; frame-ancestors 'none'"


class SecurityHeadersMiddleware:
    """Sets the security headers on every response, replacing any the route set.

    ``html_without_policy`` leaves the content security policy off HTML
    responses, for the interactive docs, which load their scripts and styles
    from elsewhere. Written as plain ASGI so audio is passed through as it is
    produced.
    """

    def __init__(self, app: ASGIApp, html_without_policy: bool = False) -> None:
        self._app = app
        self._html_without_policy = html_without_policy

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return

        async def send_with_headers(message: Message) -> None:
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                for name, value in SECURITY_HEADERS:
                    headers[name] = value

                is_html = headers.get("content-type", "").startswith("text/html")
                if not (is_html and self._html_without_policy):
                    headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY

            await send(message)

        await self._app(scope, receive, send_with_headers)
