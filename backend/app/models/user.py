from sqlalchemy import Column, Integer, String, Boolean, DateTime
from datetime import datetime

from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    # Contact details are collected during password registration. They remain
    # nullable because an existing or Google-created account may complete them
    # later from the profile screen.
    phone_number = Column(String(20), nullable=True)
    address = Column(String(500), nullable=True)
    address_place_id = Column(String(255), nullable=True)

    # Google provides a stable subject identifier. Keeping it lets us identify
    # the same Google account even if its display name changes.
    google_id = Column(String(255), unique=True, index=True, nullable=True)

    hashed_password = Column(String(255), nullable=False)

    is_active = Column(Boolean, default=True)

    is_verified = Column(Boolean, default=False)

    role = Column(String(20), default="USER")

    created_at = Column(DateTime, default=datetime.utcnow)

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )
    organization = Column(
        String(150),
        nullable=True
    )

    job_title = Column(
        String(100),
        nullable=True
    )

    profile_image = Column(
        String(255),
        nullable=True
    )

    theme = Column(String(30), nullable=False, default="system")
    notifications = Column(Boolean, nullable=False, default=True)
