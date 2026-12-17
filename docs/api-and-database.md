# Quy ước API FE–BE & Thiết kế Cơ sở dữ liệu

Tài liệu này hợp nhất quy ước giao tiếp HTTP/JSON, bảng mã lỗi nghiệp vụ, ánh xạ tên trường và thiết kế lược đồ cơ sở dữ liệu MySQL (**14 bảng**, mặc định học kỳ **`2026.2`**). Nguồn schema máy đọc được cuối cùng là `contracts/openapi.yaml`, `contracts/api-types.ts` và `db/schema.sql`.

---

## 1. Quy ước JSON, HTTP & Xác thực

- **Đường dẫn gốc**: Tất cả endpoint nghiệp vụ dùng tiền tố `/api` (không đánh số version). Endpoint kiểm tra sức khỏe hệ thống đặt tại `/health` (Gateway) và `/health/backend` (hoặc `/health` trực tiếp trên Backend).
- **Học kỳ mặc định (`2026.2`)**: Toàn bộ hệ thống vận hành trên học kỳ mặc định **`2026.2` – Học kỳ 2 năm học 2026-2027** (`20` tuần, Thứ 2..Thứ 7 đánh số `2..7`, `10` tiết/ngày `1..10`, hỗ trợ `weekType`: `ALL` / `ODD` / `EVEN`). Không có bảng `SEMESTERS`, cột `semesterId` hay endpoint `/api/semesters*`.
- **Định dạng JSON**:
  - Khóa JSON dùng `camelCase`; giá trị enum dùng `UPPER_SNAKE_CASE`.
  - Trường không có giá trị trả về `null`, không tự ý lược bỏ trường khỏi object.
  - Danh sách không phân trang bọc trong `{ "items": [...] }`.
  - Danh sách có phân trang (`subjects`, `sections`, `admin/tuition/invoices`) nhận query `page`, `size`, `sort` và trả về `{ "items": [...], "page": 1, "size": 20, "totalItems": ..., "totalPages": ... }`.
  - Ngày dùng định dạng `yyyy-MM-dd`; ngày giờ dùng ISO 8601 có múi giờ Việt Nam `+07:00`.
- **Khóa ngoại & Object lồng nhau**:
  - Khi gửi request ghi (`POST`/`PUT`), truyền khóa ngoại dạng `subjectId`, `lecturerId`, `roomId`, `sectionId`.
  - Khi đọc response (`GET`), các thực thể chính (`subject`, `section`, `registration`, `receipt`) trả khóa chính tên là `id` và có thể đính kèm object con (`subject`, `lecturer`, `room`).
- **Xác thực JWT**:
  - `POST /api/auth/login` trả `{ accessToken, tokenType: "Bearer", expiresIn: 3600, user }`.
  - Client gửi header `Authorization: Bearer <accessToken>` trong các request tiếp theo.

---

## 2. Cấu trúc Phản hồi Lỗi & Bảng Mã lỗi (`ErrorCode`)

Mọi lỗi nghiệp vụ, xác thực và lỗi tầng Gateway đều trả về cùng cấu trúc `ErrorResponse`:

```json
{
  "status": 409,
  "error": "CREDIT_LIMIT_BELOW_MIN",
  "message": "Không thể hủy vì số tín chỉ sẽ thấp hơn mức tối thiểu",
  "details": [
    { "field": "credits", "message": "Số tín chỉ hiện tại: 12, sau khi hủy: 9, tối thiểu cần: 12" }
  ],
  "path": "/api/registrations/15",
  "timestamp": "2026-12-17T16:00:00+07:00"
}
```

> **Quy tắc phía Frontend**: Luôn rẽ nhánh xử lý theo trường `error`, không bao giờ so khớp chuỗi `message`; chuẩn hóa `details` thành mảng `FieldError[]` (có thể mang thêm trường mở rộng xung đột lịch như `conflictType`, `withSectionCode`, `dayOfWeek`, `periods`, `weeks`).

