"""User and auth models."""
from sqlalchemy import Column, String, Boolean, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from backend.database import Base


class UserRole(str, enum.Enum):
    guest = "guest"
    patient = "patient"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(String(64), primary_key=True, index=True)  # hashed for privacy
    email = Column(String(255), unique=True, index=True, nullable=True)
    hashed_password = Column(String(255), nullable=True)  # null for guest
    role = Column(SQLEnum(UserRole), default=UserRole.patient)
    preferred_language = Column(String(5), default="en")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    history = relationship("SymptomHistory", back_populates="user", cascade="all, delete-orphan")
    feedback = relationship("Feedback", back_populates="user", cascade="all, delete-orphan")
