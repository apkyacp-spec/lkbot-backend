import hashlib
import hmac
import time
from typing import Dict, Tuple

import jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .models import User


def _compute_telegram_hash(data: Dict[str, str], bot_token: str) -> str:
    check_string = "\n".join(
        f"{k}={data[k]}" for k in sorted(data.keys()) if k != "hash"
    )
    secret_key = hashlib.sha256(bot_token.encode()).digest()
    digest = hmac.new(secret_key, check_string.encode(), hashlib.sha256).hexdigest()
    return digest


def verify_telegram_init_data(init_data: Dict[str, str]) -> bool:
    if not settings.bot_token:
        return False
    received_hash = init_data.get("hash", "")
    calc_hash = _compute_telegram_hash(init_data, settings.bot_token)
    return hmac.compare_digest(received_hash, calc_hash)


async def get_or_create_user(
    session: AsyncSession, telegram_id: int, username: str | None
) -> User:
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )
    user = result.scalars().first()
    if user:
        user.username = username or user.username
        return user

    user = User(telegram_id=telegram_id, username=username)
    session.add(user)
    await session.flush()
    return user


def create_jwt_token(user: User) -> str:
    now = int(time.time())
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "iat": now,
        "exp": now + 60 * 60 * 24 * 7,  # 7 days
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