| Mã lỗi (`error`) | HTTP | Ý nghĩa & Hành vi xử lý trên UI |
|---|---:|---|
| `VALIDATION_ERROR` | 400 | Dữ liệu đầu vào không hợp lệ; gắn `details[].field` vào từng ô nhập trên form. |
| `INVALID_WEEK` | 400 | Tuần truy vấn nằm ngoài phạm vi `1..20` của học kỳ `2026.2`. |
| `UNAUTHORIZED`, `TOKEN_EXPIRED` | 401 | Chưa đăng nhập hoặc token hết hạn; xóa phiên + cache và chuyển về `/login`. |
| `INVALID_CREDENTIALS` | 401 | Sai tên đăng nhập hoặc mật khẩu. |
| `ACCOUNT_LOCKED` | 403 | Tài khoản đã bị khóa. |
| `FORBIDDEN` | 403 | Không đủ quyền truy cập tài nguyên; hiển thị thông báo lỗi, **không** đăng xuất. |
| `NOT_FOUND` | 404 | Không tìm thấy bản ghi yêu cầu. |
| `TUITION_RATE_NOT_FOUND` | 404 | Chưa được cấu hình đơn giá học phí hiệu lực phù hợp. |
| `INVOICE_NOT_FOUND` | 404 | Không tìm thấy hóa đơn học phí của sinh viên. |
| `DUPLICATE_CODE` | 409 | Trùng mã môn học, mã lớp học phần hoặc trùng khoảng hiệu lực đơn giá. |
| `SCHEDULE_CONFLICT` | 409 | Trùng lịch phòng học hoặc giảng viên khi tạo/cập nhật lớp học phần. |
| `SUBJECT_HAS_SECTIONS` | 409 | Không thể xóa môn học đang có lớp học phần. |
| `SECTION_HAS_REGISTRATIONS` | 409 | Không thể đổi môn học (`subjectId`) của lớp đã có sinh viên đăng ký. *(Lưu ý: `ADMIN` vẫn được phép xóa cascade lớp đã mở qua `DELETE /api/sections/{id}`).* |
| `SECTION_HAS_ACADEMIC_RECORDS` | 409 | Không thể đổi lịch học của lớp nếu làm mồ côi các buổi đã có dữ liệu điểm danh. |
| `CAPACITY_BELOW_ENROLLMENT` | 409 | Không thể giảm `maxCapacity` xuống thấp hơn `currentEnrollment` hiện tại. |
| `GRADE_COMPONENTS_LOCKED` | 409 | Không thể sửa cấu trúc cột điểm sau khi giảng viên đã nhập điểm. |
| `CLASS_FULL` | 409 | Lớp học phần đã đủ sĩ số; gọi `refetch` lại danh sách lớp. |
| `ALREADY_REGISTERED` | 409 | Sinh viên đã đăng ký lớp học phần này. |
| `SAME_SUBJECT_REGISTERED` | 409 | Sinh viên đã đăng ký một lớp khác của cùng môn học. |
| `STUDENT_SCHEDULE_CONFLICT` | 409 | Lớp đăng ký bị trùng lịch học (cùng thứ, giao tiết và giao tập tuần thực học) với lớp đã đăng ký. |
| `CREDIT_LIMIT_EXCEEDED` | 409 | Tổng số tín chỉ vượt quá mức tối đa (`24 TC`). |
| `CREDIT_LIMIT_BELOW_MIN` | 409 | Không thể hủy lớp vì sẽ làm tổng tín chỉ tụt xuống dưới mức tối thiểu (`12 TC`). |
| `INVOICE_ALREADY_PAID` | 409 | Hóa đơn đã được nộp đủ tiền. |
| `INVOICE_CANCELLED` | 409 | Hóa đơn đã bị hủy, không nhận thanh toán. |
| `PAYLOAD_TOO_LARGE` | 413 | Tầng Gateway từ chối request có body vượt quá `1 MB`. |
| `TOO_MANY_REQUESTS` | 429 | Tầng Gateway giới hạn tốc độ gọi API (kèm header `Retry-After`). |
| `INTERNAL_ERROR` | 500 / 502..504 | Lỗi hệ thống hoặc lỗi kết nối upstream; hiển thị thông báo thân thiện, không lộ chi tiết kỹ thuật. |

