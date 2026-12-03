"""FastAPI-Anwendung. Start: `uvicorn parlrag.api.main:app`."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Response, status
from mcp.server import MCPServer
from mcp.server.transport_security import TransportSecuritySettings
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from parlrag import __version__
from parlrag.api.ask import router as ask_router
from parlrag.api.speakers import router as speakers_router
from parlrag.config import McpSettings
from parlrag.db.session import get_engine
from parlrag.mcp_server import build_server

# Ohne Handler am Root-Logger verwirft Python INFO-Meldungen; uvicorn richtet nur seine eigenen ein.
if not logging.getLogger().handlers:
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s [%(name)s] %(message)s"
    )

MCP_PATH = "/mcp"


def health(response: Response, engine: Annotated[Engine, Depends(get_engine)]) -> dict[str, str]:
    """Healthcheck für Docker: 200, wenn die App läuft und die Datenbank antwortet, sonst 503."""
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"status": "error", "database": "unreachable"}
    return {"status": "ok", "database": "ok"}


def create_app(mcp: McpSettings | None = None, mcp_server: MCPServer | None = None) -> FastAPI:
    """API mit `/health`, `/ask`, `/speakers` und, falls eingeschaltet, dem MCP-Server unter
    `/mcp` (Spec 004, plan.md Abschnitt 3). Jeder Aufruf baut einen eigenen Session-Manager,
    weil dessen `run()` nur einmal gestartet werden kann."""
    mcp = mcp or McpSettings()
    server = (mcp_server or build_server()) if mcp.mcp_enabled else None
    mcp_app = (
        server.streamable_http_app(
            streamable_http_path=MCP_PATH,
            transport_security=TransportSecuritySettings(allowed_hosts=mcp.allowed_hosts),
        )
        if server is not None
        else None
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        # Der Lifespan einer eingehängten App läuft nicht; der Session-Manager startet hier.
        if server is None:
            yield
            return
        async with server.session_manager.run():
            yield

    app = FastAPI(title="Frag das Parlament", version=__version__, lifespan=lifespan)
    app.include_router(ask_router)
    app.include_router(speakers_router)
    app.get("/health")(health)
    if mcp_app is not None:
        # Als letzte Route unter `/`: Die API-Routen haben Vorrang, der Endpunkt ist genau
        # `/mcp` (ohne Weiterleitung auf `/mcp/`).
        app.mount("/", mcp_app)
    return app


app = create_app()
