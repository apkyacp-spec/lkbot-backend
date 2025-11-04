from datetime import datetime
from sqlalchemy import BigInteger, Column, DateTime, Integer, Numeric, String, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(BigInteger, unique=True, index=True, nullable=False)
    username = Column(String(255), nullable=True)
    role = Column(String(50), default="drop", nullable=False)
    balance = Column(Numeric(12, 2), default=0)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    profiles = relationship("Profile", back_populates="author")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    fio = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    banks = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)
    age = Column(Integer, nullable=True)
    username = Column(String(255), nullable=True)
    status = Column(String(50), default="new", nullable=False)
    author_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assignee_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    drop_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    author = relationship("User", back_populates="profiles")


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=True)
    amount = Column(Numeric(12, 2), nullable=False)
    type = Column(String(20), nullable=False)  # accrual/withdraw
    status = Column(String(20), default="posted", nullable=False)  # posted/paid


class Manual(Base):
    __tablename__ = "manuals"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    type = Column(String(20), nullable=False)  # text/pdf/video
    link_or_content = Column(Text, nullable=False)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    reason = Column(String(255), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)


