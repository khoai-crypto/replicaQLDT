# Đề cương báo cáo đồ án môn học IT3180 — Nhóm 20

> **Tên đề tài đề xuất:** Xây dựng hệ thống Quản lý và Đăng ký Học phần trực tuyến (QLDT)  
> **Môn học:** IT3180 — Nhóm 20  
> **Đơn vị:** Trường Đại học Bách khoa Hà Nội (điều chỉnh theo đơn vị thực tế)  
> **Hình thức:** Báo cáo đồ án môn học / bài tập lớn học kỳ  
> **Độ dài dự kiến:** 45–60 trang nội dung + phụ lục (không kể bìa, mục lục, tài liệu tham khảo)  
> **Ngôn ngữ:** Tiếng Việt; thuật ngữ kỹ thuật giữ nguyên tiếng Anh khi cần.

Tài liệu này là **đề cương**, không phải bản báo cáo hoàn chỉnh. Mỗi mục dưới đây nêu rõ nội dung cần viết, bảng/hình cần chèn và số liệu cần đối chiếu. Khi viết chính thức, thay các phần trong ngoặc vuông `[...]` bằng thông tin thực tế của nhóm.

---

## 0. Thông tin trang bìa và phần đầu

### 0.1. Trang bìa

- Tên trường, khoa/viện, bộ môn.
- Logo trường (nếu quy định).
- Tên môn học: **IT3180 — Phát triển ứng dụng web / Đồ án môn học** (ghi đúng theo chương trình).
- Tên đề tài: **Xây dựng hệ thống Quản lý và Đăng ký Học phần trực tuyến**.
- Mã nhóm: **Nhóm 20**.
- Thành viên thực hiện: họ tên, MSSV, lớp, vai trò trong nhóm.
- Giảng viên hướng dẫn.
- Học kỳ, năm học, địa điểm, tháng/năm nộp.

### 0.2. Trang cam kết và nhận xét

- Cam kết kết quả là sản phẩm của nhóm, có trích dẫn nguồn tham khảo.
- Phần nhận xét của giảng viên (nếu mẫu yêu cầu).
- Chữ ký thành viên (nếu quy định).

### 0.3. Lời cảm ơn

- Cảm ơn giảng viên hướng dẫn, đơn vị hỗ trợ, các thành viên đã phối hợp.
- Giữ ngắn gọn, không dùng nội dung chung chung.

### 0.4. Mục lục, danh mục hình, danh mục bảng

- Sinh tự động từ tiêu đề chương/mục.
- Liệt kê số hình, số bảng, số công thức, số đoạn mã.
- Đánh số hình/bảng theo chương (ví dụ Hình 3.4, Bảng 5.2).

### 0.5. Danh mục từ viết tắt

| Từ viết tắt | Nghĩa đầy đủ |
|---|---|
| API | Application Programming Interface |
| CSDL | Cơ sở dữ liệu |
| ERD | Entity–Relationship Diagram |
| JWT | JSON Web Token |
| RBAC | Role-Based Access Control |
| SPA | Single Page Application |
| TCHP | Tín chỉ học phí |
| UC | Use Case |
| UAT | User Acceptance Testing |
| CI/CD | Continuous Integration / Continuous Delivery |
| ORM | Object–Relational Mapping |

---

## 1. Cấu trúc tổng thể và phân bổ trang

| Phần | Nội dung | Số trang dự kiến |
|---|---|---:|
| Mở đầu | Lý do, mục tiêu, phạm vi, phương pháp, đóng góp, bố cục | 3–4 |
| Chương 1 | Cơ sở lý thuyết và công nghệ | 7–9 |
| Chương 2 | Khảo sát, phân tích yêu cầu và quy tắc nghiệp vụ | 9–12 |
| Chương 3 | Thiết kế hệ thống | 12–15 |
| Chương 4 | Triển khai và các vấn đề kỹ thuật | 10–12 |
| Chương 5 | Kiểm thử và đánh giá | 8–10 |
| Chương 6 | Kết luận và hướng phát triển | 2–3 |
| Tài liệu tham khảo | Nguồn tham khảo | 2–3 |
| Phụ lục | API, CSDL, test case, lệnh, ảnh chụp | 15–25 |

**Ghi chú:** Nếu quy định của môn học yêu cầu 30–40 trang, giảm Chương 1 và Phụ lục; không cắt Chương 2–5 vì đây là phần thể hiện đóng góp chính.

---

## 2. Đề cương chi tiết

### PHẦN MỞ ĐẦU (3–4 trang)

#### 2.1. Lý do chọn đề tài

- Bối cảnh đăng ký học phần tại trường: số lượng sinh viên/lớp lớn, nhiều thao tác đồng thời, dễ vượt sĩ số, trùng lịch, sai học phí.
- Hạn chế của cách quản lý thủ công/bán thủ công: nhập liệu trùng, khó kiểm soát tín chỉ, khó đối chiếu biên lai.
- Nhu cầu thực tế: một cổng duy nhất cho sinh viên, giảng viên và quản trị viên; dữ liệu nhất quán; thao tác an toàn khi có tranh chấp.
- Lý do chọn hướng công nghệ: React + FastAPI + MySQL + Nginx, phù hợp đồ án vừa và nhỏ, dễ tách lớp, dễ kiểm thử, có thể đóng gói Docker.
- Phạm vi thực tế của nhóm: một học kỳ duy nhất `2026.1`; không làm đa học kỳ, không làm tiên quyết/song hành, không chia đợt học phí.

#### 2.2. Mục tiêu của đồ án

- Mục tiêu tổng quát: xây dựng hệ thống QLDT đáp ứng UC001–UC010 và phân hệ học phí/biên lai.
- Mục tiêu cụ thể:
  1. Xác thực JWT và phân quyền `ADMIN`, `LECTURER`, `STUDENT`.
  2. Quản lý môn học, lớp học phần, kiểm tra xung đột phòng/giảng viên.
  3. Đăng ký/hủy lớp an toàn đồng thời, giới hạn `12–24 TC`, chống vượt sĩ số.
  4. Thời khóa biểu sinh viên/giảng viên; điểm danh, bảng điểm, xuất Excel.
  5. Tính học phí theo TCHP, thanh toán một lần, biên lai PDF.
  6. Đóng gói bằng Docker, có gateway, CI/CD và bộ kiểm thử/UAT.

#### 2.3. Phạm vi và giới hạn

