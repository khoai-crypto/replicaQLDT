# Truy vết Yêu cầu, Tiến độ & Kiểm thử Hệ thống

Tài liệu này hợp nhất ma trận truy vết (`Traceability Matrix`), bảng trạng thái công việc và hướng dẫn kiểm thử tự động / tích hợp của **Hệ thống Quản lý và Đăng ký Lớp**.

---

## 1. Ma trận Truy vết (Traceability Matrix)

| Yêu cầu / Ca sử dụng | Endpoint API (`/api/*`) | Đường dẫn Frontend | Trạng thái & Kiểm thử |
|---|---|---|---|
| **UC001** Đăng nhập & RBAC | `POST /auth/login`, `GET /auth/me`, `POST /auth/logout` | `/login`, khung phân quyền tách rõ `403` / `404` | **Hoàn thành** — Đã kiểm thử xác thực JWT, mật khẩu Bcrypt, khóa tài khoản và phân quyền RBAC (`test_auth.py`, `test_rbac.py`). |
| **UC002** Quản lý môn học & lớp học phần | `/subjects`, `/sections`, `/sections/lookups` | `/courses`, `/app/subjects`, `/app/sections` | **Hoàn thành** — Đã kiểm thử CRUD môn/lớp, kiểm tra trùng lịch phòng/giảng viên (gồm tuần lẻ/chẵn), chặn đổi lịch làm mồ côi điểm danh và xóa cascade lớp đã mở (`test_admin_training.py`). |
| **UC003** Xem danh sách SV lớp (Admin) | `GET /sections/{id}/students` | `/app/sections/:sectionId/students` (nút **"Danh sách SV"** từ `AdminCatalogPage`) | **Hoàn thành** — Admin điều hướng trực tiếp từ bảng lớp học phần sang danh sách sinh viên của lớp. |
| **UC004** Phiên người dùng & Chống IDOR | JWT, các API `/me` | Route guard, gắn `userId` vào `queryKey` & `queryClient.clear()` | **Hoàn thành** — Kiểm thử chống truy cập chéo dữ liệu người khác và cô lập cache phiên (`test_concurrency_and_security.py`). |
| **UC005** **Đăng ký lớp** | `GET /sections`, `POST /registrations`, `GET /registrations/me` | `/app/sections` | **Hoàn thành** — Giỏ lớp học phần tính tín chỉ dự kiến (`registeredCredits + cartCredits`), kiểm tra trùng môn/trùng lịch, giới hạn tối đa `24 TC` và chống vượt sĩ số đồng thời (`test_registration.py`, `test_concurrency_and_security.py`). |
| **UC006** Hủy đăng ký lớp | `DELETE /registrations/{id}` | `/app/registrations` | **Hoàn thành** — Kiểm tra quyền sở hữu, giới hạn tối thiểu `12 TC` (`CREDIT_LIMIT_BELOW_MIN`), giảm sĩ số nguyên tử, dọn bản ghi điểm danh/điểm lẻ và đồng bộ hóa đơn học phí (`test_registration.py`). |
| **UC007** Thời khóa biểu sinh viên | `GET /students/me/timetable` | `/app/timetable` | **Hoàn thành** — Hiển thị lịch học theo tuần (`1..20`, Thứ 2..Thứ 7, tiết `1..10`) trên kỳ mặc định `2026.2`, fallback tuần `1` khi ngoài kỳ. |
| **UC008** Lịch giảng dạy giảng viên | `GET /lecturers/me/timetable`, `GET /lecturers/me/sections` | `/app/timetable`, `/app/sections` | **Hoàn thành** — Hiển thị lịch dạy theo tuần và danh sách lớp phụ trách. |
| **UC009** Xem danh sách SV lớp (Giảng viên) | `GET /lecturers/me/sections`, `GET /sections/{id}/students` | `/app/sections/:sectionId/students` | **Hoàn thành** — Chỉ cho phép `ADMIN` và đúng `LECTURER` phụ trách lớp xem danh sách sinh viên. |
| **UC010** Điểm danh, Bảng điểm & Xuất Excel | `/sections/{id}/attendance`, `/sections/{id}/grades`, `/sections/{id}/grade-components`, `/sections/{id}/exports/{attendance,grades}` | `/app/sections/:sectionId/students` (Giảng viên); `/app/sections` (Admin cấu hình cột điểm) | **Hoàn thành** — Kiểm thử đầy đủ điểm danh đúng ngày học, khóa cấu hình cột điểm, tính điểm tổng kết làm tròn `0.5` và xuất 2 file `.xlsx` (`test_academic_records.py`). |
| **Xung đột lịch học** | `POST /timetable/check` | `/app/timetable/manage`, `/app/sections` | **Hoàn thành** — Phát hiện xung đột `STUDENT`, `ROOM`, `LECTURER` theo thứ (`2..7`), tiết (`1..10`) và tập tuần (`ALL`/`ODD`/`EVEN`) (`test_timetable_conflicts.py`). |
| **Học phí & Biên lai điện tử** | `/tuition/me`, `/tuition/me/payments`, `/receipts/*`, `/admin/tuition-rates`, `/admin/tuition/*` | `/app/tuition` (Sinh viên), `/app/tuition/manage` (Admin) | **Hoàn thành** — Tính học phí theo TCHP, khóa dòng sinh viên chống race condition khi thanh toán một lần idempotent, lưu biên lai gộp `RECEIPTS`, xuất PDF (`application/pdf`) và báo cáo tổng hợp (`test_tuition_api.py`, `test_tuition_calculation.py`). |

