# Ba lỗi High đã sửa — QLDT (IT3180, Nhóm 20)

> **Ngày sửa và kiểm chứng:** 2026-12-15  
> **Trạng thái:** Cả 3 lỗi đã được sửa và kiểm tra lại trên MySQL 8.4 tạm + backend chạy thật.

---

## BUG-01 — Mốc thời gian lệch 7 giờ

**Đã sửa**
- `docker-compose.yml`, `docker-compose.prod.yml`: đặt `TZ=Asia/Ho_Chi_Minh` và `--default-time-zone=+07:00` cho MySQL.
- `backend/app/entity/tuition/receipt.py`, `tuition_invoice.py`, `tuition_payment.py`, `tuition_rate.py`, `backend/app/entity/registration/attendance.py`: dùng `now_vn_naive` cho `issued_at`, `paid_at`, `created_at`, `updated_at`, giữ `server_default` làm phương án dự phòng.
- `db/seed/seed.sql`: đặt `SET time_zone = '+07:00';` để dữ liệu seed nạp bằng MySQL client cũng dùng giờ Việt Nam.

**Kiểm chứng**
- Sau UAT, `RECEIPTS.issued_at`, `TUITION_PAYMENTS.paid_at`, `TUITION_INVOICES.created_at` đều khớp giờ Việt Nam (01:03 ngày 2026-12-15), không còn lệch 7 giờ.
- `TUITION_RATES.created_at` khi nạp seed bằng MySQL client cũng đúng giờ Việt Nam.
- `docker compose config` hợp lệ cho cả compose dev và prod.

---

## BUG-02 — Seed lần đầu không tạo lớp học phần

**Đã sửa**
- `backend/scripts/seed.py`: giữ đối tượng `Lecturer` vừa tạo trong biến `lecturer`, dùng `lecturer.id` thay vì `gv.lecturer` bị cache `None`.
- Thêm kiểm tra cuối script: nếu không có lớp `150001` thì raise lỗi thay vì in thông báo thành công.

**Kiểm chứng**
- Trên CSDL mới chỉ có schema, chạy `python -m scripts.seed` lần đầu tạo đủ `1` lớp `150001`, `1` giảng viên, `1` sinh viên, `1` môn, `1` phòng.
- Chạy lần thứ hai vẫn giữ nguyên số lượng (idempotent), không nhân bản dữ liệu.

---

## BUG-03 — Seed có xung đột phòng

**Đã sửa**
- `db/seed/seed.sql`: giữ nguyên mã lớp, môn, giảng viên, thời gian, tuần, sức chứa và sĩ số; chỉ gán lại `room_id` cho 400 lớp để mỗi khung `(thứ, tiết bắt đầu, tiết kết thúc)` dùng phòng khác nhau và phòng có sức chứa phù hợp.

**Kiểm chứng**
- Nạp `db/schema.sql` + `db/seed/seed.sql` vào MySQL 8.4 tạm:
  - `400` lớp, `1019` tài khoản, `1000` sinh viên, `18` giảng viên, `100` môn, `30` phòng.
  - `0` cặp trùng phòng, `0` cặp trùng giảng viên.
  - `0` lớp có `max_capacity > room.capacity`, `0` lớp có `end_week > num_weeks`.
- `PUT /api/sections/6` với payload y nguyên trả `200` (trước đây trả `409 SCHEDULE_CONFLICT`).

---

## Kiểm tra tổng thể sau khi sửa

| Hạng mục | Kết quả |
|---|---|
| `ruff check backend` | Đạt |
| `ruff format --check backend` | Đạt, 118 file đúng format |
| `pytest backend/tests` | 84 test, 77 pass, 7 skip (integration chưa bật stack), 0 fail |
| `alembic upgrade head` + `alembic check` trên MySQL 8.4 tạm | Đạt |
| `tests/uat/uat_api.py` trên backend + CSDL tạm | 96/96 PASS |

Các lỗi khác không được ghi trong tài liệu này.
