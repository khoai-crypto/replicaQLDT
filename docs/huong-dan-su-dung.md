# Hướng dẫn sử dụng Hệ thống Quản lý và Đăng ký Lớp (IT3180 - Nhóm 20)

## 1. Giới thiệu

**Hệ thống Quản lý và Đăng ký Lớp** hỗ trợ ba nhóm người dùng:

- **Sinh viên (`STUDENT`)**: tra cứu học phần, **Đăng ký lớp**, xem thời khóa biểu, xem học phí và tải biên lai PDF.
- **Giảng viên (`LECTURER`)**: xem lịch giảng dạy, lớp phụ trách, điểm danh, nhập điểm và xuất báo cáo Excel.
- **Quản trị viên (`ADMIN`)**: quản lý môn học, lớp học phần, xếp lịch phân công, cấu hình điểm và quản lý học phí.

Hệ thống vận hành mặc định trên học kỳ **`2026.2`** (`Học kỳ 2 năm học 2026-2027`, gồm `20` tuần học, lịch học từ **Thứ 2 đến Thứ 7**, mỗi ngày **10 tiết** từ tiết `1..10`, hỗ trợ lịch học hàng tuần, nửa kỳ hoặc tuần lẻ/tuần chẵn). Các màn hình nghiệp vụ tự động gắn với học kỳ này, không cần chọn đổi học kỳ.

## 2. Truy cập và đăng nhập

### 2.1 Địa chỉ

- Giao diện chính: `http://localhost:8080`
- Tra cứu học phần công khai (không cần đăng nhập): `http://localhost:8080/courses`
- Tài liệu API (Swagger): `http://localhost:8080/api/docs`

### 2.2 Tài khoản mẫu

| Vai trò | Tên đăng nhập | Mật khẩu |
|---|---|---|
| Quản trị viên | `admin` | `admin` |
| Giảng viên | `gv001` … `gv018` | `123456` |
| Sinh viên | `sv20210001` … `sv20211000` | `123456` |

Tài khoản do nhà trường cấp; hệ thống không hỗ trợ tự đăng ký tài khoản mới.

### 2.3 Đăng nhập, đăng xuất

1. Mở `http://localhost:8080/login`.
2. Nhập tên đăng nhập và mật khẩu, bấm **Đăng nhập**.
3. Hệ thống tự chuyển đến trang mặc định theo vai trò:
   - Sinh viên → **Đăng ký lớp** (`/app/sections`)
   - Giảng viên → **Lịch giảng dạy** (`/app/timetable`)
   - Quản trị viên → **Môn học** (`/app/subjects`)
4. Bấm **Đăng xuất** ở thanh điều hướng bên trái để kết thúc phiên và xóa sạch dữ liệu tạm trên trình duyệt.

## 3. Hướng dẫn cho Sinh viên

### 3.1 Tra cứu học phần công khai

- Mở `/courses` để xem danh mục học phần mà không cần đăng nhập.
- Gõ mã hoặc tên học phần vào ô **Tìm học phần** để lọc nhanh.
- Bấm vào một dòng để xem chi tiết: mã môn, tên môn, số tín chỉ, số tín chỉ học phí và mô tả.

### 3.2 Đăng ký lớp

Vào menu **Đăng ký lớp** (`/app/sections`).

**Bộ lọc và tìm kiếm:**

- Ô tìm kiếm: mã lớp, mã học phần hoặc tên học phần.
- Ô **Đơn vị / Khoa** và **Giảng viên**: lọc theo khoa hoặc tên/mã giảng viên.
- Chọn **Thứ trong tuần** (`Thứ 2 .. Thứ 7`) và **Kíp học** (Sáng tiết `1–5`, Chiều tiết `6–10`).
- Tick **Ẩn lớp trùng lịch hiện tại** hoặc **Chỉ hiện lớp còn chỗ** để thu hẹp danh sách.

**Thao tác đăng ký:**

1. Bấm **Thêm vào giỏ** ở lớp muốn học (hoặc đăng ký trực tiếp).
2. Kiểm tra cột **Giảng viên**, **Lịch học** (thứ, tiết), **Tuần học** (kể cả nhãn *Tuần lẻ* / *Tuần chẵn*), **Phòng** (các tòa `D9`, `B1`, `D4`) trước khi gửi.
3. Xem khung **Giỏ lớp đăng ký** bên phải:
   - Hiển thị tổng tín chỉ dự kiến (`tín chỉ đã đăng ký + tín chỉ trong giỏ`) so với ngưỡng **12–24 tín chỉ**.
   - Cảnh báo nếu trong giỏ có lớp trùng môn hoặc trùng lịch (xét cả tuần lẻ/tuần chẵn).
   - Khung **Thời khóa biểu dự kiến** hiển thị trực quan cả lớp đã đăng ký và lớp trong giỏ trên lưới `Thứ 2..Thứ 7 × 10 tiết`.
