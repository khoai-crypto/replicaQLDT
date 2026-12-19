from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.error_codes import ErrorCode
from app.core.exceptions import AppError, field_error
from app.core.timeutil import to_vn
from app.dto.catalog.catalog import (
    LecturerRef,
    Lookups,
    RoomRef,
    Section,
    SectionCreateRequest,
    SectionStudent,
    SectionStudentList,
    SectionUpdateRequest,
    SubjectRef,
)
from app.dto.common import Page, PageParams
from app.entity.auth.student import Student
from app.entity.auth.user import Role, User
from app.entity.catalog.course_section import CourseSection, WeekType, active_weeks_of
from app.entity.registration.registration import Registration
from app.repository.auth.user_repository import LecturerRepository, StudentRepository
from app.repository.catalog.lookup_repository import LookupRepository
from app.repository.catalog.section_repository import SectionRepository
from app.repository.catalog.subject_repository import SubjectRepository
from app.repository.registration.academic_records_repository import AcademicRecordsRepository
from app.repository.registration.registration_repository import RegistrationRepository


def _compute_scheduled_dates(
    day_of_week: int, start_week: int, end_week: int, week_type: WeekType
) -> set[date]:
    first_date = settings.semester_start_date + timedelta(days=day_of_week - 2)
    return {
        first_date + timedelta(weeks=w - 1)
        for w in active_weeks_of(start_week, end_week, week_type)
    }


