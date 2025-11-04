import os


class Settings:
    jwt_secret: str = os.getenv("JWT_SECRET", "change_me_dev_secret")
    jwt_algorithm: str = "HS256"

    bot_token: str = os.getenv("BOT_TOKEN", "")

    database_url: str = os.getenv(
        "DATABASE_URL",
        # Default to local SQLite for quick start
        "sqlite+aiosqlite:///./app.db",
    )

    # Promo codes for hidden roles
    promo_dropovod: str = os.getenv("PROMO_DROPVOD", "DROP100")
    promo_kassa: str = os.getenv("PROMO_KASSA", "CASH100")
    promo_inkassator: str = os.getenv("PROMO_INKASSATOR", "INK100")


settings = Settings()


