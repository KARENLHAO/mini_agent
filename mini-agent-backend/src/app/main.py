from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.db.models import Base
import app.db.models_files  # noqa: F401
from app.db.session import engine
from app.routers.chat import router as chat_router
from app.routers.conversations import router as conversations_router
from app.routers.health import router as health_router
from app.routers.kb import router as kb_router
from app.routers.tools_demo import router as tools_demo_router
from app.routers.files import router as files_router


def create_app() -> FastAPI:
    settings.ensure_dirs()

    app = FastAPI(title="Mini Agent Backend", version="0.1.0")

    # ✅ CORS：从 settings.allowed_origins_list() 取得 list[str]
    allow_origins = settings.allowed_origins_list()
    allow_credentials = False if "*" in allow_origins else True

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health_router)
    app.include_router(conversations_router)
    app.include_router(chat_router)
    app.include_router(kb_router)
    app.include_router(tools_demo_router)
    app.include_router(files_router)

    @app.on_event("startup")
    async def _startup() -> None:
        # 创建表（异步）
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    return app


app = create_app()
