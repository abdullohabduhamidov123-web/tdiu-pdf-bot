from __future__ import annotations

import logging
from aiohttp import web

logger = logging.getLogger(__name__)


async def _health_handler(_request: web.Request) -> web.Response:
    return web.json_response({"status": "ok", "service": "telegram-converter-bot"})


async def start_health_server(port: int) -> web.AppRunner:
    """
    Runs a tiny HTTP server on PORT (default 7860) so Hugging Face Spaces
    marks the container healthy and UptimeRobot can ping it for 24/7 uptime.
    """
    app = web.Application()
    app.router.add_get("/", _health_handler)
    app.router.add_get("/health", _health_handler)

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, host="0.0.0.0", port=port)
    await site.start()
    logger.info("Healthcheck HTTP server http://0.0.0.0:%s da ishga tushdi.", port)
    return runner
