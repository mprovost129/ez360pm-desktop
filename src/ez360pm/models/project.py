from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Text, Integer, Float, ForeignKey, Date
from .base import Base


class Project(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    project_number: Mapped[str] = mapped_column(String(50), index=True)
    name: Mapped[str] = mapped_column(String(200), index=True)
    details: Mapped[str | None] = mapped_column(Text, nullable=True)

    pricing_type: Mapped[str] = mapped_column(String(20))  # "hourly" or "fixed"
    hourly_rate: Mapped[float | None] = mapped_column(Float, nullable=True)
    fixed_price: Mapped[float | None] = mapped_column(Float, nullable=True)

    estimated_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    due_date: Mapped[Date | None] = mapped_column(Date, nullable=True)

    client_id: Mapped[int | None] = mapped_column(ForeignKey("client.id"), nullable=True)

    client = relationship("Client", back_populates="projects")
