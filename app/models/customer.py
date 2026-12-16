from datetime import datetime

from decimal import Decimal

from sqlalchemy import DateTime, Numeric, String, func

from sqlalchemy.orm import Mapped, mapped_column, relationship

from typing import TYPE_CHECKING

if TYPE_CHECKING:

    from app.models.tickets import Ticket

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    email: Mapped[str] = mapped_column(String(255), primary_key=True)

    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)

    plan: Mapped[str] = mapped_column(String(32), nullable=False, default="free")

    last_charge: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False, default=Decimal("0.00")
    )

    billing_status: Mapped[str] = mapped_column(
        String(32), nullable=False, default="paid"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="customer", cascade="all, delete-orphan"
    )
