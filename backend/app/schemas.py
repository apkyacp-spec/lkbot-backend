from datetime import datetime
from pydantic import BaseModel


class UserOut(BaseModel):
    id: int
    telegram_id: int
    username: str | None
    role: str
    balance: float
    created_at: datetime
    last_active: datetime | None

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ProfileCreate(BaseModel):
    fio: str
    phone: str
    banks: str | None = None
    city: str | None = None
    age: int | None = None
    username: str | None = None
    drop_user_id: int | None = None


class ProfileOut(BaseModel):
    id: int
    fio: str
    phone: str
    banks: str | None
    city: str | None
    age: int | None
    username: str | None
    status: str
    author_user_id: int
    assignee_user_id: int | None
    drop_user_id: int | None
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True


class TransactionOut(BaseModel):
    id: int
    user_id: int
    profile_id: int | None
    amount: float
    type: str
    reason: str | None
    created_at: datetime

    class Config:
        from_attributes = True


class ManualCreate(BaseModel):
    title: str
    type: str
    link_or_content: str


class ManualOut(BaseModel):
    id: int
    title: str
    type: str
    link_or_content: str
    created_at: datetime

    class Config:
        from_attributes = True