- **Trong phạm vi:** 1 học kỳ `2026.1`; 3 vai trò; UC001–UC010; học phí một lần; biên lai điện tử; quản trị danh mục; báo cáo Excel; Docker/CI.
- **Ngoài phạm vi:** đa học kỳ, học phần tiên quyết/song hành, đổi lớp nguyên tử, gợi ý thời khóa biểu tự động, miễn giảm học phí, chia đợt nộp, thanh toán qua cổng thật, quên mật khẩu/đăng ký tài khoản.
- **Ràng buộc dữ liệu:** 17 bảng; 1 học kỳ; tài khoản do nhà trường cấp; không có API tạo tài khoản công khai.

#### 2.4. Đối tượng và phương pháp thực hiện

- Đối tượng: sinh viên, giảng viên, quản trị viên đào tạo.
- Phương pháp:
  - Khảo sát quy trình nghiệp vụ và đặc tả yêu cầu.
  - Thiết kế hướng đối tượng, tách lớp Controller–Service–Repository–Entity–DTO.
  - Thiết kế CSDL quan hệ chuẩn hóa, ràng buộc toàn vẹn.
  - Phát triển tăng dần theo use case, kiểm thử sau mỗi phân hệ.
  - Kiểm thử đơn vị/API, tích hợp, UAT, đo tải bằng k6.
  - Đóng gói Docker Compose và thiết lập CI/CD.

#### 2.5. Đóng góp chính của nhóm

- Nêu rõ các điểm không chỉ là CRUD:
  - Khóa dòng sinh viên + cập nhật sĩ số nguyên tử chống tranh chấp.
  - Kiểm tra xung đột lịch dùng chung cho sinh viên/phòng/giảng viên.
  - Thanh toán idempotent + cấp số biên lai tuần tự có khóa.
  - Snapshot hóa đơn/biên lai bất biến.
  - Hợp đồng API OpenAPI + TypeScript dùng chung, giảm lệch FE–BE.
  - Bộ test 84 ca + UAT 96 ca API + kịch bản k6.

#### 2.6. Bố cục báo cáo

- Tóm tắt 1 đoạn: Chương 1 cơ sở lý thuyết; Chương 2 yêu cầu; Chương 3 thiết kế; Chương 4 triển khai; Chương 5 kiểm thử; Chương 6 kết luận.

---

### CHƯƠNG 1 — CƠ SỞ LÝ THUYẾT VÀ CÔNG NGHỆ (7–9 trang)

#### 1.1. Bài toán quản lý đào tạo và đăng ký học phần

- Mô hình đào tạo theo tín chỉ; các thực thể: môn học, lớp học phần, học kỳ, phòng, giảng viên, sinh viên.
- Các nghiệp vụ chính: mở lớp, đăng ký, hủy, xếp lịch, điểm danh, điểm, học phí.
- Các khó khăn kỹ thuật: tranh chấp chỗ cuối, trùng lịch, toàn vẹn sĩ số, tính tiền theo TCHP, biên lai.

#### 1.2. Kiến trúc ứng dụng web và SPA

- Mô hình client–server, RESTful API, JSON.
- SPA và ưu/nhược điểm; same-origin qua gateway.
- Kiến trúc phân lớp: presentation – application – domain – infrastructure.
- Vai trò của API Gateway (định tuyến, rate limit, header bảo mật).

#### 1.3. Công nghệ Frontend

- **React 19 + TypeScript**: component, hook, lazy loading, type safety.
- **Vite**: dev server, build, code splitting.
- **Ant Design 5**: bảng, form, modal, thông báo; patch React 19.
- **React Router 7**: định tuyến, route guard theo vai trò.
- **TanStack Query 5**: cache, `staleTime`, `invalidateQueries`, `keepPreviousData`.
- **Axios**: interceptor gắn JWT, xử lý 401.
- **Vì sao chọn:** hệ sinh thái mạnh, UI nhanh, phù hợp đồ án; cần lưu ý bundle lớn.

#### 1.4. Công nghệ Backend

- **FastAPI**: khai báo route, Pydantic validation, OpenAPI tự sinh, dependency injection.
- **SQLAlchemy 2**: ORM, session, transaction, `with_for_update`.
- **Alembic**: migration, `upgrade head`, `check`.
- **Pydantic 2**: DTO camelCase, validator, alias generator.
- **JWT (PyJWT)** và **Bcrypt**: xác thực, băm mật khẩu.
- **ReportLab**: sinh PDF biên lai; **openpyxl**: xuất Excel.
- **Vì sao chọn:** hiệu năng, tài liệu tốt, dễ tách lớp; cần xử lý timezone và transaction cẩn thận.

#### 1.5. Cơ sở dữ liệu MySQL

- MySQL 8.4, InnoDB, utf8mb4, CHECK constraint, JSON.
- Giao dịch, khóa dòng, mức cô lập; ảnh hưởng của timezone.
- Chuẩn hóa dữ liệu và ràng buộc khóa ngoại `ON UPDATE CASCADE ON DELETE RESTRICT`.

#### 1.6. Nginx API Gateway

- Reverse proxy, định tuyến `/api` và frontend.
- Rate limit theo IP, `proxy_next_upstream off`, header bảo mật, `X-Request-Id`.
- Chuyển lỗi gateway (429/413/502/503/504) thành JSON thống nhất.

#### 1.7. Docker, Docker Compose và CI/CD

- Container hóa backend/frontend/gateway/database.
- Healthcheck, `depends_on`, volume.
- GitHub Actions: lint, test, migration, build, integration, publish GHCR, deploy SSH.
- Ưu điểm: môi trường nhất quán; nhược điểm: image lớn, cần cấu hình port/timezone.

#### 1.8. So sánh và lý do lựa chọn công nghệ

- Bảng so sánh ngắn: React vs Vue; FastAPI vs Django/Spring; MySQL vs PostgreSQL; Nginx gateway vs gọi trực tiếp.
- Kết luận lựa chọn phù hợp thời gian, kỹ năng nhóm, yêu cầu đồ án.

**Hình/bảng gợi ý**

- Hình 1.1: Kiến trúc tổng quát (client → gateway → backend → MySQL).
- Bảng 1.1: Công nghệ và phiên bản chính.
- Bảng 1.2: So sánh lựa chọn công nghệ.

---

### CHƯƠNG 2 — KHẢO SÁT, PHÂN TÍCH YÊU CẦU VÀ QUY TẮC NGHIỆP VỤ (9–12 trang)

#### 2.1. Khảo sát hiện trạng và yêu cầu người dùng