4. Bấm **Gửi toàn bộ đăng ký** để hệ thống xử lý tuần tự từng lớp và cập nhật kết quả chính thức từ máy chủ.

### 3.3 Xem và hủy lớp đã đăng ký

Vào menu **Lớp đã đăng ký** (`/app/registrations`).

- Theo dõi tổng số lớp, tổng tín chỉ hiện tại và thanh tiến độ `12–24 TC`.
- Mỗi lớp hiển thị đầy đủ mã lớp, tên môn, số tín chỉ, thứ/tiết, tuần học (`ALL`/`ODD`/`EVEN`), phòng và giảng viên.
- Bấm **Hủy đăng ký** để rút khỏi lớp. Nếu sinh viên đang có từ `12 TC` trở lên mà việc hủy làm tổng tín chỉ tụt xuống dưới `12 TC`, hệ thống sẽ từ chối (`CREDIT_LIMIT_BELOW_MIN`).

### 3.4 Xem thời khóa biểu theo tuần

Vào menu **Thời khóa biểu** (`/app/timetable`).

- Hệ thống tự động mở tuần hiện tại của kỳ `2026.2` (hoặc mặc định mở **Tuần 1** nếu ngày hiện tại nằm ngoài thời gian học kỳ).
- Dùng nút **‹**, **›** hoặc chọn tuần (`1..20`) để tra cứu; các lớp học nửa kỳ hoặc tuần lẻ/chẵn chỉ hiển thị ở đúng những tuần có lịch học thực tế.

### 3.5 Học phí và biên lai

Vào menu **Học phí & biên lai** (`/app/tuition`).

- Xem **Tổng học phí**, **Phải nộp**, **Đã nộp**, **Còn nợ** và bảng **Chi tiết môn học** (số TC, TCHP, đơn giá/TCHP, thành tiền).
- Khi có dư nợ chưa thanh toán, bấm **Nộp học phí**. Hệ thống thực hiện thanh toán **một lần duy nhất cho toàn bộ số còn nợ** (không chia đợt) và phát hành biên lai điện tử `BL-2026.2-XXXXXX`.
- Sau khi nộp xong, mở danh sách biên lai để **Xem** chi tiết hoặc bấm **Tải PDF** để lưu biên lai điện tử.

## 4. Hướng dẫn cho Giảng viên

### 4.1 Lịch giảng dạy & Lớp phụ trách

- **Lịch giảng dạy** (`/app/timetable`): xem các ca dạy theo từng tuần (`1..20`) trên lưới `Thứ 2..Thứ 7 × 10 tiết`.
- **Lớp phụ trách** (`/app/sections`): xem danh sách lớp được phân công trong kỳ `2026.2`; bấm **Danh sách, điểm danh & điểm** để vào không gian quản lý lớp (`/app/sections/:sectionId/students`).

### 4.2 Điểm danh & Bảng điểm

- **Tab Danh sách sinh viên**: xem MSSV, họ tên, email, khóa, ngành, thời điểm đăng ký và sĩ số lớp.
- **Tab Điểm danh**: chọn **Ngày điểm danh** từ danh sách ngày học hợp lệ của lớp (đã tính theo thứ, khoảng tuần và kiểu tuần lẻ/chẵn), đánh dấu trạng thái (**Có mặt**, **Vắng**, **Muộn**, **Có phép**), bấm **Lưu điểm danh** hoặc **Xuất Excel điểm danh**.
- **Tab Bảng điểm**: nhập điểm các cột thành phần theo cấu trúc quản trị viên đã thiết lập. Khi sinh viên có đủ điểm tất cả các cột, hệ thống tự tính **Điểm tổng kết** thang 10 (làm tròn `0.5` gần nhất). Bấm **Lưu bảng điểm** hoặc **Xuất Excel bảng điểm**.

## 5. Hướng dẫn cho Quản trị viên

### 5.1 Quản lý môn học (`/app/subjects`)

- Thêm, sửa, tìm kiếm (tự động chống trễ tìm kiếm) và xóa môn học.
- Môn học đang có lớp học phần sẽ không thể xóa (`SUBJECT_HAS_SECTIONS`) cho đến khi xóa hết các lớp của môn đó.

### 5.2 Quản lý lớp học phần (`/app/sections`)

