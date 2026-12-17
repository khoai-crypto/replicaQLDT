from sqlalchemy import delete, func, or_, select, update
from sqlalchemy.engine import CursorResult
from sqlalchemy.orm import joinedload

from app.entity.auth.lecturer import Lecturer
from app.entity.auth.user import User
from app.entity.catalog.course_section import CourseSection, WeekType
from app.entity.catalog.subject import Subject
from app.entity.registration.registration import Registration
from app.repository.base import BaseRepository


class SectionRepository(BaseRepository):
    def get_by_id(self, section_id: int) -> CourseSection | None:
        stmt = (
            select(CourseSection)
            .options(
                joinedload(CourseSection.subject),
                joinedload(CourseSection.lecturer).joinedload(Lecturer.user),
                joinedload(CourseSection.room),
            )
            .where(CourseSection.id == section_id)
        )
        return self.db.scalars(stmt).first()

    def get_by_id_for_update(self, section_id: int) -> CourseSection | None:
        stmt = select(CourseSection).where(CourseSection.id == section_id).with_for_update()
        return self.db.scalars(stmt).first()

    def search(
        self,
        subject_id: int | None,
        keyword: str | None,
        unit_keyword: str | None,
        lecturer_keyword: str | None,
        offset: int,
        limit: int,
        sort: str | None,
    ) -> tuple[list[CourseSection], int]:
        """Trả (danh sách CourseSection, tổng số) trong học kỳ mặc định 2026.2."""
        stmt = (
            select(CourseSection)
            .join(CourseSection.subject)
            .options(
                joinedload(CourseSection.subject),
                joinedload(CourseSection.lecturer).joinedload(Lecturer.user),
                joinedload(CourseSection.room),
            )
        )
        count_stmt = select(func.count(CourseSection.id)).join(CourseSection.subject)

        if subject_id is not None:
            stmt = stmt.where(CourseSection.subject_id == subject_id)
            count_stmt = count_stmt.where(CourseSection.subject_id == subject_id)

        if keyword:
            kw = f"%{keyword.strip()}%"
            condition = or_(
                CourseSection.section_code.ilike(kw),
                Subject.subject_code.ilike(kw),
                Subject.name.ilike(kw),
            )
            stmt = stmt.where(condition)
            count_stmt = count_stmt.where(condition)

        if unit_keyword:
            unit_kw = f"%{unit_keyword.strip()}%"
            unit_condition = Subject.description.ilike(unit_kw)
            stmt = stmt.where(unit_condition)
            count_stmt = count_stmt.where(unit_condition)

        if lecturer_keyword:
            lecturer_kw = f"%{lecturer_keyword.strip()}%"
            lecturer_ids = (
                select(Lecturer.id)
                .join(User, Lecturer.user_id == User.id)
                .where(
                    or_(
                        User.full_name.ilike(lecturer_kw), Lecturer.lecturer_code.ilike(lecturer_kw)
                    )
                )
            )
            lecturer_condition = CourseSection.lecturer_id.in_(lecturer_ids)
            stmt = stmt.where(lecturer_condition)
            count_stmt = count_stmt.where(lecturer_condition)

        total = self.db.scalar(count_stmt) or 0
        stmt = (
            stmt.order_by(
                CourseSection.day_of_week.asc(),
                CourseSection.start_period.asc(),
                CourseSection.id.asc(),
            )
            .offset(offset)
            .limit(limit)
        )
        items = list(self.db.scalars(stmt).all())
        return items, total

    def list_by_lecturer(self, lecturer_id: int) -> list[CourseSection]:
        stmt = (
            select(CourseSection)
            .options(
                joinedload(CourseSection.subject),
                joinedload(CourseSection.lecturer).joinedload(Lecturer.user),
                joinedload(CourseSection.room),
            )
            .where(CourseSection.lecturer_id == lecturer_id)
            .order_by(
                CourseSection.day_of_week.asc(),
                CourseSection.start_period.asc(),
                CourseSection.id.asc(),
            )
        )
        return list(self.db.scalars(stmt).all())

    def exists_by_code(self, section_code: str) -> bool:
        stmt = select(CourseSection.id).where(CourseSection.section_code == section_code)
        return self.db.scalars(stmt).first() is not None

    def count_registrations(self, section_id: int) -> int:
        stmt = select(func.count(Registration.id)).where(Registration.section_id == section_id)
        return self.db.scalar(stmt) or 0

    def list_registered_student_ids(self, section_id: int) -> list[int]:
        stmt = (
            select(Registration.student_id)
            .where(Registration.section_id == section_id)
            .order_by(Registration.student_id.asc())
        )
        return list(self.db.scalars(stmt).all())

    def delete_registrations_of_section(self, section_id: int) -> None:
        self.db.execute(delete(Registration).where(Registration.section_id == section_id))
        self.db.flush()

    def add(self, section: CourseSection) -> CourseSection:
        self.db.add(section)
        self.db.flush()
        return section

    def delete(self, section: CourseSection) -> None:
        self.db.delete(section)
        self.db.flush()

    def find_room_or_lecturer_conflict_details(
        self,
        *,
        room_id: int,
        lecturer_id: int,
        day_of_week: int,
        start_period: int,
        end_period: int,
        start_week: int,
        end_week: int,
        week_type: WeekType | str = WeekType.ALL,
        target_section_code: str = "__TARGET__",
        exclude_section_id: int | None = None,
    ) -> list[tuple[CourseSection, dict]]:
        stmt = (
            select(CourseSection)
            .options(joinedload(CourseSection.subject))
            .where(
                CourseSection.day_of_week == day_of_week,
                or_(CourseSection.room_id == room_id, CourseSection.lecturer_id == lecturer_id),
            )
        )
        if exclude_section_id is not None:
            stmt = stmt.where(CourseSection.id != exclude_section_id)
        candidates = list(self.db.scalars(stmt).all())
        if not candidates:
            return []

        from app.service.timetable.conflict_engine import find_conflicts

        target = {
            "sectionCode": target_section_code,
            "dayOfWeek": day_of_week,
            "startPeriod": start_period,
            "endPeriod": end_period,
            "startWeek": start_week,
            "endWeek": end_week,
            "weekType": week_type.value if isinstance(week_type, WeekType) else str(week_type),
            "roomId": room_id,
            "lecturerId": lecturer_id,
        }
        conflicts = find_conflicts([target, *candidates])
        if not conflicts:
            return []

        by_code = {section.section_code: section for section in candidates}
        return [
            (
                by_code[conflict["sectionB"]],
                {
                    **conflict,
                    "sectionA": conflict["sectionA"],
                    "sectionB": by_code[conflict["sectionB"]].section_code,
                },
            )
            for conflict in conflicts
            if conflict["sectionA"] == target_section_code and conflict["sectionB"] in by_code
        ]

    def increment_enrollment_if_available(self, section_id: int) -> bool:
        result: CursorResult = self.db.execute(  # type: ignore[assignment]
            update(CourseSection)
            .where(
                CourseSection.id == section_id,
                CourseSection.current_enrollment < CourseSection.max_capacity,
            )
            .values(current_enrollment=CourseSection.current_enrollment + 1)
        )
        return result.rowcount == 1

    def decrement_enrollment(self, section_id: int) -> None:
        self.db.execute(
            update(CourseSection)
            .where(CourseSection.id == section_id, CourseSection.current_enrollment > 0)
            .values(current_enrollment=CourseSection.current_enrollment - 1)
        )
