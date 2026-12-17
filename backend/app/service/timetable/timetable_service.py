from datetime import timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError, field_error
from app.core.timeutil import today_vn
from app.dto.catalog.catalog import Section
from app.dto.common import ItemList
from app.dto.timetable.timetable import Timetable, TimetableItem
from app.entity.auth.user import User
from app.entity.catalog.course_section import active_weeks_of
from app.repository.auth.user_repository import LecturerRepository, StudentRepository
from app.repository.catalog.section_repository import SectionRepository
from app.repository.registration.registration_repository import RegistrationRepository


class TimetableService:
    """UC007 (thời khóa biểu sinh viên), UC008 (lịch dạy giảng viên) trong học kỳ mặc định 2026.2."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.sections = SectionRepository(db)
        self.registrations = RegistrationRepository(db)
        self.students = StudentRepository(db)
        self.lecturers = LecturerRepository(db)

    @staticmethod
    def _resolve_week_and_dates(week: int | None):
        num_weeks = settings.semester_num_weeks
        current_week = settings.week_of_semester(today_vn())
        target_week = (
            week if week is not None else (current_week if current_week is not None else 1)
        )

        if target_week < 1 or target_week > num_weeks:
            raise AppError(
                ErrorCode.INVALID_WEEK,
                details=[field_error("week", f"Tuần phải nằm trong khoảng từ 1 đến {num_weeks}")],
            )

        week_start_date = settings.semester_start_date + timedelta(days=(target_week - 1) * 7)
        week_end_date = week_start_date + timedelta(days=6)
        return target_week, current_week, num_weeks, week_start_date, week_end_date

    def student_timetable(self, user: User, week: int | None) -> Timetable:
        student = self.students.get_by_user_id(user.id)
        if student is None:
            raise AppError(ErrorCode.FORBIDDEN)

        target_week, current_week, num_weeks, week_start_date, week_end_date = (
            self._resolve_week_and_dates(week)
        )

        regs = self.registrations.list_by_student(student.id)
        items: list[TimetableItem] = []
        for r in regs:
            s = r.section
            if target_week in active_weeks_of(s.start_week, s.end_week, s.week_type):
                class_date = week_start_date + timedelta(days=s.day_of_week - 2)
                items.append(
                    TimetableItem(
                        section_id=s.id,
                        section_code=s.section_code,
                        subject_code=s.subject.subject_code,
                        subject_name=s.subject.name,
                        day_of_week=s.day_of_week,
                        date=class_date,
                        start_period=s.start_period,
                        end_period=s.end_period,
                        room_code=s.room.room_code,
                        lecturer_name=s.lecturer.full_name,
                        start_week=s.start_week,
                        end_week=s.end_week,
                        week_type=s.week_type,
                    )
                )

        items.sort(key=lambda x: (x.day_of_week, x.start_period))
        return Timetable(
            week=target_week,
            current_week=current_week,
            num_weeks=num_weeks,
            week_start_date=week_start_date,
            week_end_date=week_end_date,
            items=items,
        )

    def lecturer_timetable(self, user: User, week: int | None) -> Timetable:
        lecturer = self.lecturers.get_by_user_id(user.id)
        if lecturer is None:
            raise AppError(ErrorCode.FORBIDDEN)

        target_week, current_week, num_weeks, week_start_date, week_end_date = (
            self._resolve_week_and_dates(week)
        )

        sections = self.sections.list_by_lecturer(lecturer.id)
        items: list[TimetableItem] = []
        for s in sections:
            if target_week in active_weeks_of(s.start_week, s.end_week, s.week_type):
                class_date = week_start_date + timedelta(days=s.day_of_week - 2)
                items.append(
                    TimetableItem(
                        section_id=s.id,
                        section_code=s.section_code,
                        subject_code=s.subject.subject_code,
                        subject_name=s.subject.name,
                        day_of_week=s.day_of_week,
                        date=class_date,
                        start_period=s.start_period,
                        end_period=s.end_period,
                        room_code=s.room.room_code,
                        lecturer_name=s.lecturer.full_name,
                        start_week=s.start_week,
                        end_week=s.end_week,
                        week_type=s.week_type,
                    )
                )

        items.sort(key=lambda x: (x.day_of_week, x.start_period))
        return Timetable(
            week=target_week,
            current_week=current_week,
            num_weeks=num_weeks,
            week_start_date=week_start_date,
            week_end_date=week_end_date,
            items=items,
        )

    def lecturer_sections(self, user: User) -> ItemList[Section]:
        lecturer = self.lecturers.get_by_user_id(user.id)
        if lecturer is None:
            raise AppError(ErrorCode.FORBIDDEN)

        sections = self.sections.list_by_lecturer(lecturer.id)
        items = [Section.model_validate(s) for s in sections]
        return ItemList[Section](items=items)
