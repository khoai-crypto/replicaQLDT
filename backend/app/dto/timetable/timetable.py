import datetime as dt
from typing import Literal

from pydantic import Field, model_validator

from app.core.config import settings
from app.dto.common import CamelModel
from app.entity.catalog.course_section import WeekType, active_weeks_of


class TimetableItem(CamelModel):
    section_id: int
    section_code: str
    subject_code: str
    subject_name: str
    day_of_week: int
    date: dt.date
    start_period: int
    end_period: int
    room_code: str
    lecturer_name: str
    start_week: int
    end_week: int
    week_type: WeekType = WeekType.ALL


class Timetable(CamelModel):
    week: int
    current_week: int | None
    num_weeks: int
    week_start_date: dt.date
    week_end_date: dt.date
    items: list[TimetableItem]


class ScheduleSlot(CamelModel):
    section_code: str | None = None
    day_of_week: int = Field(..., ge=2, le=7)
    start_period: int = Field(..., ge=1, le=10)
    end_period: int = Field(..., ge=1, le=10)
    start_week: int = Field(default=1, ge=1, le=settings.semester_num_weeks)
    end_week: int = Field(default=settings.semester_num_weeks, ge=1, le=settings.semester_num_weeks)
    week_type: WeekType = WeekType.ALL
    room_id: int | None = None
    lecturer_id: int | None = None

    @model_validator(mode="after")
    def validate_ranges(self) -> "ScheduleSlot":
        if self.end_period < self.start_period:
            raise ValueError("Tiết kết thúc phải lớn hơn hoặc bằng tiết bắt đầu")
        if self.end_week < self.start_week:
            raise ValueError("Tuần kết thúc phải lớn hơn hoặc bằng tuần bắt đầu")
        if not active_weeks_of(self.start_week, self.end_week, self.week_type):
            raise ValueError("Khoảng tuần học không chứa buổi học nào khớp với kiểu tuần")
        return self


class ConflictRange(CamelModel):
    start: int
    end: int


class ScheduleConflict(CamelModel):
    type: Literal["STUDENT", "LECTURER", "ROOM"]
    section_a: str
    section_b: str
    day_of_week: int
    periods: ConflictRange
    weeks: ConflictRange