- Mô tả quy trình hiện tại (nếu có) và các điểm nghẽn.
- Phỏng vấn/khảo sát 3 nhóm người dùng: sinh viên, giảng viên, quản trị viên.
- Bảng pain point → yêu cầu hệ thống.

#### 2.2. Tác nhân và quyền hạn

| Tác nhân | Quyền chính |
|---|---|
| Khách | Xem danh mục môn công khai tại `/courses` |
| STUDENT | Đăng ký/hủy lớp, xem TKB, học phí, biên lai |
| LECTURER | Lịch dạy, lớp phụ trách, điểm danh, nhập điểm, Excel |
| ADMIN | CRUD môn/lớp, xếp lịch, cấu hình điểm, học phí, biên lai, báo cáo |

- Vẽ **Use Case tổng quát** với 4 tác nhân.
- Ghi chú: JWT stateless; logout chỉ xóa token phía client.

#### 2.3. Danh sách ca sử dụng UC001–UC010

| Mã | Tên | Tác nhân | Đầu vào/đầu ra chính |
|---|---|---|---|
| UC001 | Đăng nhập & phân quyền | Tất cả | username/password → JWT + user |
| UC002 | Quản lý môn học & lớp học phần | ADMIN | CRUD, kiểm tra trùng mã/lịch |
| UC003 | Xem danh sách SV lớp | ADMIN | Danh sách + sĩ số |
| UC004 | Quản lý phiên & chống IDOR | STUDENT/LECTURER | Token, quyền sở hữu |
| UC005 | Đăng ký lớp | STUDENT | Giỏ lớp → bản ghi đăng ký |
| UC006 | Hủy đăng ký lớp | STUDENT | Xóa đăng ký, cập nhật sĩ số |
| UC007 | Thời khóa biểu sinh viên | STUDENT | Tuần → lịch học |
| UC008 | Lịch giảng dạy giảng viên | LECTURER | Tuần → lịch dạy |
| UC009 | Xem danh sách SV lớp | LECTURER | Lớp phụ trách → danh sách |
| UC010 | Điểm danh, bảng điểm, Excel | LECTURER/ADMIN | Điểm danh, cột điểm, file `.xlsx` |
| Học phí | Học phí & biên lai | STUDENT/ADMIN | Hóa đơn, thanh toán, PDF |

- Với mỗi UC, trình bày: mục tiêu, tiền điều kiện, luồng chính, luồng ngoại lệ, hậu điều kiện.
- Ưu tiên mô tả kỹ UC005, UC006, UC010 và học phí vì đây là phần kỹ thuật nổi bật.

#### 2.4. Yêu cầu chức năng

- Nhóm theo phân hệ: Auth, Catalog, Registration, Timetable, Academic Records, Tuition/Receipt.
- Bảng yêu cầu chức năng: mã FR, mô tả, độ ưu tiên, UC liên quan.
- Ghi rõ các API tương ứng (có thể để bảng đầy đủ ở Phụ lục A).

#### 2.5. Yêu cầu phi chức năng

- **Hiệu năng:** p95 API đọc dưới 2 giây (theo k6); đăng ký đồng thời không vượt sĩ số.
- **Bảo mật:** JWT, Bcrypt, RBAC, chống IDOR, không lộ `password_hash`/token/SQL/stack trace.
- **Toàn vẹn:** `current_enrollment ≤ max_capacity`; tổng tín chỉ `12–24`; hóa đơn không vượt số phải nộp.
- **Khả dụng:** thông báo lỗi tiếng Việt theo mã lỗi; UI responsive cơ bản.
- **Bảo trì:** tách lớp, migration, test, tài liệu API.
- **Triển khai:** Docker Compose, gateway một điểm vào, CI/CD.

#### 2.6. Quy tắc nghiệp vụ cốt lõi

Trình bày thành bảng/đoạn đánh số:

1. Một học kỳ hoạt động duy nhất `2026.1`.
2. Giới hạn tín chỉ `12–24 TC`; cấu hình qua biến môi trường.
3. Không đăng ký trùng lớp; không đăng ký hai lớp cùng môn; không trùng lịch.
4. Sĩ số cập nhật nguyên tử; không vượt `max_capacity`.
5. Hủy lớp không làm tổng tín chỉ dưới 12; dọn điểm danh/điểm lẻ.
6. Xung đột lịch xác định theo thứ + tiết giao + tuần giao.
7. Điểm tổng kết chỉ tính khi đủ cột; quy đổi thang 10; làm tròn 0,5 gần nhất.
8. Học phí = TCHP × đơn giá; đơn giá ưu tiên Khóa+Ngành → Khóa → Ngành → Chung.
9. Thanh toán một lần toàn bộ số còn nợ; idempotent theo `idempotencyKey`.
10. Biên lai bất biến từ snapshot; số biên lai tuần tự theo học kỳ.
11. Không tiên quyết/song hành; không đổi lớp nguyên tử; không miễn giảm.

#### 2.7. Ngoài phạm vi và giả định

- Liệt kê rõ các tính năng không làm (như mục 2.3).
- Giả định: tài khoản do nhà trường cấp; dữ liệu seed là dữ liệu giả; thanh toán giả lập; một học kỳ.

#### 2.8. Biểu đồ và đặc tả động

- Use Case tổng quát + Use Case chi tiết cho UC005/UC010/Học phí.
- Activity diagram: đăng ký lớp; hủy lớp; tính học phí; thanh toán.
- Sequence diagram: đăng nhập; đăng ký lớp (lock + atomic update); thanh toán idempotent; xuất Excel/PDF.
- State machine: trạng thái hóa đơn `UNPAID → PAID`, `CANCELLED`.
- Ma trận truy vết yêu cầu → API → màn hình → test (tham khảo `docs/traceability-and-testing.md`).

**Hình/bảng gợi ý**

- Hình 2.1: Use Case tổng quát.
- Hình 2.2: Activity đăng ký lớp.
- Hình 2.3: Sequence thanh toán.
- Bảng 2.1: UC001–UC010.
- Bảng 2.2: Yêu cầu phi chức năng.
- Bảng 2.3: Quy tắc nghiệp vụ.

---

### CHƯƠNG 3 — THIẾT KẾ HỆ THỐNG (12–15 trang)

#### 3.1. Kiến trúc tổng thể

- Sơ đồ thành phần: Browser → Nginx Gateway → (Frontend SPA | FastAPI) → MySQL.
- Luồng request: `/` → frontend; `/api/*` → backend; `/health` → gateway; `/health/backend` → backend.
- Lý do dùng gateway: một origin, giảm CORS, rate limit, header bảo mật, log tập trung.
- Sơ đồ triển khai Docker Compose: 4 service, volume `dbdata`, healthcheck.

