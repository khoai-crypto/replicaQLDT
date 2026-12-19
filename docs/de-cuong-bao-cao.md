# Đề cương báo cáo đồ án môn học IT3180 — Nhóm 20

> **Tên đề tài:** Xây dựng **Hệ thống Quản lý và Đăng ký Lớp**  
> **Môn học:** IT3180 — Nhóm 20 (Nhập môn Công nghệ Phần mềm)  
> **Phiên bản kiến trúc:** Học kỳ mặc định **`2026.2`** · CSDL **14 bảng** · **FE – BE – DB** đồng bộ

---

## 1. Thông tin tổng quan hệ thống (theo code hiện tại)

| Hạng mục | Thực tế trong mã nguồn |
|---|---|
| **Học kỳ mặc định** | `2026.2` (Học kỳ 2 năm học 2026–2027, `20` tuần, bắt đầu `2026-12-14`) |
| **Lịch học** | 6 ngày (`Thứ 2..Thứ 7`, đánh số `2..7`), `10` tiết/ngày (`1..5` sáng, `6..10` chiều), hỗ trợ `weekType`: `ALL` (hàng tuần), `ODD` (tuần lẻ), `EVEN` (tuần chẵn) |
| **Dữ liệu mẫu (`db/seed/seed.sql`)** | 1 Admin, 18 Giảng viên (`gv001..gv018`), 1.000 Sinh viên (`sv20210001..sv20211000`), 100 môn học, **10 phòng** (`D9`, `B1`, `D4`, sức chứa `40..100`), **400 lớp học phần** (0 xung đột phòng/giảng viên), 2 đơn giá học phí |
| **Giới hạn tín chỉ** | `12–24 TC` / học kỳ |
| **Vai trò người dùng** | `ADMIN`, `LECTURER`, `STUDENT` (kèm trang `/courses` công khai) |

---

## 2. Kiến trúc kỹ thuật & Công nghệ (FE – BE – DB)

### 2.1. Frontend (`frontend/`)
- **Công nghệ**: React 19, TypeScript (strict), Vite 6, Ant Design 5, React Router 7, Axios, TanStack Query 5.
- **Tổ chức mã nguồn**:
  - `src/app/App.tsx`: định tuyến theo vai trò, tách rõ `403` (sai quyền) và `404` (không tìm thấy trang); gắn `key` theo route để reset state khi chuyển màn hình.
  - `src/modules/auth/`: đăng nhập, quản lý phiên JWT (`sessionStorage`), xóa sạch cache (`queryClient.clear()`) khi đổi phiên.
  - `src/modules/catalog/`: tra cứu học phần công khai (`/courses`), đăng ký lớp (`/app/sections`) với giỏ đăng ký + lưới Thời khóa biểu dự kiến `6 ngày × 10 tiết`, quản lý môn/lớp (Admin), lớp phụ trách & danh sách SV (Giảng viên/Admin), điểm danh/bảng điểm/xuất Excel, modal cấu hình cột điểm.
  - `src/modules/registration/`: danh sách lớp đã đăng ký, tiến độ tín chỉ `12–24 TC`, hủy đăng ký.
  - `src/modules/timetable/`: thời khóa biểu theo tuần (`6 ngày × 10 tiết`, hiện tuần lẻ/chẵn và GV) cho SV/GV; xếp lịch & phân công cho Admin (`/app/timetable/manage`).
  - `src/modules/tuition/`: xem chi tiết học phí theo TCHP, thanh toán một lần, xem & tải biên lai PDF (SV); quản lý hóa đơn, thống kê, thêm/sửa/xóa đơn giá (Admin).
- **Điểm kỹ thuật nổi bật trên FE**:
  - Tối ưu lọc toàn danh mục + dồn trang hiển thị khi bật bộ lọc Thứ / Kíp / Trùng lịch / Còn chỗ (tải dữ liệu 1 lần khi lọc, tìm kiếm không dấu tức thời trong bộ nhớ).
  - Xét trùng lịch cả theo tuần lẻ/tuần chẵn (`weeksOverlap`); tính tổng tín chỉ dự kiến (`registeredCredits + cartCredits`); gửi giỏ đăng ký tuần tự.
  - Dùng chung `api-types.ts` đồng bộ với `contracts/openapi.yaml`; `useDebouncedValue` cho các ô tìm kiếm Admin; `invalidateQueries` sau mọi thao tác ghi; `styles.css` chuẩn hóa biến `--font-family`, logo HUST trong suốt và chống tràn ngang mobile.

