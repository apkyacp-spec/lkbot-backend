from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .models import Profile, Transaction, User
from .schemas import ProfileCreate, ProfileOut, TransactionOut
from .security import get_current_user, require_roles


router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.post("/", response_model=ProfileOut)
async def create_profile(
    payload: ProfileCreate,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("drop", "dropovod", "admin")),
):
    profile = Profile(
        fio=payload.fio,
        phone=payload.phone,
        banks=payload.banks,
        city=payload.city,
        age=payload.age,
        username=payload.username,
        author_user_id=user.id,
        drop_user_id=payload.drop_user_id,
    )
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/mine", response_model=list[ProfileOut])
async def my_profiles(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Profile).where(Profile.author_user_id == user.id))
    return list(result.scalars().all())


@router.post("/{profile_id}/status", response_model=ProfileOut)
async def set_status(
    profile_id: int,
    status: str,
    amount: int | None = None,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("admin", "inkassator")),
):
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalars().first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    profile.status = status
    db.add(profile)

    # Начисления по правилам при статусе "taken" (Взяли)
    if status == "taken" and amount:
        # Дроповод: 100 ₽ за каждые 30 000 ₽
        # Дроп (владелец анкеты): 500 ₽ за каждые 30 000 ₽
        steps = amount // 30000
        if steps > 0:
            dropovod_reward = steps * 100
            drop_reward = steps * 500

            # Дроповод = автор анкеты
            author_result = await db.execute(select(User).where(User.id == profile.author_user_id))
            author = author_result.scalars().first()
            if author:
                t1 = Transaction(
                    user_id=author.id,
                    profile_id=profile.id,
                    amount=dropovod_reward,
                    type="accrual",
                    reason=f"Прокрут {amount}",
                )
                db.add(t1)
                author.balance = (author.balance or 0) + dropovod_reward
                db.add(author)

            # Дроп — выделяем отдельного пользователя, если указан, иначе автор
            drop_user_id = profile.drop_user_id or profile.author_user_id
            drop_user_res = await db.execute(select(User).where(User.id == drop_user_id))
            drop_user = drop_user_res.scalars().first()
            if drop_user:
                t2 = Transaction(
                    user_id=drop_user.id,
                    profile_id=profile.id,
                    amount=drop_reward,
                    type="accrual",
                    reason=f"Прокрут {amount} (дроп)",
                )
                db.add(t2)
                drop_user.balance = (drop_user.balance or 0) + drop_reward
                db.add(drop_user)

    await db.commit()
    await db.refresh(profile)
    return profile


@router.get("/assigned", response_model=list[ProfileOut])
async def assigned_to_me(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("inkassator")),
):
    result = await db.execute(select(Profile).where(Profile.assignee_user_id == user.id))
    return list(result.scalars().all())


@router.post("/{profile_id}/take", response_model=ProfileOut)
async def take_profile(
    profile_id: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("inkassator")),
):
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalars().first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    profile.assignee_user_id = user.id
    profile.status = "in_progress"
    db.add(profile)
    await db.commit()
    await db.refresh(profile)
    return profile


@router.post("/{profile_id}/done", response_model=ProfileOut)
async def done_profile(
    profile_id: int,
    amount: int,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(require_roles("inkassator")),
):
    # Reuse logic similar to set_status with status taken
    result = await db.execute(select(Profile).where(Profile.id == profile_id))
    profile = result.scalars().first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    profile.status = "taken"
    db.add(profile)

    steps = amount // 30000
    if steps > 0:
        dropovod_reward = steps * 100
        drop_reward = steps * 500

        author_result = await db.execute(select(User).where(User.id == profile.author_user_id))
        author = author_result.scalars().first()
        if author:
            t1 = Transaction(
                user_id=author.id,
                profile_id=profile.id,
                amount=dropovod_reward,
                type="accrual",
                reason=f"Прокрут {amount}",
            )
            db.add(t1)
            author.balance = (author.balance or 0) + dropovod_reward
            db.add(author)

            t2 = Transaction(
                user_id=author.id,
                profile_id=profile.id,
                amount=drop_reward,
                type="accrual",
                reason=f"Прокрут {amount} (дроп)",
            )
            db.add(t2)
            author.balance = (author.balance or 0) + drop_reward
            db.add(author)

    await db.commit()
    await db.refresh(profile)
    return profile


