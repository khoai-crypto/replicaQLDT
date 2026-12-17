import enum
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.timeutil import now_vn_naive
from app.entity.auth.student import Student
from app.entity.base import Base, BigInt

if TYPE_CHECKING:
    from app.entity.tuition.receipt import Receipt
    from app.entity.tuition.tuition_invoice_item import TuitionInvoiceItem


class InvoiceStatus(str, enum.Enum):
    UNPAID = "UNPAID"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


class TuitionInvoice(Base):
    __tablename__ = "TUITION_INVOICES"
    __table_args__ = (
        UniqueConstraint("student_id", name="uq_tuition_invoices_student"),
        CheckConstraint("total_tuition >= 0", name="total_tuition_non_negative"),
        CheckConstraint("amount_due >= 0", name="amount_due_non_negative"),
        CheckConstraint("amount_paid >= 0", name="amount_paid_non_negative"),
    )

    id: Mapped[int] = mapped_column("invoice_id", BigInt, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("STUDENTS.student_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    total_tuition: Mapped[int] = mapped_column(
        BigInt, default=0, server_default="0", nullable=False
    )
    amount_due: Mapped[int] = mapped_column(BigInt, default=0, server_default="0", nullable=False)
    amount_paid: Mapped[int] = mapped_column(BigInt, default=0, server_default="0", nullable=False)
    status: Mapped[InvoiceStatus] = mapped_column(
        Enum(InvoiceStatus, name="invoice_status"),
        default=InvoiceStatus.UNPAID,
        server_default=InvoiceStatus.UNPAID.value,
        nullable=False,
    )
    is_stale: Mapped[bool] = mapped_column(
        Boolean, default=False, server_default=false(), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=now_vn_naive, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=now_vn_naive,
        server_default=func.now(),
        onupdate=now_vn_naive,
        nullable=False,
    )

    student: Mapped[Student] = relationship()
    items: Mapped[list["TuitionInvoiceItem"]] = relationship(
        back_populates="invoice", cascade="all, delete-orphan"
    )
    receipts: Mapped[list["Receipt"]] = relationship(back_populates="invoice")