#### 3.2. Kiến trúc Backend

- Sơ đồ lớp: Controller → Service → Repository → Entity; DTO cho vào/ra.
- Vai trò từng lớp:
  - Controller: nhận request, phân quyền, gọi service.
  - Service: nghiệp vụ, transaction, ném `AppError`.
  - Repository: truy vấn, khóa dòng, không commit.
  - Entity: ánh xạ bảng/cột.
  - DTO: camelCase, validate, serialize.
- `core/`: config, database, error codes, exception handlers, timeutil, logging.
- `security/`: JWT, password, dependencies (RBAC).
- Quy ước một use case = một transaction; lỗi → rollback.

#### 3.3. Thiết kế CSDL 17 bảng

- ERD đầy đủ, chia nhóm:
  1. Tài khoản & danh mục: `USERS`, `STUDENTS`, `LECTURERS`, `SUBJECTS`, `SEMESTERS`, `ROOMS`, `COURSE_SECTIONS`, `REGISTRATIONS`.
  2. Hồ sơ học tập: `ATTENDANCE_RECORDS`, `SECTION_GRADE_COMPONENTS`, `STUDENT_GRADES`.
  3. Học phí & biên lai: `TUITION_RATES`, `TUITION_INVOICES`, `TUITION_INVOICE_ITEMS`, `TUITION_PAYMENTS`, `RECEIPTS`, `RECEIPT_SEQUENCES`.
- Với mỗi bảng: mục đích, khóa chính/ngoại, ràng buộc UNIQUE/CHECK, index, quan hệ.
- Bảng dữ liệu mẫu đại diện (không cần chụp toàn bộ).
- Giải thích các quyết định:
  - `current_enrollment` lưu trên `COURSE_SECTIONS` để khóa/atomic update.
  - Snapshot `TUITION_INVOICE_ITEMS` và `RECEIPTS.receipt_data` để hóa đơn/biên lai bất biến.
  - `RECEIPT_SEQUENCES` để cấp số tuần tự.
  - Dùng `JSON` cho snapshot biên lai.
  - Không có bảng `TUITION_INSTALLMENTS` (đã bỏ chia đợt).
- Bảng so sánh schema `db/schema.sql` với migration Alembic (nếu cần) và lưu ý kiểm tra `alembic check`.

#### 3.4. Thiết kế API

- Quy ước: prefix `/api`, JSON camelCase, enum `UPPER_SNAKE_CASE`, ngày `yyyy-MM-dd`, datetime `+07:00`.
- Danh sách endpoint theo nhóm; bảng đầy đủ ở Phụ lục A.
- Cấu trúc `ErrorResponse` thống nhất: `status`, `error`, `message`, `details`, `path`, `timestamp`.
- Bảng mã lỗi chính: `VALIDATION_ERROR`, `UNAUTHORIZED`, `FORBIDDEN`, `NOT_FOUND`, `DUPLICATE_CODE`, `SCHEDULE_CONFLICT`, `CLASS_FULL`, `ALREADY_REGISTERED`, `SAME_SUBJECT_REGISTERED`, `STUDENT_SCHEDULE_CONFLICT`, `CREDIT_LIMIT_EXCEEDED`, `CREDIT_LIMIT_BELOW_MIN`, `CAPACITY_BELOW_ENROLLMENT`, `GRADE_COMPONENTS_LOCKED`, `INVOICE_*`, `TUITION_RATE_NOT_FOUND`, `INTERNAL_ERROR`.
- Hợp đồng OpenAPI + `api-types.ts` dùng chung; quy trình cập nhật hợp đồng.
- Phân trang: `page`, `size`, `sort`; response `items`, `page`, `size`, `totalItems`, `totalPages`.
- Hỗ trợ sắp xếp qua tham số `sort` với whitelist trường và hướng `asc/desc`.

#### 3.5. Thiết kế giao diện và điều hướng

- Sơ đồ route:
  - Công khai: `/login`, `/courses`.
  - Sinh viên: `/app/sections`, `/app/registrations`, `/app/timetable`, `/app/tuition`.
  - Giảng viên: `/app/timetable`, `/app/sections`, `/app/sections/:id/students`.
  - Admin: `/app/subjects`, `/app/sections`, `/app/timetable/manage`, `/app/tuition/manage`, `/app/sections/:id/students`.
- Nguyên tắc UI:
  - Menu theo vai trò; route guard; 401 → `/login`, 403 → thông báo không đăng xuất.
  - Bảng dữ liệu, bộ lọc debounce, phân trang.
  - Giỏ đăng ký + TKB dự kiến; cảnh báo trùng lịch/tín chỉ.
  - Form validate phía client, lỗi server gắn vào trường.
- Wireframe/mockup cho 8–10 màn hình chính:
  1. Đăng nhập.
  2. Danh mục học phần công khai.
  3. Đăng ký lớp (bảng + giỏ + TKB).
  4. Lớp đã đăng ký.
  5. Thời khóa biểu.
  6. Học phí & biên lai.
  7. Quản lý môn học/lớp.
  8. Xếp lịch & phân công.
  9. Danh sách lớp + điểm danh + bảng điểm.
  10. Quản lý học phí.
- Ghi chú accessibility cơ bản: label, aria-label, thông báo lỗi.

#### 3.6. Thiết kế bảo mật

- JWT HS256, `sub`, `role`, `iat`, `exp` 3600 giây; không refresh token.
- Bcrypt salt; không trả `password_hash`.
- RBAC 2 lớp: dependency theo vai trò + kiểm tra sở hữu trong service.
- Chống IDOR: `/me`, kiểm tra `student_id`/`lecturer_id`.
- Gateway: rate limit login/API, body limit 1 MB, header bảo mật, ẩn version Nginx.
- Không lộ stack trace/SQL; log lỗi server.
- Ma trận quyền endpoint (bảng).

#### 3.7. Thiết kế đồng thời và toàn vẹn

- Đăng ký:
  1. `SELECT ... FOR UPDATE` trên sinh viên.
  2. Kiểm tra trùng lớp/môn/lịch/tín chỉ.
  3. `UPDATE ... WHERE current_enrollment < max_capacity`.
  4. Insert registration trong cùng transaction.
- Hủy: khóa sinh viên, kiểm tra tối thiểu, xóa điểm danh/điểm, giảm sĩ số.
- Thanh toán: khóa hóa đơn, kiểm tra trạng thái, idempotency key unique, cấp số biên lai có khóa.
- Admin cập nhật lớp: khóa phòng/giảng viên, kiểm tra xung đột trên dữ liệu seed đã được kiểm chứng không xung đột.
- Bảng tình huống tranh chấp và cách xử lý.

