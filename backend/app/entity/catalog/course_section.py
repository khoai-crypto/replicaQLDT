import enum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Enum, ForeignKey, Index, SmallInteger, String
from sqlalchemy.dialects.mysql import TINYINT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.entity.base import Base, BigInt

if TYPE_CHECKING:
    from app.entity.auth.lecturer import Lecturer
    from app.entity.catalog.room import Room
    from app.entity.catalog.subject import Subject


class WeekType(str, enum.Enum):
    ALL = "ALL"
    ODD = "ODD"
    EVEN = "EVEN"


def active_weeks_of(
    start_week: int, end_week: int, week_type: WeekType | str = WeekType.ALL
) -> set[int]:
    """Tập các tuần thực học trong khoảng [start_week, end_week] theo kiểu tuần ALL/ODD/EVEN."""
    wt = week_type.value if isinstance(week_type, WeekType) else str(week_type or "ALL").upper()
    return {
        w
        for w in range(start_week, end_week + 1)
        if wt == "ALL" or (wt == "ODD" and w % 2 == 1) or (wt == "EVEN" and w % 2 == 0)
    }


class CourseSection(Base):
    """Lớp học phần được mở trong học kỳ mặc định 2026.2."""

    __tablename__ = "COURSE_SECTIONS"
    __table_args__ = (
        CheckConstraint("day_of_week BETWEEN 2 AND 7", name="day_of_week_range"),
        CheckConstraint("start_period BETWEEN 1 AND 10", name="start_period_range"),
        CheckConstraint("end_period >= start_period AND end_period <= 10", name="end_period_range"),
        CheckConstraint("start_week >= 1 AND start_week <= 20", name="start_week_min"),
        CheckConstraint("end_week >= start_week AND end_week <= 20", name="end_week_range"),
        CheckConstraint("max_capacity > 0", name="max_capacity_positive"),
        CheckConstraint(
            "current_enrollment >= 0 AND current_enrollment <= max_capacity",
            name="enrollment_range",
        ),
        Index("ix_course_sections_subject", "subject_id"),
        Index("ix_course_sections_lecturer", "lecturer_id"),
        Index("ix_course_sections_room_day", "room_id", "day_of_week"),
    )

    id: Mapped[int] = mapped_column("section_id", BigInt, primary_key=True, autoincrement=True)
    section_code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)

    subject_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("SUBJECTS.subject_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    lecturer_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("LECTURERS.lecturer_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )
    room_id: Mapped[int] = mapped_column(
        BigInt,
        ForeignKey("ROOMS.room_id", onupdate="CASCADE", ondelete="RESTRICT"),
        nullable=False,
    )

    day_of_week: Mapped[int] = mapped_column(
        SmallInteger().with_variant(TINYINT(), "mysql"), nullable=False
    )  # 2..7 (Thứ Hai .. Thứ Bảy)
    start_period: Mapped[int] = mapped_column(
        SmallInteger().with_variant(TINYINT(), "mysql"), nullable=False
    )  # 1..10
    end_period: Mapped[int] = mapped_column(
        SmallInteger().with_variant(TINYINT(), "mysql"), nullable=False
    )  # 1..10
    start_week: Mapped[int] = mapped_column(
        SmallInteger().with_variant(TINYINT(), "mysql"), nullable=False
    )  # 1..20
    end_week: Mapped[int] = mapped_column(
        SmallInteger().with_variant(TINYINT(), "mysql"), nullable=False
    )  # 1..20
    week_type: Mapped[WeekType] = mapped_column(
        Enum(WeekType, name="week_type"),
        nullable=False,
        default=WeekType.ALL,
        server_default=WeekType.ALL.value,
    )

    max_capacity: Mapped[int] = mapped_column(nullable=False)
    current_enrollment: Mapped[int] = mapped_column(nullable=False, default=0, server_default="0")

    subject: Mapped["Subject"] = relationship()
    lecturer: Mapped["Lecturer"] = relationship()
    room: Mapped["Room"] = relationship()

    @property
    def remaining_seats(self) -> int:
        return self.max_capacity - self.current_enrollment

    @property
    def full(self) -> bool:
        return self.current_enrollment >= self.max_capacity
