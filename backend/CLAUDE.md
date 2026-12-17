# Quy tắc Kiến trúc & Nghiệp vụ Backend

- **Nền tảng**: Python 3.12+ (local/CI; Docker image `python:3.15-slim`), FastAPI, SQLAlchemy 2.1, Alembic; mã nguồn tại `backend/app/`.
- **Cấu trúc phân tầng**: `app/{controller,service,repository,entity,dto}/{auth,catalog,registration,timetable,tuition}`; cấu hình/mã lỗi/múi giờ tại `app/core/`; JWT & RBAC tại `app/security/`.
- **CSDL 14 bảng & Seed**:
  - Nguồn chuẩn **14 bảng** (`UPPER_SNAKE_CASE`): `db/schema.sql` và `db/seed/seed.sql` (10 phòng `D9`/`B1`/`D4`, 400 lớp trên Thứ 2..Thứ 7 [`2..7`], tiết `1..10`, `week_type` `ALL`/`ODD`/`EVEN`, 0 xung đột phòng/giảng viên, kèm `TUITION_RATES`). `scripts/seed.py` chỉ dùng tạo dữ liệu tối thiểu (1 lớp `150001`, idempotent) để kiểm tra nhanh.
  - Docker ánh xạ MySQL ra máy host ở cổng `3308`; khi chạy `uvicorn`, `alembic` hoặc test tích hợp từ máy host cần đặt `MYSQL_PORT=3308`.
- **Múi giờ Việt Nam (`+07:00`)**:
  - Container MySQL chạy với `TZ=Asia/Ho_Chi_Minh` và `--default-time-zone=+07:00`; cột `DATETIME` lưu naive theo giờ Việt Nam.
  - Các Entity ORM (`AttendanceRecord`, `TuitionRate`, `TuitionInvoice`, `Receipt`) dùng `now_vn_naive` cho `default`/`onupdate` (giữ `server_default` dự phòng); DTO xuất ra JSON gắn `+07:00` qua `VNDateTime`.
- **Bảo mật & Học kỳ mặc định (`2026.2`)**:
  - Xác thực trực tiếp trên bảng `USERS` (Bcrypt); `JWT_SECRET` tối thiểu 32 ký tự, `accessToken` sống `3600` giây (stateless, không refresh token).
  - Toàn hệ thống dùng tham số học kỳ mặc định trong `app/core/config.py` (`semester_code="2026.2"`, `semester_start_date=2026-12-14`, `semester_num_weeks=20`, `max_periods_per_day=10`, `MIN_CREDITS_PER_SEMESTER=12`, `MAX_CREDITS_PER_SEMESTER=24`). Không có bảng `SEMESTERS` hay route `/api/semesters*`.
- **Đồng thời (Concurrency) & Toàn vẹn giao dịch**:
  - Mỗi thao tác ghi commit một lần ở tầng `Service` (`get_db` tự `rollback` khi lỗi).
  - Đăng ký (`POST /api/registrations`) và hủy đăng ký (`DELETE /api/registrations/{id}`) khóa dòng `Student` (`SELECT ... FOR UPDATE`) và cập nhật sĩ số nguyên tử có điều kiện (`current_enrollment < max_capacity`). Khi hủy lớp, kiểm tra ngưỡng tối thiểu `12 TC` (`CREDIT_LIMIT_BELOW_MIN`), dọn bản ghi điểm danh/điểm lẻ của SV trong lớp và đồng bộ lại hóa đơn học phí.
  - Tạo/sửa lớp học phần khóa dòng `CourseSection`, `Lecturer` và `Room` (`FOR UPDATE`) trước khi kiểm tra `ConflictEngine` (xét giao tập tuần thực học qua `active_weeks_of` cho `ALL`/`ODD`/`EVEN`) và chặn đổi lịch nếu làm mồ côi ngày đã điểm danh.
  - Xóa lớp (`DELETE /api/sections/{id}`): `ADMIN` được phép xóa bất kỳ lớp nào đã mở; khóa `CourseSection` (`FOR UPDATE`), xóa cascade điểm, cột điểm, điểm danh, đăng ký và tính lại hóa đơn học phí của các sinh viên bị ảnh hưởng.
- **Hồ sơ học tập (UC010) & Học phí**:
  - Chỉ giảng viên phụ trách lớp được điểm danh đúng ngày học theo lịch (`_class_dates`), nhập điểm và xuất 2 file Excel riêng (`attendance`, `grades`, chống formula injection); `ADMIN` cấu hình 1–10 cột điểm (tổng trọng số `100%`, khóa khi đã có điểm; điểm tổng kết thang 10 làm tròn `0.5` khi đủ cột).
  - Học phí tính bằng `Decimal` theo `tuition_credits` (TCHP) × đơn giá hiệu lực (`Khóa + Ngành` -> `Khóa` -> `Ngành` -> `Chung`). Khóa dòng `Student` (`FOR UPDATE`) ở đầu `make_payment` và trước nhánh khởi tạo hóa đơn trong `get_student_tuition`, kiểm tra trùng `idempotencyKey` trực tiếp trên `RECEIPTS` (`.with_for_update()`), cấp mã `BL-2026.2-{id:06d}`, lưu snapshot `receipt_data` bất biến và xuất PDF Unicode (`application/pdf`).

## Bộ kiểm thử trọng tâm

- `pytest backend/tests` — Toàn bộ unit/API test (tranh chấp sĩ số, RBAC/IDOR, đăng ký `12–24 TC`, tuần chẵn/lẻ, cascade xóa lớp, điểm danh/bảng điểm/Excel, học phí/PDF).
- `python tests/uat/uat_api.py` — Bộ 96 ca kiểm thử UAT end-to-end chạy trực tiếp trên Backend + MySQL đã nạp `seed.sql`.
