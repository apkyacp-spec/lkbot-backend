from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncEngine

from .database import Base, async_engine
from .routers_auth import router as auth_router
from .routers_profiles import router as profiles_router
from .routers_admin import router as admin_router
from .routers_promo import router as promo_router
from .routers_finance import router as finance_router
from .routers_manuals import router as manuals_router


app = FastAPI(title="LK Mini App API")


# CORS for local development and Telegram WebApp origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.on_event("startup")
async def on_startup():
    # Create tables if they don't exist (simple start; use migrations in prod)
    async with async_engine.begin() as conn:  # type: ignore[name-defined]
        await conn.run_sync(Base.metadata.create_all)


app.include_router(auth_router)
app.include_router(profiles_router)
app.include_router(admin_router)
app.include_router(promo_router)
app.include_router(finance_router)
app.include_router(manuals_router)


