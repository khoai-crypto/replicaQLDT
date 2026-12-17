# Quy tắc dành cho AI Agent

Đọc [CLAUDE.md](CLAUDE.md) để nắm cấu trúc dự án và nguồn chuẩn (source of truth). Khi làm việc với Frontend, đọc thêm [frontend/CLAUDE.md](frontend/CLAUDE.md); khi làm việc với Backend, đọc thêm [backend/CLAUDE.md](backend/CLAUDE.md); tra cứu tài liệu chuyên sâu qua [docs/00-INDEX.md](docs/00-INDEX.md).

## Thỏa thuận làm việc

- Luôn hỏi lại người dùng nếu có bất kỳ yêu cầu nào ngầm định, mơ hồ hoặc chưa rõ ràng trước khi thực hiện.
- Không tự ý sửa code ngoài phạm vi nhiệm vụ được giao. Nếu phát hiện lỗi ngoài phạm vi, báo cáo rõ tên file (kèm dòng), nguyên nhân tái hiện, mức độ ảnh hưởng và hướng sửa đề xuất rồi chờ phê duyệt.
- Nếu vô tình làm thay đổi code ngoài phạm vi nhiệm vụ, phải hoàn tác (`revert`) và báo cáo lại thay vì để nguyên.

## Quy tắc Nghiệp vụ & Kỹ thuật trọng yếu

- **Tên gọi & Thuật ngữ**: Thống nhất tên hệ thống là **"Hệ thống Quản lý và Đăng ký Lớp"** và chức năng **"Đăng ký lớp"** trên tài liệu, giao diện và mô tả API.
- **CSDL 14 bảng & Học kỳ mặc định `2026.2`**:
  - Lược đồ chuẩn gồm **14 bảng** (đã loại bỏ `SEMESTERS`, `TUITION_INSTALLMENTS`, `RECEIPT_SEQUENCES`, gộp `TUITION_PAYMENTS` vào `RECEIPTS` và bỏ cột `semester_id`). Tuyệt đối không tái sinh các bảng/cột đã lược bỏ.
  - Toàn hệ thống mặc định vận hành trên học kỳ **`2026.2`** (`20` tuần, lịch học `6` ngày Thứ 2..Thứ 7 đánh số `2..7`, `10` tiết/ngày `1..10`, hỗ trợ `week_type`: `ALL` / `ODD` / `EVEN`).
  - Sinh viên thanh toán học phí **một lần duy nhất** cho toàn bộ số nợ còn lại.
  - `ADMIN` được phép xóa bất kỳ lớp học phần nào đã mở (`DELETE /api/sections/{id}` tự động xóa cascade đăng ký, điểm danh, điểm thành phần, cấu hình cột điểm và đồng bộ lại hóa đơn học phí).
- **Múi giờ Việt Nam (`+07:00`)**: Duy trì đồng bộ `Asia/Ho_Chi_Minh` xuyên suốt MySQL (`--default-time-zone=+07:00`, `SET time_zone = '+07:00'`), ORM Entity (`now_vn_naive` làm `default`/`onupdate`) và JSON response (`VNDateTime` ISO 8601 `+07:00`).
- **Hiển thị Giảng viên & Cache phiên**: Luôn duy trì bộ lọc `lecturerKeyword` trong `/api/sections`, hiển thị họ tên giảng viên trên mọi giao diện sinh viên (bảng lớp, giỏ đăng ký, TKB dự kiến, lớp đã đăng ký, TKB chính thức), gắn `user?.userId` vào `queryKey` dữ liệu cá nhân và xóa sạch `queryClient` khi đổi phiên đăng nhập.
- **Thao tác Docker & Môi trường Windows**:
  - MySQL container ánh xạ ra máy host tại `3308:3306`; khi chạy Backend/Alembic/test từ máy host nối vào Docker MySQL phải đặt `MYSQL_PORT=3308`.
  - Trên PowerShell, không dùng `&&` (thay bằng `;`) và không dùng `<` khi nạp SQL qua Docker (dùng `docker compose cp` kết hợp `mysql ... -e "source /tmp/..."`).
  - Ưu tiên chạy migration Alembic trong container (`docker compose exec backend alembic stamp head` hoặc `upgrade head`).
