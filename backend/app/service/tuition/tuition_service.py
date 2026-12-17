from __future__ import annotations

from datetime import date
from uuid import uuid4

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError, field_error
from app.core.timeutil import now_vn, to_vn
from app.dto.common import Page, PageParams
from app.dto.tuition.tuition import (
    InvoiceGenerateRequest,
    InvoiceGenerateResult,
    PaymentCreateRequest,
    ReceiptDto,
    TuitionInvoiceDto,
    TuitionInvoiceItemDto,
    TuitionRateCreateRequest,
    TuitionRateOptionsResponse,
    TuitionRateResponse,
    TuitionRateUpdateRequest,
    TuitionSummaryDto,
)
from app.entity.auth.student import Student
from app.entity.auth.user import Role, User
from app.entity.catalog.subject import Subject
from app.entity.tuition.receipt import Receipt
from app.entity.tuition.tuition_invoice import InvoiceStatus, TuitionInvoice
from app.entity.tuition.tuition_invoice_item import TuitionInvoiceItem
from app.entity.tuition.tuition_rate import TuitionRate
from app.repository.auth.user_repository import StudentRepository
from app.repository.tuition.tuition_repository import TuitionRepository
from app.service.tuition.tuition_calculator import (
    calculate_subject_tuition,
    resolve_tuition_rate,
)
from app.service.tuition.vietnamese_words import number_to_vietnamese_words


