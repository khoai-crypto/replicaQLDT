from pydantic import Field, ValidationInfo, field_validator, model_validator

from app.core.config import settings
from app.dto.common import CamelModel, VNDateTime
from app.entity.catalog.course_section import WeekType, active_weeks_of


class SubjectRef(CamelModel):
    id: int
    subject_code: str
    name: str
    credits: int


class LecturerRef(CamelModel):
    id: int
    lecturer_code: str
    full_name: str


class RoomRef(CamelModel):
    id: int
    room_code: str
    building: str | None
    capacity: int


class Lookups(CamelModel):
    """Dữ liệu cho các ô chọn của form thêm / sửa lớp học phần (mặc định kỳ 2026.2)."""

    subjects: list[SubjectRef]
    lecturers: list[LecturerRef]
    rooms: list[RoomRef]


class Subject(CamelModel):
    id: int
    subject_code: str
    name: str
    credits: int
    description: str | None
    section_count: int = 0


class SubjectCreateRequest(CamelModel):
    subject_code: str = Field(min_length=1, max_length=20)
    name: str = Field(min_length=1, max_length=150)
    credits: int = Field(ge=1)
    description: str | None = None


class SubjectUpdateRequest(CamelModel):
    """Không có subjectCode: mã môn học không được sửa."""

    name: str = Field(min_length=1, max_length=150)
    credits: int = Field(ge=1)
    description: str | None = None


class Section(CamelModel):
    id: int
    section_code: str
    subject: SubjectRef
    lecturer: LecturerRef
    room: RoomRef
    day_of_week: int
    start_period: int
    end_period: int
    start_week: int
    end_week: int
    week_type: WeekType = WeekType.ALL
    max_capacity: int
    current_enrollment: int
    remaining_seats: int
    full: bool
    registered_by_me: bool | None = None


class _SectionBody(CamelModel):
    """Các trường chung của yêu cầu thêm / sửa lớp học phần (học kỳ mặc định 2026.2)."""

    subject_id: int
    lecturer_id: int
    room_id: int
    day_of_week: int = Field(ge=2, le=7)
    start_period: int = Field(ge=1, le=10)
    end_period: int = Field(ge=1, le=10)
    start_week: int = Field(ge=1, le=settings.semester_num_weeks)
    end_week: int = Field(ge=1, le=settings.semester_num_weeks)
    week_type: WeekType = WeekType.ALL
    max_capacity: int = Field(ge=1)

    @field_validator("end_period")
    @classmethod
    def _end_period_after_start(cls, v: int, info: ValidationInfo) -> int:
        start = info.data.get("start_period")
        if start is not None and v < start:
            raise ValueError("Tiết kết thúc phải lớn hơn hoặc bằng tiết bắt đầu")
        return v

    @field_validator("end_week")
    @classmethod
    def _end_week_after_start(cls, v: int, info: ValidationInfo) -> int:
        start = info.data.get("start_week")
        if start is not None and v < start:
            raise ValueError("Tuần kết thúc phải lớn hơn hoặc bằng tuần bắt đầu")
        return v

    @model_validator(mode="after")
    def _has_active_week(self) -> "_SectionBody":
        if not active_weeks_of(self.start_week, self.end_week, self.week_type):
            raise ValueError(
                "Khoảng tuần học không chứa buổi học nào khớp với kiểu tuần chẵn/lẻ đã chọn"
            )
        return self


class SectionCreateRequest(_SectionBody):
    section_code: str = Field(min_length=1, max_length=20)


class SectionUpdateRequest(_SectionBody):
    """Không có sectionCode. Nếu lớp đã có sinh viên đăng ký, subjectId phải giữ nguyên."""


class SectionStudent(CamelModel):
    id: int
    student_code: str
    full_name: str
    email: str | None
    cohort: str | None
    major: str | None
    registered_at: VNDateTime


class SectionStudentList(CamelModel):
    section_id: int
    section_code: str
    current_enrollment: int
    max_capacity: int
    items: list[SectionStudent]
