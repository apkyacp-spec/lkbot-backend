from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .models import Transaction, User
from .schemas import TransactionOut, UserOut
from .security import get_current_user, require_roles


router = APIRouter(prefix="/finance", tags=["finance"])


@router.get("/transactions", response_model=list[TransactionOut])
async def my_transactions(
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(select(Transaction).where(Transaction.user_id == user.id).order_by(Transaction.id.desc()))
    return list(result.scalars().all())


@router.get("/balance", response_model=float)
async def my_balance(user: User = Depends(get_current_user)):
    return float(user.balance or 0)


@router.get("/users-with-balance", response_model=list[UserOut])
async def users_with_balance(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("kassa")),
):
    result = await db.execute(select(User).where(User.balance > 0).order_by(User.balance.desc()))
    return list(result.scalars().all())


class WithdrawIn(BaseModel):
    user_id: int
    amount: float
    reason: str | None = None


@router.post("/withdraw", response_model=TransactionOut)
async def withdraw(
    body: WithdrawIn,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_roles("kassa")),
):
    result = await db.execute(select(User).where(User.id == body.user_id))
    u = result.scalars().first()
    if not u:
        raise HTTPException(status_code=404, detail="User not found")
    if float(u.balance or 0) < float(body.amount):
        raise HTTPException(status_code=400, detail="Недостаточно средств")

    u.balance = float(u.balance or 0) - float(body.amount)
    t = Transaction(user_id=u.id, profile_id=None, amount=body.amount, type="withdraw", status="paid", reason=body.reason)
    db.add(u)
    db.add(t)
    await db.commit()
    await db.refresh(t)
    return t