class TuitionService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repo = TuitionRepository(db)
        self.students = StudentRepository(db)

    def _ensure_rate_range_available(
        self,
        cohort: str | None,
        major: str | None,
        effective_from: date,
        effective_to: date | None,
        exclude_rate_id: int | None = None,
    ) -> None:
        if effective_to is not None and effective_to < effective_from:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[field_error("effectiveTo", "Ngày kết thúc phải sau ngày bắt đầu")],
            )
        for rate in self.repo.list_rates(for_update=True):
            if rate.id == exclude_rate_id or rate.cohort != cohort or rate.major != major:
                continue
            overlaps = (rate.effective_to is None or effective_from <= rate.effective_to) and (
                effective_to is None or rate.effective_from <= effective_to
            )
            if overlaps:
                raise AppError(
                    ErrorCode.DUPLICATE_CODE,
                    details=[
                        field_error(
                            "effectiveFrom",
                            "Khoảng hiệu lực bị trùng với đơn giá cùng khóa và ngành",
                        )
                    ],
                )

    # ==================== TUITION RATES ====================
    def rate_options(self) -> TuitionRateOptionsResponse:
        return TuitionRateOptionsResponse(majors=self.repo.list_student_majors())

    def list_rates(self) -> list[TuitionRateResponse]:
        entities = self.repo.list_rates()
        return [
            TuitionRateResponse(
                id=r.id,
                cohort=r.cohort,
                major=r.major,
                effective_from=r.effective_from,
                effective_to=r.effective_to,
                price_per_credit=r.price_per_credit,
                description=r.description,
                created_at=to_vn(r.created_at),
            )
            for r in entities
        ]

    def create_rate(self, request: TuitionRateCreateRequest) -> TuitionRateResponse:
        self._validate_rate_major(request.major)
        effective_from = request.effective_from or settings.semester_start_date
        effective_to = request.effective_to
        self._ensure_rate_range_available(
            request.cohort,
            request.major,
            effective_from,
            effective_to,
        )
        self.repo.mark_invoices_stale()
        entity = TuitionRate(
            cohort=request.cohort,
            major=request.major,
            effective_from=effective_from,
            effective_to=effective_to,
            price_per_credit=request.price_per_credit,
            description=request.description,
        )
        self.repo.add_rate(entity)
        self.db.commit()
        return TuitionRateResponse(
            id=entity.id,
            cohort=entity.cohort,
            major=entity.major,
            effective_from=entity.effective_from,
            effective_to=entity.effective_to,
            price_per_credit=entity.price_per_credit,
            description=entity.description,
            created_at=to_vn(entity.created_at),
        )

    def update_rate(self, rate_id: int, request: TuitionRateUpdateRequest) -> TuitionRateResponse:
        entity = self.repo.get_rate_by_id(rate_id, for_update=True)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)

        self._validate_rate_major(request.major)
        effective_from = request.effective_from or entity.effective_from
        effective_to = (
            request.effective_to
            if "effective_to" in request.model_fields_set
            else entity.effective_to
        )
        self._ensure_rate_range_available(
            request.cohort,
            request.major,
            effective_from,
            effective_to,
            exclude_rate_id=entity.id,
        )
        self.repo.mark_invoices_stale()
        entity.cohort = request.cohort
        entity.major = request.major
        entity.effective_from = effective_from
        entity.effective_to = effective_to
        entity.price_per_credit = request.price_per_credit
        entity.description = request.description
        self.db.commit()
        return TuitionRateResponse(
            id=entity.id,
            cohort=entity.cohort,
            major=entity.major,
            effective_from=entity.effective_from,
            effective_to=entity.effective_to,
            price_per_credit=entity.price_per_credit,
            description=entity.description,
            created_at=to_vn(entity.created_at),
        )

    def delete_rate(self, rate_id: int) -> None:
        entity = self.repo.get_rate_by_id(rate_id, for_update=True)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)
        self.repo.mark_invoices_stale()
        self.repo.delete_rate(entity)
        self.db.commit()

    def _validate_rate_major(self, major: str | None) -> None:
        if major is not None and major not in self.repo.list_student_majors():
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[field_error("major", "Chọn một ngành đang có trong hồ sơ sinh viên")],
            )

    # ==================== INVOICE CALCULATION / GENERATION ====================
    def generate_single_invoice(
        self,
        student: Student,
        rates: list[TuitionRate],
        registered_subjects: list[Subject],
    ) -> TuitionInvoice | None:
        """Tạo mới hoặc tính lại hóa đơn cho một sinh viên trong học kỳ 2026.2."""
        existing = self.repo.get_invoice_by_student_for_update(student.id)
        if existing and (existing.amount_paid > 0 or existing.status == InvoiceStatus.CANCELLED):
            return None

        items_to_add, total_tuition = self._build_invoice_items(student, rates, registered_subjects)
        amount_due = total_tuition

        if existing is None:
            invoice = TuitionInvoice(
                student_id=student.id,
                total_tuition=total_tuition,
                amount_due=amount_due,
                amount_paid=0,
                status=InvoiceStatus.UNPAID,
                is_stale=False,
                items=items_to_add,
            )
            self.repo.add_invoice(invoice)
        else:
            existing.total_tuition = total_tuition
            existing.amount_due = amount_due
            existing.is_stale = False
            self.repo.delete_invoice_items(existing.id)
            existing.items = items_to_add
            invoice = existing

        return invoice

    @staticmethod
    def _build_invoice_items(
        student: Student,
        rates: list[TuitionRate],
        registered_subjects: list[Subject],
    ) -> tuple[list[TuitionInvoiceItem], int]:
        rate = resolve_tuition_rate(
            rates, student.cohort, student.major, effective_date=settings.semester_start_date
        )
        if registered_subjects and rate is None:
            raise AppError(
                ErrorCode.TUITION_RATE_NOT_FOUND,
                message=f"Chưa có đơn giá học phí cho học kỳ {settings.semester_code}",
            )

        items: list[TuitionInvoiceItem] = []
        total = 0
        if rate is not None:
            for subject in registered_subjects:
                amount = calculate_subject_tuition(
                    subject.effective_tuition_credits, rate.price_per_credit
                )
                total += amount
                items.append(
                    TuitionInvoiceItem(
                        subject_id=subject.id,
                        subject_code=subject.subject_code,
                        subject_name=subject.name,
                        credits=subject.credits,
                        tuition_credits=subject.effective_tuition_credits,
                        price_per_credit=rate.price_per_credit,
                        amount=amount,
                    )
                )
        return items, total

    def generate_invoices(self, request: InvoiceGenerateRequest) -> InvoiceGenerateResult:
        """Tạo/tính lại hóa đơn hàng loạt bằng truy vấn gom nhóm tránh N+1."""
        rates = self.repo.list_rates()
        if not rates and not request.student_id:
            raise AppError(
                ErrorCode.TUITION_RATE_NOT_FOUND,
                message=f"Chưa có bảng đơn giá học phí cho học kỳ {settings.semester_code}",
            )

        students = self.repo.list_students_for_update(request.student_id)
        if request.student_id is not None and not students:
            raise AppError(ErrorCode.NOT_FOUND)
        student_ids = [student.id for student in students]
        student_subjects_map = self.repo.get_registered_students_and_subjects(
            student_id=request.student_id
        )
        existing_by_student = {
            invoice.student_id: invoice
            for invoice in self.repo.list_invoices_for_students_for_update(student_ids)
        }
        total_generated = 0
        total_skipped = 0
        invoices_to_add: list[TuitionInvoice] = []
        invoices_to_update: list[TuitionInvoice] = []
        invoice_items_to_add: list[tuple[TuitionInvoice, list[TuitionInvoiceItem]]] = []

        for student in students:
            subjects = student_subjects_map.get(student.id, [])
            items, total_tuition = self._build_invoice_items(student, rates, subjects)
            amount_due = total_tuition
            existing = existing_by_student.get(student.id)
            if existing and (
                existing.amount_paid > 0 or existing.status == InvoiceStatus.CANCELLED
            ):
                total_skipped += 1
                continue
            if existing is None:
                invoice = TuitionInvoice(
                    student_id=student.id,
                    total_tuition=total_tuition,
                    amount_due=amount_due,
                    amount_paid=0,
                    status=InvoiceStatus.UNPAID,
                    is_stale=False,
                )
                invoices_to_add.append(invoice)
            else:
                invoice = existing
                invoice.total_tuition = total_tuition
                invoice.amount_due = amount_due
                invoice.is_stale = False
                invoices_to_update.append(invoice)
            invoice_items_to_add.append((invoice, items))
            total_generated += 1

        self.repo.delete_invoice_items_for_invoices([item.id for item in invoices_to_update])
        self.db.add_all(invoices_to_add)
        self.db.add_all(invoices_to_update)
        self.db.flush()
        for invoice, items in invoice_items_to_add:
            for item in items:
                item.invoice_id = invoice.id
        self.db.add_all(item for _, items in invoice_items_to_add for item in items)

        self.db.commit()
        return InvoiceGenerateResult(
            total_generated=total_generated,
            total_skipped=total_skipped,
            message=f"Đã tạo/cập nhật {total_generated} hóa đơn ({total_skipped} hóa đơn bỏ qua do đã nộp tiền)",
        )

    # ==================== STUDENT TUITION VIEW ====================
    def get_student_tuition(self, user: User) -> TuitionInvoiceDto:
        student = self.students.get_by_user_id(user.id)
        if student is None:
            raise AppError(ErrorCode.FORBIDDEN)

        invoice = self.repo.get_invoice(student.id)

        if invoice is None:
            # Khóa dòng Student trước nhánh lazy-generate để chống 2 request đồng thời gây IntegrityError
            student = self.students.get_by_user_id_for_update(user.id)
            if student is None:
                raise AppError(ErrorCode.FORBIDDEN)
            invoice = self.repo.get_invoice(student.id)
            if invoice is None:
                subj_map = self.repo.get_registered_students_and_subjects(student.id)
                subjects = subj_map.get(student.id, [])
                if subjects:
                    rates = self.repo.list_rates()
                    if not rates:
                        raise AppError(ErrorCode.TUITION_RATE_NOT_FOUND)
                    self.generate_single_invoice(student, rates, subjects)
                    self.db.commit()
                    invoice = self.repo.get_invoice(student.id)

        if invoice is None:
            return TuitionInvoiceDto(
                id=0,
                student_id=student.id,
                student_code=student.student_code,
                student_name=student.full_name,
                cohort=student.cohort,
                major=student.major,
                total_tuition=0,
                amount_due=0,
                amount_paid=0,
                balance=0,
                status=InvoiceStatus.UNPAID,
                is_stale=False,
                items=[],
                receipts=[],
                created_at=now_vn(),
                updated_at=now_vn(),
            )

        items_dtos = [
            TuitionInvoiceItemDto(
                id=item.id,
                subject_id=item.subject_id,
                subject_code=item.subject_code,
                subject_name=item.subject_name,
                credits=item.credits,
                tuition_credits=float(item.tuition_credits),
                price_per_credit=item.price_per_credit,
                amount=item.amount,
            )
            for item in invoice.items
        ]
        receipts_dtos = [self._receipt_dto(r, student) for r in invoice.receipts]

        balance = max(0, invoice.amount_due - invoice.amount_paid)
        return TuitionInvoiceDto(
            id=invoice.id,
            student_id=student.id,
            student_code=student.student_code,
            student_name=student.full_name,
            cohort=student.cohort,
            major=student.major,
            total_tuition=invoice.total_tuition,
            amount_due=invoice.amount_due,
            amount_paid=invoice.amount_paid,
            balance=balance,
            status=invoice.status,
            is_stale=invoice.is_stale,
            items=items_dtos,
            receipts=receipts_dtos,
            created_at=to_vn(invoice.created_at),
            updated_at=to_vn(invoice.updated_at),
        )

    # ==================== IDEMPOTENT SINGLE PAYMENT & RECEIPT ====================
    def make_payment(self, user: User, request: PaymentCreateRequest) -> ReceiptDto:
        """Thực hiện thanh toán học phí một lần idempotent và phát hành biên lai bất biến."""
        student = self.students.get_by_user_id_for_update(user.id)
        if student is None:
            raise AppError(ErrorCode.FORBIDDEN)

        existing_receipt = self.repo.get_receipt_by_key(
            student.id, request.idempotency_key, for_update=True
        )
        if existing_receipt is not None:
            return self._receipt_dto(existing_receipt, student)

        invoice = self.repo.get_invoice_by_student_for_update(student.id)
        if invoice is None:
            raise AppError(ErrorCode.INVOICE_NOT_FOUND)

        existing_receipt = self.repo.get_receipt_by_key(
            student.id, request.idempotency_key, for_update=True
        )
        if existing_receipt is not None:
            return self._receipt_dto(existing_receipt, student)

        if invoice.status == InvoiceStatus.PAID:
            raise AppError(ErrorCode.INVOICE_ALREADY_PAID)
        if invoice.status == InvoiceStatus.CANCELLED:
            raise AppError(ErrorCode.INVOICE_CANCELLED)

        amount = invoice.amount_due - invoice.amount_paid
        if amount <= 0:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[field_error("invoice", "Hóa đơn không có số tiền cần thanh toán")],
            )

        invoice.amount_paid += amount
        invoice.status = InvoiceStatus.PAID
        invoice.is_stale = False

        snapshot_items = [
            {
                "subjectCode": item.subject_code,
                "subjectName": item.subject_name,
                "credits": item.credits,
                "tuitionCredits": str(item.tuition_credits),
                "pricePerCredit": item.price_per_credit,
                "amount": item.amount,
            }
            for item in invoice.items
        ]

        # Cấp số biên lai trực tiếp từ khóa tự tăng receipt_id (không cần bảng RECEIPT_SEQUENCES)
        receipt = Receipt(
            receipt_no=f"PENDING-{uuid4().hex}",
            invoice_id=invoice.id,
            student_id=student.id,
            amount=amount,
            idempotency_key=request.idempotency_key,
            payment_method="SIMULATED",
            receipt_data={},
        )
        self.repo.add_receipt(receipt)

        receipt_no = f"BL-{settings.semester_code}-{receipt.id:06d}"
        receipt.receipt_no = receipt_no
        receipt.receipt_data = {
            "receiptNo": receipt_no,
            "studentCode": student.student_code,
            "fullName": student.full_name,
            "cohort": student.cohort or "",
            "major": student.major or "",
            "semesterCode": settings.semester_code,
            "semesterName": settings.semester_name,
            "items": snapshot_items,
            "totalTuition": invoice.total_tuition,
            "amountDue": invoice.amount_due,
            "paymentAmount": amount,
            "cumulativePaid": invoice.amount_paid,
            "balanceRemaining": max(0, invoice.amount_due - invoice.amount_paid),
            "amountInWords": number_to_vietnamese_words(amount),
            "paymentMethod": "Thanh toán trực tuyến",
        }
        self.db.commit()

        return self._receipt_dto(receipt, student)

    @staticmethod
    def _receipt_dto(receipt: Receipt, student: Student | None) -> ReceiptDto:
        return ReceiptDto(
            id=receipt.id,
            receipt_no=receipt.receipt_no,
            invoice_id=receipt.invoice_id,
            student_id=receipt.student_id,
            student_code=student.student_code if student else None,
            student_name=student.full_name if student else None,
            amount=receipt.amount,
            amount_in_words=number_to_vietnamese_words(receipt.amount),
            payment_method=receipt.payment_method,
            issued_at=to_vn(receipt.issued_at),
            receipt_data=receipt.receipt_data,
        )

    # ==================== RECEIPTS QUERIES ====================
    def list_student_receipts(self, user: User) -> list[ReceiptDto]:
        student = self.students.get_by_user_id(user.id)
        if student is None:
            raise AppError(ErrorCode.FORBIDDEN)

        entities = self.repo.list_receipts_by_student(student.id)
        return [self._receipt_dto(r, student) for r in entities]

    def get_receipt(self, user: User, receipt_id: int) -> ReceiptDto:
        receipt = self.repo.get_receipt_by_id(receipt_id)
        if receipt is None:
            raise AppError(ErrorCode.NOT_FOUND)

        if user.role == Role.STUDENT:
            student = self.students.get_by_user_id(user.id)
            if student is None or receipt.student_id != student.id:
                raise AppError(ErrorCode.FORBIDDEN)
        elif user.role != Role.ADMIN:
            raise AppError(ErrorCode.FORBIDDEN)

        return self._receipt_dto(receipt, receipt.student)

    # ==================== ADMIN INVOICES & SUMMARY ====================
    def list_admin_invoices(
        self,
        status: InvoiceStatus | str | None,
        student_code: str | None,
        paging: PageParams,
    ) -> Page[TuitionInvoiceDto]:
        st_enum = InvoiceStatus(status) if status else None
        invoices, total = self.repo.list_invoices(
            status=st_enum,
            student_code=student_code,
            offset=paging.offset,
            limit=paging.size,
        )

        dtos = [
            TuitionInvoiceDto(
                id=inv.id,
                student_id=inv.student_id,
                student_code=inv.student.student_code if inv.student else "",
                student_name=inv.student.full_name if inv.student else "",
                cohort=inv.student.cohort if inv.student else None,
                major=inv.student.major if inv.student else None,
                total_tuition=inv.total_tuition,
                amount_due=inv.amount_due,
                amount_paid=inv.amount_paid,
                balance=max(0, inv.amount_due - inv.amount_paid),
                status=inv.status,
                is_stale=inv.is_stale,
                items=[],
                receipts=[],
                created_at=to_vn(inv.created_at),
                updated_at=to_vn(inv.updated_at),
            )
            for inv in invoices
        ]
        return Page.of(dtos, paging, total)

    def get_summary(self) -> TuitionSummaryDto:
        data = self.repo.get_summary()
        return TuitionSummaryDto(
            total_invoices=data["totalInvoices"],
            total_amount_due=data["totalAmountDue"],
            total_amount_paid=data["totalAmountPaid"],
            total_balance=data["totalBalance"],
            paid_count=data["paidCount"],
            unpaid_count=data["unpaidCount"],
        )
