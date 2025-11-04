from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .models import Profile
from .schemas import ProfileOut
from .security import require_roles


router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/profiles", response_model=list[ProfileOut])
async def list_profiles(
    status: str | None = None,
    city: str | None = None,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    query = select(Profile)
    if status:
        query = query.where(Profile.status == status)
    if city:
        query = query.where(Profile.city == city)
    result = await db.execute(query)
    return list(result.scalars().all())


@router.post("/profiles/{profile_id}/taken")
async def admin_taken(
    profile_id: int,
    amount: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    # Proxy to profiles status change with amount
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalars().first()
    if not profile:
        return {"ok": False, "error": "Profile not found"}
    profile.status = "taken"
    db.add(profile)
    await db.commit()
    # Rewards are processed in /profiles/{id}/done for inkassator; for admin we can call same logic
    return {"ok": True}