---

## 2. Tổng hợp Kiểm thử & Đảm bảo Chất lượng

### Kiểm thử đơn vị & API trên SQLite (`pytest backend/tests`)
- Chạy tự động hoàn toàn trong bộ nhớ mà không cần MySQL bên ngoài.
- Bao phủ:
  - Xác thực, phân quyền RBAC, hợp đồng JSON `camelCase` và bảo mật chống IDOR / rò rỉ `password_hash`.
  - Tranh chấp đăng ký đồng thời (`concurrency race`) khi nhiều sinh viên cùng tranh 1 chỗ trống cuối cùng.
  - Quy tắc tín chỉ `12–24 TC`, trùng lịch học (kể cả tuần chẵn/lẻ), xóa cascade lớp học phần và dọn dẹp hồ sơ học tập khi hủy đăng ký.
  - Điểm danh, cấu hình cột điểm, tính điểm tổng kết và xuất Excel.
  - Tính học phí theo TCHP, thanh toán một lần idempotent và kết xuất file PDF biên lai.

### Kiểm thử tích hợp MySQL, UAT & Gateway (`pytest -m integration`, `tests/uat/uat_api.py`, `gateway/smoke_test.py`)
- Kiểm tra lược đồ Alembic 14 bảng khớp 100% với ORM Entity (`alembic upgrade head` và `alembic check`).
- Kiểm thử UAT tự động 96 ca end-to-end (`tests/uat/uat_api.py`) trên dữ liệu chuẩn `db/seed/seed.sql`.
- Kiểm tra `gateway/smoke_test.py` qua cổng `http://localhost:8080`:
  - `/health` của Gateway trả `200` kèm header `X-Request-Id` và ẩn phiên bản Nginx.
  - `/health/backend` kết nối thông suốt tới FastAPI.
  - `/` trả về giao diện SPA của Frontend (`<div id="root">`).
  - `/api/auth/me` và `/api/auth/login` chuyển tiếp nguyên vẹn mã lỗi chuẩn của Backend.

### Kiểm thử hiệu năng & Chịu tải cổng đăng ký (`tests/performance/registration-load.js`)
- Sử dụng công cụ `k6` độc lập để đo tải end-to-end qua API Gateway (`http://localhost:8080`).
- Kịch bản đo tải:
  - `MODE=read`: Nhiều sinh viên ảo (VUs) cùng lúc tra cứu danh mục lớp học phần (`GET /api/sections`) và danh sách lớp đã đăng ký (`GET /api/registrations/me`).
  - `MODE=cycle`: Thực hiện chu trình hoàn chỉnh gồm đăng nhập → đăng ký lớp (`POST /api/registrations`) → xác thực danh sách đã đăng ký → hủy đăng ký (`DELETE /api/registrations/{id}`) nhằm đánh giá độ trễ (`p(95) < 2000ms`) và tỷ lệ thành công khi tranh chấp ghi.