#### 3.8. Thiết kế tính học phí và biên lai

- Công thức: `amount = int(Decimal(tuition_credits) * Decimal(price_per_credit))`.
- Thứ tự ưu tiên đơn giá: Khóa+Ngành → Khóa → Ngành → Chung.
- Hiệu lực `effective_from`/`effective_to`; chọn theo ngày bắt đầu học kỳ.
- Hóa đơn: tổng, phải nộp, đã nộp, trạng thái, `is_stale`.
- Thanh toán một lần; snapshot môn học; biên lai PDF có QR, số tiền bằng chữ.
- Bảng ví dụ tính tiền với 3–4 môn, TCHP khác TC.
- Mốc thời gian được lưu và hiển thị thống nhất theo múi giờ Việt Nam (+07:00).

#### 3.9. Thiết kế tính điểm

- Cấu hình 1–10 cột, tổng trọng số 100%, mỗi cột có `max_score`.
- Công thức: `sum(score / max_score * 10 * weight / 100)`.
- Chỉ tính khi đủ cột; làm tròn 0,5 gần nhất (`ROUND_HALF_UP`).
- Khóa cấu hình sau khi có điểm.
- Ví dụ: 8/10, 9/10, 7/10 với trọng số 10/30/60 → 7,5.

#### 3.10. Thiết kế triển khai, cấu hình và CI/CD

- Sơ đồ Docker Compose: db, backend, frontend, gateway; port host 8080; MySQL host 3308.
- Biến môi trường: `MYSQL_*`, `JWT_SECRET`, `MIN/MAX_CREDITS`, `RECEIPT_*`.
- Healthcheck, thứ tự khởi động, volume.
- Pipeline: backend lint/test/migration/check → frontend build → integration compose/smoke → publish GHCR → deploy SSH (tùy chọn).
- Cấu hình timezone container và dữ liệu seed được kiểm tra tự động.

**Hình/bảng gợi ý**

- Hình 3.1: Kiến trúc tổng thể.
- Hình 3.2: Kiến trúc phân lớp Backend.
- Hình 3.3: ERD 17 bảng.
- Hình 3.4: Sơ đồ triển khai Docker.
- Hình 3.5–3.10: Wireframe các màn hình chính.
- Bảng 3.1: Từ điển dữ liệu 17 bảng (tóm tắt; đầy đủ ở Phụ lục C).
- Bảng 3.2: Danh sách endpoint.
- Bảng 3.3: Mã lỗi.
- Bảng 3.4: Ma trận quyền.
- Bảng 3.5: Kịch bản tranh chấp.

---

### CHƯƠNG 4 — TRIỂN KHAI VÀ CÁC VẤN ĐỀ KỸ THUẬT (10–12 trang)

#### 4.1. Môi trường và quy trình phát triển

- Công cụ: Python 3.12+ (image 3.15), Node 20, MySQL 8.4, Docker.
- Cấu trúc thư mục: `backend/app/{controller,service,repository,entity,dto}`, `frontend/src/{app,modules,shared}`, `contracts`, `db`, `gateway`, `tests`.
- Quy trình: cập nhật hợp đồng → migration → backend → frontend → test → UAT.
- Quy ước commit/nhánh (nếu nhóm có).

#### 4.2. Triển khai Backend theo phân hệ

- Auth: login, JWT, bcrypt, `/me`, logout.
- Catalog: subject CRUD, section CRUD, lookups, phân trang, lọc giảng viên.
- Registration: đăng ký/hủy, khóa dòng, atomic update, kiểm tra tín chỉ/lịch.
- Timetable: tuần, ngày cụ thể, lịch sinh viên/giảng viên.
- Academic records: điểm danh, cấu hình điểm, bảng điểm, Excel.
- Tuition/receipt: rate, invoice, payment idempotent, PDF.
- Nêu file chính và trách nhiệm từng file; không dán toàn bộ mã.
- Trích 4–6 đoạn mã quan trọng:
  - `increment_enrollment_if_available`.
  - `find_conflicts`.
  - `make_payment` idempotent.
  - `resolve_tuition_rate`.
  - `round_final_score`.
  - `configure_grade_components` locking.

#### 4.3. Triển khai Frontend theo phân hệ

- AuthContext, Axios interceptor, route guard.
- Catalog pages: public, student sections, admin catalog, roster.
- Registration: giỏ, localStorage, batch submit, TKB dự kiến.
- Timetable: grid tuần, chuyển tuần.
- Academic records: tabs, điểm danh, bảng điểm, tải Excel.
- Tuition: hóa đơn, thanh toán, PDF.
- Query keys/invalidate; xử lý 401/403; debounce.
- Trích đoạn mã tiêu biểu (ngắn).

#### 4.4. CSDL, migration và seed

- Thứ tự migration: initial → academic records/tuition → effective dates → merge → drop installments.
- `alembic upgrade head`, `alembic check`.
- `db/schema.sql` + `db/seed/seed.sql`: 17 bảng, 1019 user, 1000 SV, 18 GV, 100 môn, 400 lớp, 30 phòng, 1 học kỳ.
- `scripts.seed` (tối giản) và `scripts.seed_test_data` (Feature 10).
- Seed chạy idempotent, tạo đủ lớp học phần ngay lần đầu và không có xung đột phòng/giảng viên.
- Quy trình nạp seed chuẩn và stamp head.

#### 4.5. Gateway, Nginx và bảo mật vận hành

- Cấu hình route, rate limit, header, error page.
- Healthcheck `/health`, `/health/backend`.
- Smoke test.
- Giới hạn body, timeout, không retry request ghi.

#### 4.6. Docker hóa và CI/CD

- Dockerfile backend/frontend/gateway; multi-stage frontend.
- Docker Compose dev/prod.
- GitHub Actions: mô tả từng job, điều kiện, secrets.
- Kết quả pipeline (nếu có ảnh chụp).

#### 4.7. Các giải pháp kỹ thuật nổi bật

Trình bày các quyết định đã áp dụng trong sản phẩm hoàn thiện:

