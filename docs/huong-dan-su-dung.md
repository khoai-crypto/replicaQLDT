# Hướng dẫn sử dụng Hệ thống Quản lý và Đăng ký Lớp (IT3180 - Nhóm 20)

## 1. Giới thiệu

**Hệ thống Quản lý và Đăng ký Lớp** hỗ trợ ba nhóm người dùng:

- **Sinh viên (`STUDENT`)**: tra cứu học phần, **Đăng ký lớp**, xem thời khóa biểu, xem học phí và tải biên lai PDF.
- **Giảng viên (`LECTURER`)**: xem lịch giảng dạy, tìm lớp phụ trách (hỗ trợ gõ tiếng Việt không dấu), điểm danh, nhập điểm và xuất báo cáo Excel.
- **Quản trị viên (`ADMIN`)**: quản lý môn học, lớp học phần, xếp lịch phân công, cấu hình cột điểm và quản lý học phí.

Hệ thống mặc định vận hành trên học kỳ **`2026.2`** (`Học kỳ 2 năm học 2026-2027`, gồm `20` tuần học, Thứ 2 đến Thứ 7, mỗi ngày `10` tiết: sáng tiết `1–5`, chiều tiết `6–10`; hỗ trợ học hàng tuần, nửa kỳ, tuần lẻ và tuần chẵn).

## 2. Truy cập và tài khoản mẫu

- Giao diện chính: `http://localhost:8080`
- Tra cứu học phần công khai: `http://localhost:8080/courses`
- Tài liệu API (Swagger): `http://localhost:8080/api/docs`

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản trị viên | `admin` | `admin` |
| Giảng viên | `gv001` … `gv018` | `123456` |
| Sinh viên | `sv20210001` … `sv20211000` | `123456` |

## 3. Hướng dẫn cho Sinh viên

### 3.1 Tra cứu học phần công khai (`/courses`)
- Mở `/courses` để xem danh mục học phần không cần đăng nhập; tìm theo mã hoặc tên môn học.

### 3.2 Đăng ký lớp (`/app/sections`)
- **Bộ lọc**: tìm theo mã lớp/mã môn/tên môn, Trường/Viện/Khoa, giảng viên (tên/mã GV), chọn nhiều **Thứ trong tuần** (`Thứ 2..Thứ 7`), **Kíp học** (Sáng tiết `1–5`, Chiều tiết `6–10`), **Ẩn lớp trùng lịch hiện tại**, **Chỉ hiện lớp còn chỗ**.
- Khi bật bộ lọc Thứ, Kíp, Trùng lịch hoặc Còn chỗ, hệ thống **lọc trên toàn bộ lớp mở và dồn trang hiển thị** (không chỉ lọc trên trang hiện tại).
- **Giỏ đăng ký & Thời khóa biểu dự kiến**:
  - Bấm **Thêm vào giỏ**; lớp cùng môn đã có trong danh sách hoặc giỏ sẽ bị khóa nút (`Đã chọn môn`).
  - Lịch **tuần lẻ** và **tuần chẵn** cùng thứ/tiết không bị tính là trùng lịch.
  - Tổng tín chỉ hiển thị theo **tín chỉ dự kiến (`đã đăng ký + trong giỏ`)** so với quy định **12–24 TC**.
  - Bấm **Đăng ký** từng lớp hoặc **Đăng ký tất cả** trong giỏ; các lớp đăng ký lần lượt và tự động cập nhật lại sĩ số, thời khóa biểu, học phí.

### 3.3 Lớp đã đăng ký (`/app/registrations`)
- Xem tổng số tín chỉ, số lớp đã đăng ký và thanh tiến độ `12–24 TC`.
- Bấm **Hủy đăng ký** để rút khỏi lớp (từ chối nếu hủy xong khiến tổng tín chỉ thấp hơn `12 TC`).

