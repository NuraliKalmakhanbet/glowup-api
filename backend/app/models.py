from datetime import datetime
from sqlalchemy import ForeignKey, String, Float, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    # Only the bcrypt hash is stored, never the plain password
    password_hash: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    scans: Mapped[list["Scan"]] = relationship(back_populates="user")


class Scan(Base):
    """One uploaded photo."""
    __tablename__ = "scans"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    # Path to the image on disk; the file itself is not stored in the database
    image_path: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="scans")
    metrics: Mapped[list["Metric"]] = relationship(back_populates="scan")


class Metric(Base):
    """One measurement of a scan. Name/value rows let us add new metrics without changing tables."""
    __tablename__ = "metrics"

    id: Mapped[int] = mapped_column(primary_key=True)
    scan_id: Mapped[int] = mapped_column(ForeignKey("scans.id"))
    name: Mapped[str] = mapped_column(String(100))  # e.g. "jaw_angle_left"
    value: Mapped[float] = mapped_column(Float)

    scan: Mapped["Scan"] = relationship(back_populates="metrics")


class Quote(Base):
    """Body-positivity quotes shown in the app."""
    __tablename__ = "quotes"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text)
    author: Mapped[str | None] = mapped_column(String(200), nullable=True)