- Đồng bộ múi giờ Việt Nam cho CSDL và các cột thời gian của ORM; kiểm tra bằng MySQL thật.
- Seed idempotent: lần chạy đầu tạo đủ tài khoản, môn, lớp; các lần sau không nhân bản dữ liệu.
- Kiểm tra xung đột phòng/giảng viên trên toàn bộ lịch seed; dữ liệu mẫu không có xung đột.
- Đồng bộ hợp đồng OpenAPI với TypeScript và kiểm tra tự động khi thay đổi API.
- Kiểm thử MySQL thật cho các hành vi phụ thuộc CSDL (timezone, khóa dòng, seed).

#### 4.8. Kết quả triển khai

- Ảnh chụp màn hình các vai trò.
- Số liệu: 44 thao tác API, 17 bảng, 3 vai trò, 96 ca UAT API.
- Đường dẫn chạy: `http://localhost:8080`, Swagger `/api/docs`.

**Hình/bảng gợi ý**

- Hình 4.1: Cấu trúc thư mục.
- Hình 4.2: Luồng đăng ký lớp.
- Hình 4.3: Giao diện đăng ký lớp.
- Hình 4.4: Giao diện bảng điểm.
- Hình 4.5: Biên lai PDF.
- Bảng 4.1: File/module chính.
- Bảng 4.2: Kết quả migration.
- Bảng 4.3: Vấn đề và cách xử lý.

---

### CHƯƠNG 5 — KIỂM THỬ, ĐÁNH GIÁ VÀ HẠN CHẾ (8–10 trang)

#### 5.1. Chiến lược kiểm thử

- Kim tự tháp: unit → API/integration → UAT → performance/security.
- Môi trường: SQLite in-memory cho unit; MySQL 8.4 + Docker cho integration; UAT qua gateway.
- Dữ liệu test: seed chuẩn; seed Feature 10; tài khoản test.

#### 5.2. Kiểm thử đơn vị và API (pytest)

- 84 test; phạm vi: auth/RBAC, registration, concurrency, timetable, academic records, tuition, PDF.
- Kết quả: 84 test, 83 đạt, 1 bỏ qua do bộ dữ liệu Feature 10 không nằm trong seed UAT; 0 fail.
- Bảng nhóm test → số lượng → kết quả.
- Nêu các test quan trọng:
  - `test_concurrency_race_condition_under_high_load`.
  - `test_security_idor_prevent_cancelling_other_student_registration`.
  - `test_cancel_below_minimum_is_rejected`.
  - `test_final_score_rounds_to_nearest_half_point`.
  - `test_tuition_payment_idempotent`.
- Kiểm thử MySQL thật bổ sung cho các hành vi phụ thuộc CSDL (timezone, khóa dòng).

#### 5.3. Kiểm thử tích hợp MySQL và gateway

- `alembic upgrade head` + `alembic check` trên MySQL 8.4.
- Test `backend/tests/integration/test_admin_stack.py`: roster khớp MySQL, frontend proxy, Feature 10.
- Smoke test gateway: `/health`, `/health/backend`, `/`, `/api/auth/me`, login sai.
- Kết quả: alembic pass; integration và smoke test pass khi stack chạy.

#### 5.4. UAT

- 96 ca API + 16 ca giao diện (theo `docs/uat-report.md`).
- Bảng nhóm: Auth/RBAC, Public, Registration, Catalog, Timetable, Academic, Tuition.
- Kết quả: 96/96 API pass trên CSDL tạm; 16/16 UI pass theo báo cáo UAT.
- Nêu các ca biên: `CLASS_FULL`, `CREDIT_LIMIT_BELOW_MIN`, IDOR, `GRADE_COMPONENTS_LOCKED`, thanh toán lặp.
- Ghi chú: UAT report gốc ngày 2026-11-13, tuần 10; hiện tại tuần 15 — cần ghi rõ thời điểm.

#### 5.5. Kiểm thử hiệu năng

- K6 `tests/performance/registration-load.js`.
- `MODE=read`: login + `/sections` + `/registrations/me`.
- `MODE=cycle`: login + đăng ký + xác thực + hủy; yêu cầu `ALLOW_REGISTRATION_WRITES=true`.
- Profile: smoke/load/stress/soak; ngưỡng p95 < 2000 ms, lỗi < 1%.
- Bảng kết quả (nếu đã chạy) hoặc kế hoạch chạy; nêu cách đọc.

#### 5.6. Kiểm thử bảo mật

- IDOR, leo quyền, lộ `password_hash`, token hết hạn, SQL injection/path traversal (nếu có test).
- Rate limit login; header bảo mật; không lộ stack trace.
- Bảng ca kiểm thử bảo mật và kết quả.

#### 5.7. Đánh giá theo yêu cầu

- Bảng đối chiếu UC001–UC010: mức đáp ứng, bằng chứng (API/test/màn hình), ghi chú.
- Bảng NFR: hiệu năng, bảo mật, toàn vẹn, khả dụng, bảo trì, triển khai.
- Kết luận: đáp ứng đầy đủ các yêu cầu trong phạm vi; các hạn chế phạm vi được nêu ở mục 5.8.

#### 5.8. Hạn chế phạm vi

- Hệ thống chỉ vận hành trên một học kỳ `2026.1`; chưa hỗ trợ đa học kỳ.
- Thanh toán là mô phỏng, chưa tích hợp cổng thanh toán thật.
- Chưa có refresh token/denylist; đăng xuất xóa token phía client theo thiết kế JWT stateless.
- Bộ dữ liệu mẫu phục vụ đồ án, không phải dữ liệu chính thức của trường.

#### 5.9. Bài học kinh nghiệm

- Kiểm thử trên MySQL thật giúp phát hiện hành vi phụ thuộc CSDL.
- Seed cần có kiểm tra số lượng và tính idempotent.
- Hợp đồng API nên được kiểm tra tự động giữa OpenAPI và TypeScript.
- Cấu hình timezone, port và healthcheck được ghi trong tài liệu vận hành.
- Dọn dẹp task/script phát triển trước khi bàn giao.

**Hình/bảng gợi ý**

- Bảng 5.1: Nhóm test và kết quả.
- Bảng 5.2: UAT API theo nhóm.
- Bảng 5.3: Kết quả k6.
- Bảng 5.4: Đối chiếu UC.
- Bảng 5.5: Hạn chế phạm vi.

---

### CHƯƠNG 6 — KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN (2–3 trang)

#### 6.1. Kết quả đạt được

- Tóm tắt sản phẩm: 3 vai trò, 10 UC, học phí/biên lai, 17 bảng, 44 thao tác API, Docker/CI.
- Điểm mạnh: kiến trúc rõ, an toàn đồng thời, hợp đồng API, bộ test/UAT.
- Số liệu nổi bật: 84 test, 96 UAT API, 16 UI, p95 mục tiêu < 2 s.

