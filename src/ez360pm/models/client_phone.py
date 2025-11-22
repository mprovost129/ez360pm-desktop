from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey
from .base import Base


class ClientPhone(Base):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("client.id"), index=True)

    # "office", "cell", "home", "other"
    label: Mapped[str] = mapped_column(String(20))
    phone_number: Mapped[str] = mapped_column(String(50))

    client = relationship("Client", back_populates="phones")
