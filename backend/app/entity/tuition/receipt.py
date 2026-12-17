from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.timeutil import now_vn_naive
from app.entity.auth.student import Student
from app.entity.base import Base, BigInt
from app.entity.tuition.tuition_invoice import TuitionInvoice


class Receipt(Base):
    """Giao dịch thanh toán học phí một lần & Biên lai điện tử bất biến."""

    __tablename__ = "RECEIPTS"
    __table_args__ = (
        UniqueConstraint("receipt_no", name="uq_receipts_receipt_no"),
        UniqueConstraint("student_id", "idempotency_key", name="uq_receipts_student_key"),
        CheckConstraint("amount > 0", name="receipt_amount_positive"),
        Index("ix_receipts_student", "student_id"),
        Index("ix_receipts_invoice", "invoice_id"),
    )

    id: Mapped[int] = mapped_column("receipt_id", BigInt, primary_key=True, autoincrement=True)
    receipt_no: Mapped[str] = mapped_column(String(50), nullable=False)
    invoice_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("TUITION_INVOICES.invoice_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    student_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("STUDENTS.student_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    amount: Mapped[int] = mapped_column(BigInt, nullable=False)
    idempotency_key: Mapped[str] = mapped_column(String(64), nullable=False)
    payment_method: Mapped[str] = mapped_column(
        String(50), default="SIMULATED", server_default="SIMULATED", nullable=False
    )
    issued_at: Mapped[datetime] = mapped_column(
        DateTime, default=now_vn_naive, server_default=func.now(), nullable=False
    )
    receipt_data: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)

    student: Mapped[Student] = relationship()
    invoice: Mapped[TuitionInvoice] = relationship(back_populates="receipts")