#### 6.2. Hạn chế

- Một học kỳ duy nhất; thanh toán giả lập; chưa có refresh token/denylist; chưa có đa ngôn ngữ.
- Chưa kiểm thử tải quy mô lớn; chưa có giám sát tập trung.
- Dữ liệu mẫu phục vụ đồ án, không phải dữ liệu chính thức.

#### 6.3. Hướng phát triển

- Hoàn thiện kiểm thử tự động cho MySQL và seed; cập nhật tài liệu vận hành.
- Mở rộng đa học kỳ, đăng ký tín chỉ, thanh toán thật, thông báo, báo cáo.
- Tối ưu bundle, cache, giám sát, log, backup.

#### 6.4. Kết luận

- Khẳng định mục tiêu đạt được; giá trị thực tiễn; bài học nhóm.

---

## 3. Danh mục hình và bảng dự kiến

### 3.1. Hình

| Mã | Tên hình | Chương |
|---|---|---|
| H1.1 | Kiến trúc tổng quát hệ thống | 1 |
| H1.2 | Mô hình SPA và REST API | 1 |
| H2.1 | Use Case tổng quát | 2 |
| H2.2 | Activity đăng ký lớp | 2 |
| H2.3 | Sequence thanh toán | 2 |
| H2.4 | State hóa đơn | 2 |
| H3.1 | Kiến trúc phân lớp Backend | 3 |
| H3.2 | ERD 17 bảng | 3 |
| H3.3 | Sơ đồ triển khai Docker | 3 |
| H3.4–H3.10 | Wireframe các màn hình chính | 3 |
| H4.1 | Cấu trúc thư mục | 4 |
| H4.2 | Giao diện đăng ký lớp | 4 |
| H4.3 | Giao diện bảng điểm | 4 |
| H4.4 | Biên lai PDF | 4 |
| H5.1 | Kết quả pytest/UAT | 5 |
| H5.2 | Kết quả k6 (nếu có) | 5 |

### 3.2. Bảng

| Mã | Tên bảng | Chương |
|---|---|---|
| B1.1 | Công nghệ và phiên bản | 1 |
| B1.2 | So sánh lựa chọn công nghệ | 1 |
| B2.1 | UC001–UC010 | 2 |
| B2.2 | Yêu cầu chức năng | 2 |
| B2.3 | Yêu cầu phi chức năng | 2 |
| B2.4 | Quy tắc nghiệp vụ | 2 |
| B3.1 | Từ điển dữ liệu tóm tắt | 3 |
| B3.2 | Danh sách endpoint | 3 |
| B3.3 | Mã lỗi | 3 |
| B3.4 | Ma trận quyền | 3 |
| B3.5 | Kịch bản tranh chấp | 3 |
| B4.1 | File/module chính | 4 |
| B4.2 | Kết quả migration | 4 |
| B4.3 | Vấn đề và cách xử lý | 4 |
| B5.1 | Nhóm test và kết quả | 5 |
| B5.2 | UAT API theo nhóm | 5 |
| B5.3 | Kết quả k6 | 5 |
| B5.4 | Đối chiếu UC | 5 |
| B5.5 | Hạn chế phạm vi | 5 |

---

## 4. Số liệu và dẫn chứng cần đưa vào báo cáo

### 4.1. Số liệu dự án

- 17 bảng CSDL.
- 44 thao tác API trên 31 đường dẫn (theo `contracts/openapi.yaml`).
- 64 schema OpenAPI dùng chung.
- 3 vai trò: `ADMIN`, `LECTURER`, `STUDENT`.
- 10 use case UC001–UC010 + phân hệ học phí/biên lai.
- Dữ liệu seed: 1019 tài khoản, 1000 sinh viên, 18 giảng viên, 100 môn, 400 lớp, 30 phòng, 1 học kỳ.
- Học phí mẫu: 450.000 ₫/TCHP (chung), 500.000 ₫/TCHP (K66 Công nghệ dữ liệu).
- Bộ test: 84 pytest; 96 ca UAT API; 16 ca UAT giao diện.
- K6: profile smoke/load/stress/soak; p95 mục tiêu < 2000 ms.

### 4.2. Công nghệ và phiên bản

| Thành phần | Phiên bản/ghi chú |
|---|---|
| React | 19.1 |
| TypeScript | 5.8 |
| Vite | 6.4 (package.json `^6.3.5`) |
| Ant Design | 5.29 (package.json `^5.26`) |
| React Router | 7.6 |
| TanStack Query | 5.83 |
| Axios | 1.10 |
| FastAPI | 0.162+ |
| SQLAlchemy | 2.1 |
| Alembic | 1.20 |
| Pydantic | 2.14 |
| MySQL | 8.4 |
| Nginx gateway | 1.31-alpine |
| Python image | 3.15-slim |
| ReportLab | 5.1 |
| openpyxl | 3.1 |

> Khi viết báo cáo, đối chiếu lại `frontend/package.json`, `frontend/package-lock.json`, `backend/requirements.txt` và `docker-compose.yml` để ghi đúng phiên bản tại thời điểm nộp.

### 4.3. Bằng chứng kiểm thử

- `pytest backend/tests`: 84 test, 83 pass, 1 skip, 0 fail (môi trường UAT đầy đủ).
- `alembic upgrade head` + `alembic check`: pass trên MySQL 8.4.
- `tests/uat/uat_api.py`: 96/96 PASS trên CSDL tạm.
- `npm run build`: pass; cảnh báo chunk > 500 kB.
- `ruff check` + `ruff format --check`: pass.

**Lưu ý:** Cập nhật số liệu test theo lần chạy cuối cùng trước khi nộp; ghi rõ môi trường và ngày chạy.

---

## 5. Phân công viết và tiến độ đề xuất

### 5.1. Phân công theo thành viên

| Thành viên | Phụ trách chính | Hỗ trợ |
|---|---|---|
| [Tên 1] | Chương 1, 2; mục 2.1–2.5 | Soát tài liệu, hình |
| [Tên 2] | Chương 3 (CSDL, API, bảo mật) | Vẽ ERD, bảng |
| [Tên 3] | Chương 4 (Backend, migration, Docker) | Trích mã, ảnh |
| [Tên 4] | Chương 4 (Frontend, UI) + hình | Ảnh chụp màn hình |
| [Tên 5] | Chương 5 (test, UAT, k6) | Chạy lại test, bảng |
| Cả nhóm | Chương 6, mở đầu, phụ lục, rà soát | Phản biện chéo |

