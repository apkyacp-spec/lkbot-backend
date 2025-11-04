from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from . import schemas
from .auth import create_jwt_token, get_or_create_user, verify_telegram_init_data
from .database import get_db


router = APIRouter(prefix="/auth", tags=["auth"])


class TelegramInitData(BaseModel):
    # Raw key-value pairs delivered by Telegram WebApp initData
    data: Dict[str, Any]


@router.post("/telegram", response_model=schemas.AuthResponse)
async def auth_telegram(
    payload: TelegramInitData, db: AsyncSession = Depends(get_db)
):
    if not verify_telegram_init_data(payload.data):
        raise HTTPException(status_code=401, detail="Invalid init data")

    user_field = payload.data.get("user")
    # WebApp may send user as JSON string; accept int telegram_id from fields too
    telegram_id = None
    username = None

    if isinstance(user_field, dict):
        telegram_id = user_field.get("id")
        username = user_field.get("username")
    else:
        # Fallback to typical query style keys
        telegram_id = int(payload.data.get("user_id")) if payload.data.get("user_id") else None
        username = payload.data.get("username")

    if not telegram_id:
        raise HTTPException(status_code=400, detail="Missing user id")

    user = await get_or_create_user(db, telegram_id=telegram_id, username=username)
    await db.commit()
    token = create_jwt_token(user)
    return schemas.AuthResponse(access_token=token, user=user)  # type: ignore[arg-type]


