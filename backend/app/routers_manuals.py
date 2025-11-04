from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .models import Manual
from .schemas import ManualCreate, ManualOut
from .security import require_roles


router = APIRouter(prefix="/manuals", tags=["manuals"])


@router.get("/", response_model=list[ManualOut])
async def list_manuals(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Manual).order_by(Manual.id.desc()))
    return list(result.scalars().all())


@router.post("/", response_model=ManualOut)
async def create_manual(
    body: ManualCreate,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    m = Manual(title=body.title, type=body.type, link_or_content=body.link_or_content)
    db.add(m)
    await db.commit()
    await db.refresh(m)
    return m


@router.delete("/{manual_id}")
async def delete_manual(
    manual_id: int,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("admin")),
):
    result = await db.execute(select(Manual).where(Manual.id == manual_id))
    m = result.scalars().first()
    if not m:
        raise HTTPException(status_code=404, detail="Not found")
    await db.delete(m)
    await db.commit()
    return {"ok": True}