### 3.4 Thời khóa biểu (`/app/timetable`)
- Lưới **Thứ 2–Thứ 7 × 10 tiết**, hiển thị tuần học (kèm nhãn *lẻ*/*chẵn*), phòng học và họ tên giảng viên.
- Mặc định mở tuần hiện tại của kỳ `2026.2` (hoặc **Tuần 1** nếu ngày hiện tại ngoài kỳ).

### 3.5 Học phí & biên lai (`/app/tuition`)
- Tab **Chi tiết môn học**: xem số TC, TCHP, đơn giá/TCHP, thành tiền và thanh tổng hợp (**Tổng học phí / Phải nộp / Đã nộp / Còn nợ**).
- Bấm **Nộp học phí** để thanh toán **một lần toàn bộ số còn nợ** (không chia đợt) và nhận biên lai điện tử `BL-2026.2-XXXXXX`.
- Tab **Biên lai đã nộp**: xem chi tiết và bấm **Tải PDF** biên lai điện tử có logo nhà trường.

## 4. Hướng dẫn cho Giảng viên

- **Lịch giảng dạy (`/app/timetable`)**: xem lịch dạy theo tuần trên lưới `Thứ 2–Thứ 7 × 10 tiết`.
- **Lớp phụ trách (`/app/sections`)**: tìm nhanh lớp theo mã lớp/mã môn/tên môn (gõ có dấu hoặc không dấu); mỗi thẻ hiện rõ lịch học, tuần học (kể cả tuần lẻ/chẵn) và phòng học.
- **Chi tiết lớp (`/app/sections/:id/students`)**:
  - **Danh sách sinh viên**: xem MSSV, họ tên, email, khóa, ngành, thời điểm đăng ký.
  - **Điểm danh**: chọn ngày học hợp lệ của lớp, đánh dấu **Có mặt / Vắng / Muộn / Có phép**, lưu và xuất Excel.
  - **Bảng điểm**: nhập điểm theo cấu hình cột điểm (điểm tổng kết tự tính và làm tròn `0,5` gần nhất khi đủ cột), lưu và xuất Excel.

## 5. Hướng dẫn cho Quản trị viên

- **Môn học (`/app/subjects`)**: thêm, sửa, tìm kiếm và xóa môn học (môn đang có lớp hoặc đã nằm trong hóa đơn học phí không thể xóa).
- **Lớp học phần (`/app/sections`)**:
  - Mở/sửa lớp với đầy đủ **Thứ (`2..7`)**, **Tiết (`1..10`)**, **Tuần (`1..20`)**, **Kiểu tuần (`Hàng tuần` / `Tuần lẻ` / `Tuần chẵn`)** và **Sĩ số tối đa** (tự giới hạn theo sức chứa phòng `D9`/`B1`/`D4` đang chọn).
  - **Cột điểm**: thiết lập 1–10 cột điểm, tổng trọng số `100%` (khóa sau khi đã có điểm).
  - **Danh sách SV**: xem danh sách sinh viên đã đăng ký vào lớp.
  - **Xóa lớp**: có thể xóa lớp học phần đã mở; hệ thống tự xóa đăng ký, điểm danh, điểm và cập nhật lại hóa đơn học phí liên quan.
- **Xếp lịch & phân công (`/app/timetable/manage`)**: chọn lớp để đổi giảng viên, phòng học, thứ, tiết, tuần học, kiểu tuần và sĩ số tối đa (tự giới hạn theo phòng mới chọn).
- **Quản lý học phí (`/app/tuition/manage`)**:
  - Tab **Hóa đơn sinh viên**: tìm theo MSSV, lọc trạng thái, xem thanh tổng hợp thu/nợ và bấm **Tính / cập nhật hóa đơn toàn kỳ**.
  - Tab **Đơn giá học phí**: thêm, **sửa** (chọn ngành từ danh sách ngành đang có trong hồ sơ sinh viên) và xóa đơn giá.