### 5.2. Tiến độ 3 tuần (gợi ý)

| Tuần | Việc cần hoàn thành |
|---|---|
| Tuần 1 | Chốt đề cương; hoàn thiện Chương 1–2; vẽ Use Case; chuẩn hóa tài liệu |
| Tuần 2 | Hoàn thiện Chương 3–4; chụp màn hình; trích mã; cập nhật ERD/API |
| Tuần 3 | Chương 5–6; chạy lại test/UAT; rà soát lỗi; format; in/nộp |

### 5.3. Quy ước trình bày

- Times New Roman 13, line spacing 1.5, lề theo quy định của đơn vị.
- Tiêu đề chương/mục đánh số; hình/bảng đánh số theo chương.
- Code snippet dùng font monospace, không dán quá 20–30 dòng/lần.
- Trích dẫn nguồn theo quy định (APA/IEEE tùy môn).
- Không đưa mật khẩu thật, token, `JWT_SECRET`, dữ liệu cá nhân thật.
- Dùng ảnh chụp màn hình có chú thích; che thông tin nhạy cảm nếu có.

---

## 6. Checklist trước khi nộp

### 6.1. Nội dung

- [ ] Đủ mục lục, danh mục hình, bảng, từ viết tắt.
- [ ] Mở đầu nêu rõ lý do, mục tiêu, phạm vi, phương pháp, đóng góp.
- [ ] Chương 2 có đủ UC001–UC010 và quy tắc nghiệp vụ.
- [ ] Chương 3 có ERD, kiến trúc, API, bảo mật, đồng thời.
- [ ] Chương 4 có mã/ảnh minh họa, migration, Docker, CI.
- [ ] Chương 5 có số liệu test/UAT/k6 và đối chiếu yêu cầu.
- [ ] Chương 6 kết luận, hạn chế, hướng phát triển.
- [ ] Tài liệu tham khảo đầy đủ, trích dẫn trong thân bài.
- [ ] Phụ lục có API, CSDL, test case, lệnh chạy, ảnh.

### 6.2. Kỹ thuật

- [ ] `npm --prefix frontend run build` pass.
- [ ] `python -m ruff check backend` + format pass.
- [ ] `pytest backend/tests` pass (hoặc ghi rõ skip).
- [ ] `alembic upgrade head` + `alembic check` pass trên MySQL.
- [ ] `tests/uat/uat_api.py` pass trên stack/CSDL sạch.
- [ ] Đã chạy lại toàn bộ kiểm thử trên môi trường sạch và ghi nhận kết quả.
- [ ] Đã xóa/không đưa `.env`, token, mật khẩu, dữ liệu nhạy cảm vào báo cáo.
- [ ] Đã dọn `.vscode/tasks.json` không còn task hard-code đường dẫn.

### 6.3. Hình thức

- [ ] Không lỗi chính tả, thống nhất thuật ngữ (Đăng ký lớp, lớp học phần, TCHP).
- [ ] Hình/bảng có số và chú thích, được nhắc trong văn bản.
- [ ] Code snippet có chú thích ngắn, không quá dài.
- [ ] Đánh số trang, mục lục khớp.
- [ ] Bìa đúng mẫu, đủ chữ ký/xác nhận.

---

## 7. Tài liệu tham khảo dự kiến

### 7.1. Tài liệu trong dự án

- `README.md`, `CLAUDE.md`, `AGENTS.md`.
- `docs/00-INDEX.md`.
- `docs/srs-and-rules.md`.
- `docs/api-and-database.md`.
- `docs/traceability-and-testing.md`.
- `docs/uat-report.md`, `docs/bug-log.md`.
- `docs/huong-dan-su-dung.md`.
- `contracts/openapi.yaml`, `contracts/api-types.ts`.
- `db/schema.sql`, `db/seed/seed.sql`.

### 7.2. Tài liệu công nghệ

- React documentation: <https://react.dev/>.
- TypeScript documentation: <https://www.typescriptlang.org/docs/>.
- Vite documentation: <https://vite.dev/guide/>.
- Ant Design documentation: <https://ant.design/components/overview/>.
- TanStack Query documentation: <https://tanstack.com/query/latest>.
- FastAPI documentation: <https://fastapi.tiangolo.com/>.
- SQLAlchemy documentation: <https://docs.sqlalchemy.org/>.
- Alembic documentation: <https://alembic.sqlalchemy.org/>.
- Pydantic documentation: <https://docs.pydantic.dev/>.
- MySQL 8.4 Reference Manual: <https://dev.mysql.com/doc/refman/8.4/en/>.
- Nginx documentation: <https://nginx.org/en/docs/>.
- Docker documentation: <https://docs.docker.com/>.
- GitHub Actions documentation: <https://docs.github.com/actions>.
- RFC 7519 — JSON Web Token (JWT).
- OWASP Authentication Cheat Sheet / Password Storage Cheat Sheet.

### 7.3. Học thuật (nếu cần)

- Tài liệu về kiểm thử phần mềm, kiến trúc phân lớp, thiết kế CSDL quan hệ.
- Giáo trình môn học IT3180 và quy định báo cáo của đơn vị.

---

## 8. Ghi chú khi viết báo cáo

1. **Không biến đề cương thành văn bản sao chép**: mỗi mục cần có nội dung thực tế, số liệu, hình ảnh từ sản phẩm.
2. **Phân biệt rõ “đã làm” và “hướng phát triển”**: không đưa tính năng ngoài phạm vi vào phần kết quả.
3. **Nhất quán với sản phẩm hoàn thiện**: báo cáo trình bày hệ thống đã hoàn thiện; không đưa danh sách lỗi nội bộ vào báo cáo. Các hạn chế phạm vi được trình bày trung tính ở Chương 5–6.
4. **Số liệu phải tái lập được**: ghi ngày chạy, môi trường, phiên bản CSDL, lệnh chạy.
5. **Không đưa bí mật**: không chụp `.env`, không dán `JWT_SECRET`, mật khẩu thật, token.
6. **Thống nhất thuật ngữ**: dùng **“Đăng ký lớp”**, **“lớp học phần”**, **“TCHP”**, **“biên lai điện tử”** như tài liệu dự án.
7. **Liên kết chéo**: mỗi chương nên có câu dẫn sang chương sau; mỗi hình/bảng phải được nhắc trong văn bản.
8. **Phụ lục không thay thế nội dung chính**: các bảng API/CSDL chi tiết có thể để phụ lục, nhưng kết luận và phân tích phải nằm trong thân bài.
