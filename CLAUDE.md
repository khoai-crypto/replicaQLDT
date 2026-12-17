# QLDT Project Harness

## Tổng quan dự án

**Hệ thống Quản lý và Đăng ký Lớp** (môn IT3180 – Nhóm 20). Kho mã nguồn gồm: Hợp đồng API (`contracts/`), Backend (`backend/`), Frontend (`frontend/`), Cơ sở dữ liệu (`db/`), Cổng định tuyến (`gateway/`), Tài liệu (`docs/`), CI/CD (`.github/workflows/`) và Kiểm thử UAT / Hiệu năng (`tests/uat/`, `tests/performance/`).

## Nguồn chuẩn (Source of Truth)

- Tra cứu tài liệu theo tác vụ tại [docs/00-INDEX.md](docs/00-INDEX.md) (bao gồm đặc tả SRS, quy ước API/DB, hướng dẫn sử dụng, báo cáo UAT và nhật ký lỗi).
- Quy ước giao tiếp FE–BE trong [docs/api-and-database.md](docs/api-and-database.md), `contracts/openapi.yaml` và `contracts/api-types.ts` có độ ưu tiên cao nhất.
- Lược đồ MySQL **14 bảng** tại `db/schema.sql` (có chú thích giới hạn & thuộc tính trước từng bảng) và dữ liệu mẫu chuẩn tại `db/seed/seed.sql` (múi giờ `+07:00`, mặc định học kỳ `2026.2` 20 tuần, 1 Admin, 18 GV, 1.000 SV, 100 môn, **10 phòng** tại tòa `D9`/`B1`/`D4`, **400 lớp học phần** trải trên Thứ 2..Thứ 7 [`2..7`], 10 tiết/ngày [`1..10`], `ALL`/`ODD`/`EVEN`, đảm bảo **0 xung đột phòng và 0 xung đột giảng viên**).
- Backend (`backend/app/`): FastAPI + SQLAlchemy 2 + Alembic; giữ nguyên tên bảng viết hoa (`UPPER_SNAKE_CASE`) và chuẩn hóa thời gian theo `Asia/Ho_Chi_Minh` (`+07:00`). Xem chi tiết tại [backend/CLAUDE.md](backend/CLAUDE.md).
- Frontend (`frontend/src/`): React 19 + TypeScript + Ant Design 5; định tuyến `/` về `/login`, `/courses` công khai, `/app/*` tách rõ `403` và `404` theo vai trò. Xem chi tiết tại [frontend/CLAUDE.md](frontend/CLAUDE.md).
- Hạ tầng: `docker-compose.yml` (dev: Gateway `8080:80`, MySQL `3308:3306`) và `docker-compose.prod.yml` (prod: Gateway `80:80`, MySQL nội bộ); `.github/workflows/ci-cd.yml` kiểm tra lint, test, migration, build, smoke test qua Gateway và đẩy image GHCR.

## Quy tắc làm việc chung

- Hệ thống mặc định vận hành trên **1 học kỳ duy nhất (`2026.2` – Học kỳ 2 năm học 2026-2027)** với giới hạn `12–24 TC` (không dùng bảng `SEMESTERS`, cột `semester_id` hay API `/api/semesters*`). Không áp dụng tiên quyết, song hành, đổi lớp nguyên tử, chia đợt hay miễn giảm học phí.
- Giữ đồng bộ tuyệt đối JSON `camelCase`, enum `UPPER_SNAKE_CASE`, cấu trúc `ErrorResponse`, tiền tố `/api` và thuật ngữ **"Đăng ký lớp"**.
- Backend quyết định toàn bộ kiểm tra tín chỉ, trùng lịch (theo thứ, tiết và tập tuần `ALL`/`ODD`/`EVEN`), sĩ số và quyền sở hữu tài nguyên (chống IDOR). Frontend luôn `invalidateQueries` / `refetch` sau thao tác ghi, không tự cộng/trừ sĩ số ở client.
- Giảng viên chỉ điểm danh, nhập điểm và xuất Excel cho lớp mình phụ trách; `ADMIN` cấu hình cột điểm, xem danh sách sinh viên và có quyền xóa cascade lớp đã mở.
- HTTP `401` xóa sạch cache/phiên và chuyển về `/login`; HTTP `403` giữ nguyên phiên và báo từ chối quyền truy cập.
- Tuyệt đối không để lộ mật khẩu, `password_hash`, JWT secret/token, câu lệnh SQL hoặc stack trace ra giao diện hay log.