---

## 3. Danh mục Endpoint Chính (`/api`)

| Nhóm | Method & Đường dẫn | Quyền truy cập | Mô tả |
|---|---|---|---|
| **Auth** | `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout` | Công khai (`login`) / Đã đăng nhập | Đăng nhập, lấy thông tin tài khoản hiện tại, đăng xuất. |
| **Catalog** | `GET /api/subjects`, `POST /api/subjects`, `PUT/DELETE /api/subjects/{id}` | Công khai (`GET`) / `ADMIN` | Tra cứu công khai và quản lý danh mục môn học. |
| **Sections** | `GET /api/sections`, `GET /api/sections/lookups`, `POST /api/sections`, `PUT/DELETE /api/sections/{id}` | `ADMIN` & `STUDENT` (`GET /sections`) / `ADMIN` (`lookups`, `POST`, `PUT`, `DELETE`) | Tra cứu lớp học phần (kèm `lecturerKeyword`, `weekType`, `remainingSeats`, `full`, `registeredByMe`) và quản lý lớp (`DELETE` xóa cascade đăng ký, hồ sơ học tập và tính lại học phí). |
| **Roster** | `GET /api/sections/{id}/students` | `ADMIN` / `LECTURER` phụ trách | Xem danh sách sinh viên đã đăng ký vào lớp học phần. |
| **Registration** | `POST /api/registrations`, `DELETE /api/registrations/{id}`, `GET /api/registrations/me` | `STUDENT` | **Đăng ký lớp**, hủy đăng ký của chính mình và xem danh sách lớp đã đăng ký. |
| **Timetable** | `GET /api/students/me/timetable`, `GET /api/lecturers/me/timetable`, `GET /api/lecturers/me/sections`, `POST /api/timetable/check` | `STUDENT` / `LECTURER` / `ADMIN` (`POST /timetable/check`) | Xem thời khóa biểu theo tuần (kèm `currentWeek`, `numWeeks`) và kiểm tra xung đột lịch học. |
| **Academic (UC010)** | `GET/PUT /api/sections/{id}/attendance`, `GET/PUT /api/sections/{id}/grades`, `GET/PUT /api/sections/{id}/grade-components`, `GET /api/sections/{id}/exports/{attendance,grades}` | `LECTURER` phụ trách (`ADMIN` cấu hình/xem `grade-components`) | Điểm danh theo ngày học thực tế, cấu hình cột điểm, nhập bảng điểm và xuất 2 file Excel (`.xlsx`) riêng biệt. |
| **Tuition** | `GET /api/tuition/me`, `POST /api/tuition/me/payments`, `GET /api/receipts/me`, `GET /api/receipts/{id}`, `GET /api/receipts/{id}/pdf` | `STUDENT` (`ADMIN` xem/tải được `receipts/{id}` và `pdf`) | Sinh viên xem hóa đơn, nộp học phí một lần idempotent và xem/tải biên lai điện tử (`application/pdf`). |
| **Tuition Admin** | `GET /api/admin/tuition-rates`, `GET /api/admin/tuition-rates/options`, `POST /api/admin/tuition-rates`, `PUT/DELETE /api/admin/tuition-rates/{id}`, `POST /api/admin/tuition/invoices/generate`, `GET /api/admin/tuition/invoices`, `GET /api/admin/tuition/reports/summary` | `ADMIN` | Quản lý đơn giá; `options.majors` lấy ngành phân biệt từ hồ sơ sinh viên, còn ngành không tồn tại bị từ chối và mức trùng khóa/ngành trong khoảng hiệu lực trả `409`. |

---

## 4. Thiết kế Cơ sở Dữ liệu (`db/schema.sql` – 14 bảng)

Tên bảng dùng `UPPER_SNAKE_CASE`, tên cột dùng `snake_case`. Mỗi bảng trong `db/schema.sql` đều có khối chú thích mô tả giới hạn và ý nghĩa từng thuộc tính ngay phía trước lệnh `CREATE TABLE`.