class SectionService:
    """UC002 (CRUD lớp học phần), UC003 và UC009 (danh sách sinh viên của lớp)."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.sections = SectionRepository(db)
        self.registrations = RegistrationRepository(db)
        self.academic_records = AcademicRecordsRepository(db)
        self.lookups = LookupRepository(db)
        self.subjects = SubjectRepository(db)
        self.lecturers = LecturerRepository(db)
        self.students = StudentRepository(db)

    def list(
        self,
        user: User,
        subject_id: int | None,
        keyword: str | None,
        unit_keyword: str | None,
        lecturer_keyword: str | None,
        paging: PageParams,
    ) -> Page[Section]:
        items, total = self.sections.search(
            subject_id=subject_id,
            keyword=keyword,
            unit_keyword=unit_keyword,
            lecturer_keyword=lecturer_keyword,
            offset=paging.offset,
            limit=paging.size,
            sort=paging.sort,
        )

        registered_ids: set[int] = set()
        if user.role == Role.STUDENT:
            student = self.students.get_by_user_id(user.id)
            if student:
                registered_ids = self.registrations.registered_section_ids_for_student(student.id)

        dtos: list[Section] = []
        for s in items:
            dto = Section.model_validate(s)
            if user.role == Role.STUDENT:
                dto.registered_by_me = s.id in registered_ids
            else:
                dto.registered_by_me = None
            dtos.append(dto)

        return Page.of(dtos, paging, total)

    def get(self, section_id: int) -> Section:
        entity = self.sections.get_by_id(section_id)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)
        return Section.model_validate(entity)

    def get_lookups(self) -> Lookups:
        subjects = [SubjectRef.model_validate(s) for s in self.lookups.list_subjects()]
        lecturers = [
            LecturerRef(id=lec.id, lecturer_code=lec.lecturer_code, full_name=lec.full_name)
            for lec in self.lookups.list_lecturers()
        ]
        rooms = [RoomRef.model_validate(r) for r in self.lookups.list_rooms()]
        return Lookups(subjects=subjects, lecturers=lecturers, rooms=rooms)

    def create(self, request: SectionCreateRequest) -> Section:
        subject = self.subjects.get_by_id(request.subject_id)
        if subject is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("subjectId", "Môn học không tồn tại")]
            )

        lecturer = self.lecturers.get_by_id(request.lecturer_id)
        if lecturer is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("lecturerId", "Giảng viên không tồn tại")]
            )

        room = self.lookups.get_room_by_id(request.room_id)
        if room is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("roomId", "Phòng học không tồn tại")]
            )

        if self.sections.exists_by_code(request.section_code):
            raise AppError(
                ErrorCode.DUPLICATE_CODE,
                details=[field_error("sectionCode", "Mã lớp học phần đã tồn tại")],
            )

        if request.end_week > settings.semester_num_weeks:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[
                    field_error(
                        "endWeek",
                        f"Tuần kết thúc không được vượt quá số tuần của học kỳ ({settings.semester_num_weeks})",
                    )
                ],
            )

        if request.max_capacity > room.capacity:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[
                    field_error(
                        "maxCapacity",
                        f"Sĩ số tối đa ({request.max_capacity}) vượt quá sức chứa phòng ({room.capacity})",
                    )
                ],
            )

        self.db.execute(
            select(lecturer.__class__).where(lecturer.__class__.id == lecturer.id).with_for_update()
        )
        self.db.execute(
            select(room.__class__).where(room.__class__.id == room.id).with_for_update()
        )

        conflicts = self.sections.find_room_or_lecturer_conflict_details(
            room_id=request.room_id,
            lecturer_id=request.lecturer_id,
            day_of_week=request.day_of_week,
            start_period=request.start_period,
            end_period=request.end_period,
            start_week=request.start_week,
            end_week=request.end_week,
            week_type=request.week_type,
            target_section_code=request.section_code,
        )
        if conflicts:
            conflict_details = [
                {
                    **detail,
                    "field": "roomId" if detail["type"] == "ROOM" else "lecturerId",
                }
                for _, detail in conflicts
            ]
            raise AppError(ErrorCode.SCHEDULE_CONFLICT, details=conflict_details)

        entity = CourseSection(
            section_code=request.section_code,
            subject_id=request.subject_id,
            lecturer_id=request.lecturer_id,
            room_id=request.room_id,
            day_of_week=request.day_of_week,
            start_period=request.start_period,
            end_period=request.end_period,
            start_week=request.start_week,
            end_week=request.end_week,
            week_type=request.week_type,
            max_capacity=request.max_capacity,
            current_enrollment=0,
        )
        self.sections.add(entity)
        self.db.commit()
        loaded = self.sections.get_by_id(entity.id)
        return Section.model_validate(loaded)

    def update(self, section_id: int, request: SectionUpdateRequest) -> Section:
        self.sections.get_by_id_for_update(section_id)
        entity = self.sections.get_by_id(section_id)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)

        subject = self.subjects.get_by_id(request.subject_id)
        if subject is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("subjectId", "Môn học không tồn tại")]
            )

        lecturer = self.lecturers.get_by_id(request.lecturer_id)
        if lecturer is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("lecturerId", "Giảng viên không tồn tại")]
            )

        room = self.lookups.get_room_by_id(request.room_id)
        if room is None:
            raise AppError(
                ErrorCode.NOT_FOUND, details=[field_error("roomId", "Phòng học không tồn tại")]
            )

        if request.end_week > settings.semester_num_weeks:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[
                    field_error(
                        "endWeek",
                        f"Tuần kết thúc không được vượt quá số tuần của học kỳ ({settings.semester_num_weeks})",
                    )
                ],
            )

        if request.max_capacity > room.capacity:
            raise AppError(
                ErrorCode.VALIDATION_ERROR,
                details=[
                    field_error(
                        "maxCapacity",
                        f"Sĩ số tối đa ({request.max_capacity}) vượt quá sức chứa phòng ({room.capacity})",
                    )
                ],
            )

        if request.max_capacity < entity.current_enrollment:
            raise AppError(
                ErrorCode.CAPACITY_BELOW_ENROLLMENT,
                details=[
                    field_error(
                        "maxCapacity",
                        f"Sĩ số tối đa không được nhỏ hơn số sinh viên đã đăng ký ({entity.current_enrollment})",
                    )
                ],
            )

        if entity.current_enrollment > 0 and request.subject_id != entity.subject_id:
            raise AppError(
                ErrorCode.SECTION_HAS_REGISTRATIONS,
                message="Lớp học phần đã có sinh viên đăng ký, không thể đổi môn học",
            )

        self.db.execute(
            select(lecturer.__class__).where(lecturer.__class__.id == lecturer.id).with_for_update()
        )
        self.db.execute(
            select(room.__class__).where(room.__class__.id == room.id).with_for_update()
        )

        conflicts = self.sections.find_room_or_lecturer_conflict_details(
            room_id=request.room_id,
            lecturer_id=request.lecturer_id,
            day_of_week=request.day_of_week,
            start_period=request.start_period,
            end_period=request.end_period,
            start_week=request.start_week,
            end_week=request.end_week,
            week_type=request.week_type,
            target_section_code=entity.section_code,
            exclude_section_id=section_id,
        )
        if conflicts:
            conflict_details = [
                {
                    **detail,
                    "field": "roomId" if detail["type"] == "ROOM" else "lecturerId",
                }
                for _, detail in conflicts
            ]
            raise AppError(ErrorCode.SCHEDULE_CONFLICT, details=conflict_details)

        schedule_changed = (
            request.day_of_week != entity.day_of_week
            or request.start_period != entity.start_period
            or request.end_period != entity.end_period
            or request.start_week != entity.start_week
            or request.end_week != entity.end_week
            or request.week_type != entity.week_type
        )
        if schedule_changed:
            existing_att_dates = self.academic_records.list_attendance_dates(section_id)
            if existing_att_dates:
                new_dates = _compute_scheduled_dates(
                    request.day_of_week, request.start_week, request.end_week, request.week_type
                )
                if not existing_att_dates.issubset(new_dates):
                    raise AppError(
                        ErrorCode.SECTION_HAS_ACADEMIC_RECORDS,
                        message="Không thể đổi lịch làm mất các buổi học đã được điểm danh",
                    )

        if schedule_changed and self.sections.count_registrations(section_id) > 0:
            from app.service.timetable.conflict_engine import find_conflicts

            stmt = (
                select(Student.student_code, CourseSection)
                .join(Registration, Registration.section_id == CourseSection.id)
                .join(Student, Registration.student_id == Student.id)
                .where(
                    Registration.student_id.in_(
                        select(Registration.student_id).where(Registration.section_id == entity.id)
                    ),
                    CourseSection.id != entity.id,
                    CourseSection.day_of_week == request.day_of_week,
                )
            )
            other_rows = self.db.execute(stmt).all()
            if other_rows:
                target_slot = {
                    "sectionCode": entity.section_code,
                    "dayOfWeek": request.day_of_week,
                    "startPeriod": request.start_period,
                    "endPeriod": request.end_period,
                    "startWeek": request.start_week,
                    "endWeek": request.end_week,
                    "weekType": request.week_type.value,
                }
                student_conflict_details = []
                for student_code, other_section in other_rows:
                    slot_conflicts = find_conflicts([target_slot, other_section])
                    if slot_conflicts:
                        student_conflict_details.extend(
                            {
                                **conflict,
                                "field": "schedule",
                                "studentCode": student_code,
                                "message": (
                                    f"[STUDENT] Sinh viên {student_code} bị trùng lịch giữa lớp "
                                    f"{entity.section_code} và {other_section.section_code}"
                                ),
                                "type": "STUDENT",
                            }
                            for conflict in slot_conflicts
                        )
                if student_conflict_details:
                    raise AppError(ErrorCode.SCHEDULE_CONFLICT, details=student_conflict_details)

        entity.subject = subject
        entity.lecturer = lecturer
        entity.room = room
        entity.day_of_week = request.day_of_week
        entity.start_period = request.start_period
        entity.end_period = request.end_period
        entity.start_week = request.start_week
        entity.end_week = request.end_week
        entity.week_type = request.week_type
        entity.max_capacity = request.max_capacity

        self.db.commit()
        self.db.expire(entity)
        loaded = self.sections.get_by_id(entity.id)
        return Section.model_validate(loaded)

    def delete(self, section_id: int) -> None:
        """Admin được quyền xóa bất kỳ lớp nào đã mở: tự động xóa cascade điểm, cột điểm,
        điểm danh, đăng ký của lớp và đồng bộ lại hóa đơn học phí cho sinh viên bị ảnh hưởng."""
        entity = self.sections.get_by_id_for_update(section_id)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)

        from app.repository.tuition.tuition_repository import TuitionRepository
        from app.service.tuition.tuition_service import TuitionService

        affected_student_ids = self.sections.list_registered_student_ids(section_id)
        tuition_repo = TuitionRepository(self.db)
        locked_students = tuition_repo.lock_students_by_ids(affected_student_ids)

        self.academic_records.delete_all_section_records(section_id)
        self.sections.delete_registrations_of_section(section_id)
        self.sections.delete(entity)

        if locked_students:
            rates = tuition_repo.list_rates()
            tuition_svc = TuitionService(self.db)
            subj_map = tuition_repo.get_registered_students_and_subjects(
                student_ids=affected_student_ids
            )
            for student in locked_students:
                inv = tuition_repo.get_invoice_by_student_for_update(student.id)
                if inv is not None:
                    if inv.amount_paid == 0:
                        if rates or not subj_map.get(student.id):
                            tuition_svc.generate_single_invoice(
                                student, rates, subj_map.get(student.id, [])
                            )
                    else:
                        inv.is_stale = True

        self.db.commit()

    def list_students(self, user: User, section_id: int) -> SectionStudentList:
        entity = self.sections.get_by_id(section_id)
        if entity is None:
            raise AppError(ErrorCode.NOT_FOUND)

        if user.role == Role.LECTURER:
            lecturer = self.lecturers.get_by_user_id(user.id)
            if lecturer is None or entity.lecturer_id != lecturer.id:
                raise AppError(ErrorCode.FORBIDDEN)

        registrations = self.registrations.list_students_of_section(section_id)
        items: list[SectionStudent] = []
        for r in registrations:
            items.append(
                SectionStudent(
                    id=r.student.id,
                    student_code=r.student.student_code,
                    full_name=r.student.full_name,
                    email=r.student.email,
                    cohort=r.student.cohort,
                    major=r.student.major,
                    registered_at=to_vn(r.registered_at),
                )
            )

        return SectionStudentList(
            section_id=entity.id,
            section_code=entity.section_code,
            current_enrollment=entity.current_enrollment,
            max_capacity=entity.max_capacity,
            items=items,
        )
