from __future__ import annotations

from sqlalchemy import case, delete, func, select, update
from sqlalchemy.orm import joinedload, lazyload, selectinload

from app.entity.auth.student import Student
from app.entity.catalog.course_section import CourseSection
from app.entity.catalog.subject import Subject
from app.entity.registration.registration import Registration
from app.entity.tuition.receipt import Receipt
from app.entity.tuition.tuition_invoice import InvoiceStatus, TuitionInvoice
from app.entity.tuition.tuition_invoice_item import TuitionInvoiceItem
from app.entity.tuition.tuition_rate import TuitionRate
from app.repository.base import BaseRepository


class TuitionRepository(BaseRepository):
    def list_students_for_update(self, student_id: int | None = None) -> list[Student]:
        stmt = select(Student).options(lazyload(Student.user)).order_by(Student.id)
        if student_id is not None:
            stmt = stmt.where(Student.id == student_id)
        return list(self.db.scalars(stmt.with_for_update()).all())

    def lock_students_by_ids(self, student_ids: list[int]) -> list[Student]:
        if not student_ids:
            return []
        stmt = (
            select(Student)
            .options(lazyload(Student.user))
            .where(Student.id.in_(sorted(set(student_ids))))
            .order_by(Student.id)
            .with_for_update()
        )
        return list(self.db.scalars(stmt).all())

    # ==================== TUITION RATES ====================
    def list_student_majors(self) -> list[str]:
        stmt = (
            select(Student.major)
            .where(Student.major.is_not(None), func.trim(Student.major) != "")
            .distinct()
            .order_by(Student.major.asc())
        )
        return list(self.db.scalars(stmt).all())

    def list_rates(self, *, for_update: bool = False) -> list[TuitionRate]:
        stmt = select(TuitionRate).order_by(TuitionRate.id.asc())
        if for_update:
            stmt = stmt.with_for_update()
        return list(self.db.scalars(stmt).all())

    def get_rate_by_id(self, rate_id: int, *, for_update: bool = False) -> TuitionRate | None:
        stmt = select(TuitionRate).where(TuitionRate.id == rate_id)
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def add_rate(self, rate: TuitionRate) -> TuitionRate:
        self.db.add(rate)
        self.db.flush()
        return rate

    def delete_rate(self, rate: TuitionRate) -> None:
        self.db.delete(rate)
        self.db.flush()

    def mark_invoices_stale(self, student_id: int | None = None) -> None:
        stmt = update(TuitionInvoice).where(TuitionInvoice.is_stale.is_(False))
        if student_id is not None:
            stmt = stmt.where(TuitionInvoice.student_id == student_id)
        self.db.execute(stmt.values(is_stale=True))

    # ==================== TUITION INVOICES ====================
    def get_invoice(self, student_id: int) -> TuitionInvoice | None:
        stmt = (
            select(TuitionInvoice)
            .options(
                joinedload(TuitionInvoice.student).joinedload(Student.user),
                selectinload(TuitionInvoice.items).joinedload(TuitionInvoiceItem.subject),
                selectinload(TuitionInvoice.receipts),
            )
            .where(TuitionInvoice.student_id == student_id)
            .execution_options(populate_existing=True)
        )
        return self.db.scalars(stmt).first()

    def get_invoice_by_student_for_update(self, student_id: int) -> TuitionInvoice | None:
        stmt = (
            select(TuitionInvoice).where(TuitionInvoice.student_id == student_id).with_for_update()
        )
        return self.db.scalars(stmt).first()

    def list_invoices_for_students_for_update(self, student_ids: list[int]) -> list[TuitionInvoice]:
        if not student_ids:
            return []
        stmt = (
            select(TuitionInvoice)
            .where(TuitionInvoice.student_id.in_(student_ids))
            .order_by(TuitionInvoice.student_id)
            .with_for_update()
        )
        return list(self.db.scalars(stmt).all())

    def list_invoices(
        self,
        status: InvoiceStatus | None,
        student_code: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[TuitionInvoice], int]:
        base_stmt = select(TuitionInvoice).join(Student, TuitionInvoice.student_id == Student.id)
        count_stmt = select(func.count(TuitionInvoice.id)).join(
            Student, TuitionInvoice.student_id == Student.id
        )

        if status is not None:
            base_stmt = base_stmt.where(TuitionInvoice.status == status)
            count_stmt = count_stmt.where(TuitionInvoice.status == status)

        if student_code:
            kw = f"%{student_code.strip()}%"
            base_stmt = base_stmt.where(Student.student_code.ilike(kw))
            count_stmt = count_stmt.where(Student.student_code.ilike(kw))

        total = self.db.scalar(count_stmt) or 0
        items_stmt = (
            base_stmt.options(
                joinedload(TuitionInvoice.student).joinedload(Student.user),
                joinedload(TuitionInvoice.items),
                joinedload(TuitionInvoice.receipts),
            )
            .order_by(Student.student_code.asc())
            .offset(offset)
            .limit(limit)
        )
        return list(self.db.scalars(items_stmt).unique().all()), total

    def get_summary(self) -> dict[str, int]:
        totals = self.db.execute(
            select(
                func.count(TuitionInvoice.id),
                func.coalesce(func.sum(TuitionInvoice.amount_due), 0),
                func.coalesce(func.sum(TuitionInvoice.amount_paid), 0),
                func.coalesce(
                    func.sum(case((TuitionInvoice.status == InvoiceStatus.PAID, 1), else_=0)), 0
                ),
                func.coalesce(
                    func.sum(case((TuitionInvoice.status == InvoiceStatus.UNPAID, 1), else_=0)), 0
                ),
            )
        ).one()
        total_invoices, total_due, total_paid, paid_cnt, unpaid_cnt = totals

        return {
            "totalInvoices": int(total_invoices or 0),
            "totalAmountDue": int(total_due or 0),
            "totalAmountPaid": int(total_paid or 0),
            "totalBalance": max(0, int(total_due or 0) - int(total_paid or 0)),
            "paidCount": int(paid_cnt or 0),
            "unpaidCount": int(unpaid_cnt or 0),
        }

    def add_invoice(self, invoice: TuitionInvoice) -> TuitionInvoice:
        self.db.add(invoice)
        self.db.flush()
        return invoice

    def delete_invoice_items(self, invoice_id: int) -> None:
        self.db.execute(
            delete(TuitionInvoiceItem).where(TuitionInvoiceItem.invoice_id == invoice_id)
        )
        self.db.flush()

    def delete_invoice_items_for_invoices(self, invoice_ids: list[int]) -> None:
        if invoice_ids:
            self.db.execute(
                delete(TuitionInvoiceItem).where(TuitionInvoiceItem.invoice_id.in_(invoice_ids))
            )

    # ==================== RECEIPTS (MERGED PAYMENT + RECEIPT) ====================
    def get_receipt_by_key(
        self, student_id: int, idempotency_key: str, *, for_update: bool = False
    ) -> Receipt | None:
        stmt = select(Receipt).where(
            Receipt.student_id == student_id,
            Receipt.idempotency_key == idempotency_key,
        )
        if for_update:
            stmt = stmt.with_for_update()
        return self.db.scalars(stmt).first()

    def get_receipt_by_id(self, receipt_id: int) -> Receipt | None:
        stmt = (
            select(Receipt)
            .options(
                joinedload(Receipt.student).joinedload(Student.user),
                joinedload(Receipt.invoice),
            )
            .where(Receipt.id == receipt_id)
        )
        return self.db.scalars(stmt).first()

    def list_receipts_by_student(self, student_id: int) -> list[Receipt]:
        stmt = (
            select(Receipt)
            .options(
                joinedload(Receipt.student).joinedload(Student.user),
                joinedload(Receipt.invoice),
            )
            .where(Receipt.student_id == student_id)
            .order_by(Receipt.id.desc())
        )
        return list(self.db.scalars(stmt).all())

    def add_receipt(self, receipt: Receipt) -> Receipt:
        self.db.add(receipt)
        self.db.flush()
        return receipt

    # ==================== BATCH HELPERS ====================
    def get_registered_students_and_subjects(
        self,
        student_id: int | None = None,
        student_ids: list[int] | None = None,
    ) -> dict[int, list[Subject]]:
        """Lấy danh sách môn học đã đăng ký theo từng sinh viên trong 1 query tránh N+1."""
        stmt = (
            select(Registration.student_id, Subject)
            .join(CourseSection, Registration.section_id == CourseSection.id)
            .join(Subject, CourseSection.subject_id == Subject.id)
        )
        if student_id is not None:
            stmt = stmt.where(Registration.student_id == student_id)
        elif student_ids is not None:
            if not student_ids:
                return {}
            stmt = stmt.where(Registration.student_id.in_(student_ids))

        rows = self.db.execute(stmt).all()
        result: dict[int, list[Subject]] = {}
        for sid, subj in rows:
            result.setdefault(sid, []).append(subj)
        return result