- **Mở / Sửa lớp học phần**: chọn môn học, giảng viên, phòng học (`D9`, `B1`, `D4`), thứ (`2..7`), tiết bắt đầu/kết thúc (`1..10`), tuần bắt đầu/kết thúc (`1..20`), kiểu tuần (`Hàng tuần`, `Tuần lẻ`, `Tuần chẵn`) và sĩ số tối đa (không vượt sức chứa phòng).
- **Cấu hình điểm**: thiết lập `1–10` cột điểm với tổng trọng số đúng bằng **100%** (tự khóa sau khi giảng viên đã nhập điểm).
- **Danh sách SV**: xem danh sách sinh viên đã đăng ký vào lớp.
- **Xóa lớp học phần**: Quản trị viên được phép xóa cả lớp đã mở/có sinh viên; hệ thống sẽ tự động xóa toàn bộ đăng ký, điểm danh, điểm thành phần, cấu hình cột điểm của lớp đó và tính lại hóa đơn học phí cho các sinh viên bị ảnh hưởng.

### 5.3 Xếp lịch và phân công (`/app/timetable/manage`)

- Chọn lớp học phần cần điều chỉnh, cập nhật phòng học, giảng viên, thứ, tiết, khoảng tuần/chẵn-lẻ và sĩ số tối đa (ô sĩ số tối đa tự động giới hạn theo sức chứa phòng mới đang chọn).
- Nếu lớp đã có sinh viên đăng ký thì môn học của lớp được khóa cố định; nếu lớp đã có dữ liệu điểm danh thì lịch mới không được làm mất hiệu lực các ngày đã điểm danh (`SECTION_HAS_ACADEMIC_RECORDS`).

### 5.4 Quản lý học phí (`/app/tuition/manage`)

- Theo dõi thống kê tổng hợp toàn kỳ `2026.2`, tìm kiếm hóa đơn theo MSSV và lọc theo trạng thái.
- Phát hành / đồng bộ hóa đơn hàng loạt cho sinh viên có đăng ký lớp.
- Quản lý bảng **Đơn giá học phí** theo Khóa/Ngành và khoảng ngày hiệu lực, đồng thời tra cứu/tải PDF biên lai của sinh viên.

## 6. Xử lý lỗi thường gặp

| Thông báo / Mã lỗi | Nguyên nhân | Cách xử lý |
|---|---|---|
| `401 UNAUTHORIZED` / `TOKEN_EXPIRED` | Chưa đăng nhập hoặc phiên hết hạn | Đăng nhập lại |
| `403 FORBIDDEN` | Tài khoản không có quyền với chức năng/lớp học | Dùng đúng vai trò được phân quyền |
| `400 VALIDATION_ERROR` | Dữ liệu nhập thiếu hoặc ngoài phạm vi (thứ `2..7`, tiết `1..10`, tuần `1..20`) | Kiểm tra các trường báo đỏ trên biểu mẫu |
| `DUPLICATE_CODE` | Mã môn, mã lớp hoặc khoảng hiệu lực đơn giá bị trùng | Đặt mã hoặc khoảng ngày khác |
| `ALREADY_REGISTERED` / `SAME_SUBJECT_REGISTERED` | Đã đăng ký lớp này hoặc một lớp khác cùng môn | Chọn môn học khác |
| `STUDENT_SCHEDULE_CONFLICT` | Lớp trùng thứ, tiết và tuần học với lớp đã đăng ký | Chọn lớp khác khung giờ hoặc khác kiểu tuần chẵn/lẻ |
| `CLASS_FULL` | Lớp vừa hết chỗ trống | Tải lại danh sách và chọn lớp khác |
| `CREDIT_LIMIT_EXCEEDED` / `CREDIT_LIMIT_BELOW_MIN` | Tổng tín chỉ vượt `24 TC` hoặc tụt dưới `12 TC` khi hủy | Điều chỉnh số lớp trong ngưỡng `12–24 TC` |
| `SCHEDULE_CONFLICT` | Phòng học hoặc giảng viên bị trùng lịch | Đổi phòng, giảng viên, tiết hoặc kiểu tuần chẵn/lẻ |
| `CAPACITY_BELOW_ENROLLMENT` | Giảm sĩ số tối đa thấp hơn số SV đã đăng ký | Đặt sĩ số tối đa ≥ số SV hiện tại |
| `SUBJECT_HAS_SECTIONS` | Xóa môn học đang có lớp mở | Xóa các lớp của môn đó trước |
| `SECTION_HAS_REGISTRATIONS` | Đổi môn học của lớp đã có SV đăng ký | Giữ nguyên môn học hoặc tạo lớp mới |
| `SECTION_HAS_ACADEMIC_RECORDS` | Đổi lịch làm lệch các ngày đã điểm danh | Giữ lịch bao phủ ngày đã điểm danh |
| `GRADE_COMPONENTS_LOCKED` | Đổi cấu trúc cột điểm sau khi đã nhập điểm | Giữ nguyên cấu trúc cột điểm hiện tại |
| `INVOICE_ALREADY_PAID` / `TUITION_RATE_NOT_FOUND` | Hóa đơn đã thanh toán hoặc thiếu đơn giá hiệu lực | Kiểm tra biên lai hoặc cấu hình thêm đơn giá |
