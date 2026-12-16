from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, func

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

from typing import TYPE_CHECKING

if TYPE_CHECKING:

    from app.models.customer import Customer


class Ticket(Base):
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    
    customer_email: Mapped[str] = mapped_column(
        String(255),
        ForeignKey("customers.email", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    
    category: Mapped[str] = mapped_column(
        String(32), nullable=False
    )
    
    priority: Mapped[str] = mapped_column(
        String(16), nullable=False, default="medium"
    )
    
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    
    status: Mapped[str] = mapped_column(
        String(24), nullable=False, default="open"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    customer: Mapped["Customer"] = relationship(back_populates="tickets")