### 2.2. Backend (`backend/`)
- **Công nghệ**: Python, FastAPI, SQLAlchemy 2, Alembic, PyJWT, Bcrypt, OpenPyXL (Excel `.xlsx`), ReportLab (biên lai PDF tiếng Việt có logo tích hợp `app/assets/logo.png`).
- **Kiến trúc phân tầng**: `controller` → `service` → `repository` → `entity` / `dto`, chia theo 5 phân hệ: `auth`, `catalog`, `registration`, `timetable`, `tuition`.
- **Hợp đồng API**: tiền tố `/api`, JSON `camelCase`, enum `UPPER_SNAKE_CASE`, chuẩn lỗi `ErrorResponse` (`status`, `error`, `message`, `details`, `path`, `timestamp`), đồng bộ múi giờ Việt Nam `+07:00` (`VNDateTime`).
- **Nghiệp vụ chính phía BE**:
  - **Auth & RBAC**: JWT `accessToken` (3600s), kiểm tra vai trò và quyền sở hữu tài nguyên (chống truy cập chéo dữ liệu).
  - **Catalog & Timetable**: CRUD môn học và lớp học phần; `ConflictEngine` kiểm tra trùng phòng/giảng viên/SV theo thứ, tiết và tập tuần thực học (`active_weeks_of` cho `ALL`/`ODD`/`EVEN`); Admin xóa lớp sẽ xóa cascade đăng ký, điểm danh, điểm, cột điểm và đồng bộ lại hóa đơn học phí; chặn xóa môn đang có lớp hoặc đã phát sinh trong hóa đơn học phí.
  - **Registration & Academic Records**: đăng ký/hủy lớp kiểm tra trùng môn, trùng lịch, `12–24 TC`, cập nhật sĩ số; điểm danh đúng ngày học theo lịch; cấu hình 1–10 cột điểm (tổng `100%`, khóa khi đã có điểm); tính điểm tổng kết thang 10 làm tròn `0,5`; xuất 2 file Excel riêng (`attendance`, `grades`).
  - **Tuition & Receipts**: tính học phí bằng `Decimal` theo TCHP × đơn giá hiệu lực (`Khóa + Ngành` → `Khóa` → `Ngành` → `Chung`); thanh toán một lần toàn bộ dư nợ (`idempotencyKey`); phát hành biên lai bất biến `BL-2026.2-XXXXXX` (dùng trực tiếp `receipt_id`) và xuất PDF có logo.

### 2.3. Cơ sở dữ liệu (`db/schema.sql` — 14 bảng MySQL 8.4)
- Đã loại bỏ các bảng/cột thừa (`SEMESTERS`, `TUITION_INSTALLMENTS`, `RECEIPT_SEQUENCES`, `semester_id`), gộp `TUITION_PAYMENTS` vào `RECEIPTS`.
- Múi giờ `+07:00`, bảng viết HOA (`UPPER_SNAKE_CASE`), có chú thích giới hạn và mô tả cột trước từng bảng trong `db/schema.sql`:
  1. **Tài khoản & Danh mục đào tạo (7 bảng)**: `USERS`, `STUDENTS`, `LECTURERS`, `SUBJECTS`, `ROOMS`, `COURSE_SECTIONS`, `REGISTRATIONS`.
  2. **Điểm danh & Bảng điểm (3 bảng)**: `ATTENDANCE_RECORDS`, `SECTION_GRADE_COMPONENTS`, `STUDENT_GRADES`.
  3. **Học phí & Biên lai (4 bảng)**: `TUITION_RATES`, `TUITION_INVOICES`, `TUITION_INVOICE_ITEMS`, `RECEIPTS`.

---

## 3. Cấu trúc đề cương báo cáo (khuyến nghị)

1. **Mở đầu**: Lý do chọn đề tài, mục tiêu, phạm vi (`2026.2`, 3 vai trò, không làm tiên quyết/chia đợt/miễn giảm).
2. **Chương 1 — Công nghệ sử dụng**: React 19 + Ant Design 5 + TanStack Query, FastAPI + SQLAlchemy 2 + Alembic, MySQL 8.4, Nginx Gateway, Docker Compose.
3. **Chương 2 — Phân tích yêu cầu & Use Case**: Sơ đồ tác nhân (`ADMIN`, `LECTURER`, `STUDENT`, Khách), đặc tả `UC001–UC010` và phân hệ Học phí – Biên lai, quy tắc nghiệp vụ (`12–24 TC`, `ALL`/`ODD`/`EVEN`, làm tròn điểm `0,5`, học phí một lần theo TCHP).
4. **Chương 3 — Thiết kế hệ thống**:
   - Kiến trúc tổng thể FE – Gateway – BE – DB.
   - Thiết kế CSDL (ERD **14 bảng**, ràng buộc `CHECK`/`UNIQUE`/`FK`).
   - Thiết kế API (`contracts/openapi.yaml`, bảng mã lỗi `ErrorCode`).
   - Thiết kế giao diện chính theo từng vai trò (kèm wireframe/ảnh chụp thực tế).
5. **Chương 4 — Triển khai & Các điểm kỹ thuật chính**: Lọc toàn danh mục dồn trang, lưới TKB `6 × 10` kèm tuần lẻ/chẵn, xóa cascade lớp học phần, thanh toán học phí một lần & kết xuất biên lai PDF có logo, xuất Excel điểm danh/bảng điểm.
6. **Chương 5 — Kiểm thử & Kết quả**: Kết quả `pytest` (unit/API trên SQLite), `alembic upgrade head` & `alembic check`, build Frontend (`tsc --noEmit && vite build`), kịch bản UAT (`tests/uat/uat_api.py`).
7. **Chương 6 — Kết luận & Hướng phát triển**: Đánh giá mức độ hoàn thành và hướng mở rộng (đa học kỳ, tiên quyết, cổng thanh toán thật).
8. **Phụ lục**: Danh sách tài khoản mẫu, hướng dẫn chạy Docker Compose / Local Dev, ảnh chụp màn hình ứng dụng.
