from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Integer
from .base import Base


class Client(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    # Name
    first_name: Mapped[str] = mapped_column(String(100), index=True)
    last_name: Mapped[str] = mapped_column(String(100), index=True)

    # Company
    company: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Contact
    email: Mapped[str | None] = mapped_column(String(200), nullable=True)

    # Primary phone
    primary_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    primary_phone_type: Mapped[str | None] = mapped_column(
        String(20), nullable=True
    )  # "office", "cell", "home", "other"

    # Address
    address_line1: Mapped[str | None] = mapped_column(String(200), nullable=True)
    address_line2: Mapped[str | None] = mapped_column(String(200), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(50), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)

    # Notes
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Extra phones (office, cell, home, etc.)
    phones = relationship(
        "ClientPhone",
        back_populates="client",
        cascade="all, delete-orphan",
    )

    # Projects will be wired via relationship in Project model
    projects = relationship(
        "Project",
        back_populates="client",
        cascade="all, delete-orphan",
    )
