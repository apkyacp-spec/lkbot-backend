from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from .config import settings
from .database import get_db
from .models import User
from .schemas import UserOut
from .security import get_current_user


router = APIRouter(prefix="/promo", tags=["promo"])


class PromoApplyIn(BaseModel):
    code: str


@router.post("/apply", response_model=UserOut)
async def apply_promo(
    body: PromoApplyIn,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    code = (body.code or "").strip()
    new_role = None
    if code == settings.promo_dropovod:
        new_role = "dropovod"
    elif code == settings.promo_kassa:
        new_role = "kassa"
    elif code == settings.promo_inkassator:
        new_role = "inkassator"

    if not new_role:
        raise HTTPException(status_code=400, detail="Неверный промокод")

    user.role = new_role
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


