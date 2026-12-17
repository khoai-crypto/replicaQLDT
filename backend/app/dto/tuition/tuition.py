from __future__ import annotations

from datetime import date
from typing import Any

from pydantic import Field

from app.dto.common import CamelModel, VNDateTime
from app.entity.tuition.tuition_invoice import InvoiceStatus


class TuitionRateResponse(CamelModel):
    id: int
    cohort: str | None = None
    major: str | None = None
    effective_from: date
    effective_to: date | None = None
    price_per_credit: int
    description: str | None = None
    created_at: VNDateTime


class TuitionRateOptionsResponse(CamelModel):
    majors: list[str]


class TuitionRateCreateRequest(CamelModel):
    cohort: str | None = None
    major: str | None = None
    effective_from: date | None = None
    effective_to: date | None = None
    price_per_credit: int = Field(..., gt=0)
    description: str | None = None


class TuitionRateUpdateRequest(CamelModel):
    cohort: str | None = None
    major: str | None = None
    effective_from: date | None = None
    effective_to: date | None = None
    price_per_credit: int = Field(..., gt=0)
    description: str | None = None


class TuitionInvoiceItemDto(CamelModel):
    id: int
    subject_id: int
    subject_code: str
    subject_name: str
    credits: int
    tuition_credits: float
    price_per_credit: int
    amount: int


class ReceiptDto(CamelModel):
    id: int
    receipt_no: str
    invoice_id: int
    student_id: int
    student_code: str | None = None
    student_name: str | None = None
    amount: int
    amount_in_words: str | None = None
    payment_method: str = "SIMULATED"
    issued_at: VNDateTime
    receipt_data: dict[str, Any]


class TuitionInvoiceDto(CamelModel):
    id: int
    student_id: int
    student_code: str | None = None
    student_name: str | None = None
    cohort: str | None = None
    major: str | None = None
    total_tuition: int
    amount_due: int
    amount_paid: int
    balance: int
    status: InvoiceStatus
    is_stale: bool
    items: list[TuitionInvoiceItemDto] = Field(default_factory=list)
    receipts: list[ReceiptDto] = Field(default_factory=list)
    created_at: VNDateTime
    updated_at: VNDateTime


class PaymentCreateRequest(CamelModel):
    idempotency_key: str = Field(..., min_length=1, max_length=64)


class InvoiceGenerateRequest(CamelModel):
    student_id: int | None = None


class InvoiceGenerateResult(CamelModel):
    total_generated: int
    total_skipped: int
    message: str


class TuitionSummaryDto(CamelModel):
    total_invoices: int
    total_amount_due: int
    total_amount_paid: int
    total_balance: int
    paid_count: int
    unpaid_count: int