### Nhóm 1: Tài khoản & Danh mục Đào tạo (7 bảng)
1. `USERS`: Tài khoản đăng nhập (`user_id`, `username`, `password_hash`, `full_name`, `email`, `role` [`ADMIN`/`LECTURER`/`STUDENT`], `status` [`ACTIVE`/`LOCKED`]).
2. `STUDENTS`: Hồ sơ sinh viên (`student_id`, `user_id`, `student_code`, `cohort`, `major`).
3. `LECTURERS`: Hồ sơ giảng viên (`lecturer_id`, `user_id`, `lecturer_code`, `department`).
4. `SUBJECTS`: Môn học (`subject_id`, `subject_code`, `name`, `credits`, `tuition_credits`, `description`).
5. `ROOMS`: Phòng học — chuẩn hóa 10 phòng thuộc các tòa `D9`, `B1`, `D4` với sức chứa `40..100` (`room_id`, `room_code`, `building`, `capacity`).
6. `COURSE_SECTIONS`: Lớp học phần kỳ `2026.2` (`section_id`, `section_code`, `subject_id`, `lecturer_id`, `room_id`, `day_of_week` [`2..7`], `start_period` [`1..10`], `end_period` [`1..10`], `start_week` [`1..20`], `end_week` [`1..20`], `week_type` [`ALL`/`ODD`/`EVEN`], `max_capacity`, `current_enrollment`).
7. `REGISTRATIONS`: Bản ghi đăng ký lớp của sinh viên (`registration_id`, `student_id`, `section_id`, `registered_at`; khóa duy nhất `(student_id, section_id)`).

### Nhóm 2: Điểm danh & Bảng điểm – UC010 (3 bảng)
8. `ATTENDANCE_RECORDS`: Điểm danh theo buổi học (`attendance_id`, `section_id`, `student_id`, `class_date`, `status` [`PRESENT`/`ABSENT`/`LATE`/`EXCUSED`], `note`, `marked_by_user_id`, `marked_at`; duy nhất theo `(section_id, student_id, class_date)`).
9. `SECTION_GRADE_COMPONENTS`: Cấu hình cột điểm của lớp (`component_id`, `section_id`, `name`, `weight_percent` [`1..100`], `max_score`, `display_order`).
10. `STUDENT_GRADES`: Điểm từng cột của sinh viên (`grade_id`, `component_id`, `student_id`, `score`, `graded_by_user_id`, `graded_at`; duy nhất theo `(component_id, student_id)`).

### Nhóm 3: Học phí & Biên lai Điện tử (4 bảng)
11. `TUITION_RATES`: Bảng đơn giá 1 TCHP theo khóa, ngành và khoảng ngày hiệu lực (`rate_id`, `cohort`, `major`, `price_per_credit`, `effective_from`, `effective_to`, `description`, `created_by_user_id`, `created_at`).
12. `TUITION_INVOICES`: Hóa đơn học phí kỳ `2026.2` của mỗi sinh viên (`invoice_id`, `student_id` [UNIQUE], `total_credits`, `total_tuition_credits`, `total_tuition`, `amount_due`, `amount_paid`, `status` [`UNPAID`/`PARTIALLY_PAID`/`PAID`/`CANCELLED`], `is_stale`, `generated_at`, `updated_at`).
13. `TUITION_INVOICE_ITEMS`: Snapshot chi tiết từng môn học trong hóa đơn (`item_id`, `invoice_id`, `subject_id`, `subject_code`, `subject_name`, `credits`, `tuition_credits`, `price_per_credit`, `amount`; duy nhất theo `(invoice_id, subject_id)`).
14. `RECEIPTS`: Giao dịch thanh toán gộp chung với biên lai điện tử bất biến (`receipt_id`, `receipt_no` [`BL-2026.2-XXXXXX`], `invoice_id`, `student_id`, `amount`, `amount_in_words`, `idempotency_key`, `payment_method`, `note`, `issued_at`, `receipt_data` JSON bất biến; duy nhất theo `(student_id, idempotency_key)`).
