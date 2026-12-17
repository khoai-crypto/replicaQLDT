# QLDT — Hệ thống Quản lý và Đăng ký Lớp

Dự án môn học **IT3180 (Nhóm 20)** xây dựng nền tảng web quản lý đào tạo, mở lớp, đăng ký lớp trực tuyến, theo dõi điểm danh – bảng điểm và thu học phí điện tử.

- **Giao diện (Frontend)**: React 19, TypeScript, Vite 6, Ant Design 5, TanStack Query 5
- **Máy chủ nghiệp vụ (Backend)**: Python, FastAPI, SQLAlchemy 2, Alembic, ReportLab, OpenPyXL
- **Cơ sở dữ liệu**: MySQL 8.4 (14 bảng chuẩn hóa, đồng bộ múi giờ Việt Nam `+07:00`)
- **Cổng định tuyến (API Gateway)**: Nginx reverse proxy (rate limiting, request ID, chuẩn hóa lỗi JSON)

---

## Chạy nhanh trên Windows (CMD)

Luồng này chạy **MySQL bằng Docker**, còn **Backend bằng Uvicorn** và **Frontend bằng Vite** trên máy local. Mở CMD tại thư mục gốc của dự án (`QLDT`).

### Lần đầu: cấu hình và tạo dữ liệu mẫu

Tạo `.env` từ file mẫu nếu chưa có, rồi mở để cập nhật `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` và `JWT_SECRET` (ít nhất 32 ký tự):

```cmd
if not exist .env copy .env.example .env
notepad .env
```

Khởi động MySQL:

```cmd
docker compose up -d db
```

Chỉ khi database mới/rỗng, tạo schema và nạp dữ liệu mẫu:

```cmd
docker compose cp db\schema.sql db:/tmp/schema.sql
docker compose cp db\seed\seed.sql db:/tmp/seed.sql
docker compose exec -T db sh -c "MYSQL_PWD=$MYSQL_ROOT_PASSWORD mysql -uroot --default-character-set=utf8mb4 -e 'source /tmp/schema.sql'"
docker compose exec -T db sh -c "MYSQL_PWD=$MYSQL_ROOT_PASSWORD mysql -uroot --default-character-set=utf8mb4 qldt -e 'source /tmp/seed.sql'"
```

> **Cẩn thận:** `schema.sql` xóa và tạo lại các bảng; `seed.sql` xóa dữ liệu trong các bảng trước khi nạp mẫu. Không chạy lại hai file này nếu muốn giữ dữ liệu. Không cần chạy `docker compose down` trước khi khởi động; `docker compose down` chỉ dừng container, còn `docker compose down -v` xóa cả volume database.

### Chạy Backend

Mở một cửa sổ CMD mới tại thư mục gốc dự án, rồi chạy:

```cmd
cd backend
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
set MYSQL_PORT=3308
.venv\Scripts\alembic stamp head
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Các lệnh tạo môi trường, cài thư viện và `alembic stamp head` chỉ cần thực hiện lần đầu sau khi nạp schema/seed. Giữ cửa sổ này mở khi sử dụng ứng dụng.

### Chạy Frontend

Mở thêm một cửa sổ CMD mới tại thư mục gốc dự án:

```cmd
cd frontend
npm install
npm run dev
```

`npm install` chỉ cần chạy lần đầu; lần sau chỉ cần `npm run dev`. Mở ứng dụng tại `http://localhost:5173`.

### Những lần chạy tiếp theo

- Tại thư mục gốc: `docker compose up -d db`.
- Trong CMD Backend: từ thư mục `backend`, chạy `set MYSQL_PORT=3308` rồi `.venv\Scripts\python -m uvicorn app.main:app --reload`.
- Trong CMD Frontend: từ thư mục `frontend`, chạy `npm run dev`.
- Không chạy lại schema, seed hoặc `alembic stamp head` nếu không chủ động khởi tạo lại database.

---

## Tính năng chính

Hệ thống vận hành mặc định trên học kỳ **`2026.2`** (`Học kỳ 2 năm học 2026-2027`, 20 tuần, lịch học 6 ngày Thứ 2 → Thứ 7, 10 tiết/ngày, hỗ trợ tuần liên tục và tuần chẵn/lẻ) cho 3 nhóm người dùng, kèm trang tra cứu học phần công khai tại `/courses`:

- **Sinh viên (`STUDENT`)**:
  - Tra cứu danh mục lớp theo mã/tên môn, đơn vị, giảng viên, thứ (`2..7`), kíp học (Sáng tiết `1..5`, Chiều tiết `6..10`) và chỗ trống.
  - **Đăng ký lớp** trực tiếp hoặc qua giỏ đăng ký kèm lưới *Thời khóa biểu dự kiến* phát hiện trùng lịch (kể cả tuần lẻ/tuần chẵn) và tính tổng tín chỉ dự kiến trực quan.
  - Hủy đăng ký lớp, theo dõi tiến độ tín chỉ (`12–24 TC`) và xem thời khóa biểu cá nhân theo tuần.
  - Xem chi tiết học phí theo tín chỉ học phí (TCHP), thanh toán trực tuyến một lần (chống trùng giao dịch bằng `idempotencyKey`) và tải biên lai điện tử PDF.
- **Giảng viên (`LECTURER`)**:
  - Xem lịch giảng dạy theo tuần và danh sách các lớp được phân công phụ trách.
  - Xem danh sách sinh viên lớp, điểm danh theo từng ngày học thực tế, nhập điểm thành phần và xuất báo cáo Excel (`.xlsx`) cho điểm danh và bảng điểm.
- **Quản trị viên (`ADMIN`)**:
  - Quản lý danh mục môn học, mở/cập nhật/xóa lớp học phần (hỗ trợ xóa cascade lớp đã mở và tự động tính lại học phí) và xếp lịch – phân công phòng học, giảng viên (tự động chặn xung đột lịch phòng / giảng viên).
  - Cấu hình công thức cột điểm (1–10 cột, tổng trọng số `100%`) và xem danh sách sinh viên từng lớp.
  - Quản lý đơn giá học phí theo Khóa/Ngành, phát hành hóa đơn hàng loạt và theo dõi báo cáo tổng hợp thu học phí. Ngành được chọn từ hồ sơ sinh viên; dữ liệu mẫu hiện có 7 ngành.

---

## Cấu trúc thư mục

```text
QLDT/
├── contracts/           # Hợp đồng API chuẩn (openapi.yaml, api-types.ts)
├── db/                  # Lược đồ MySQL 14 bảng (schema.sql) & dữ liệu mẫu (seed/seed.sql)
├── backend/             # FastAPI + SQLAlchemy 2 + Alembic migrations + Pytest
├── frontend/            # React 19 + TypeScript + Ant Design SPA
├── gateway/             # Nginx API Gateway & kịch bản smoke test
├── tests/               # Kiểm thử UAT tự động (tests/uat/) & đo tải K6 (tests/performance/)
└── docs/                # Tài liệu đặc tả, API/CSDL, hướng dẫn sử dụng, báo cáo UAT
```

---

## 1. Khởi chạy nhanh toàn bộ hệ thống (Docker Compose)

### Bước 1: Tạo file cấu hình môi trường `.env`

```powershell
Copy-Item .env.example .env
```

Mở file `.env` và cập nhật `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` cùng `JWT_SECRET` (chuỗi ngẫu nhiên tối thiểu **32 ký tự**).

### Bước 2: Dựng toàn bộ dịch vụ (`db`, `backend`, `frontend`, `gateway`)

```powershell
docker compose up --build -d
```

### Bước 3: Nạp lược đồ 14 bảng và bộ dữ liệu mẫu chuẩn

```powershell
docker compose cp db/schema.sql db:/tmp/schema.sql
docker compose cp db/seed/seed.sql db:/tmp/seed.sql
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -e "source /tmp/schema.sql"'
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 qldt -e "source /tmp/seed.sql"'
docker compose exec -T backend alembic stamp head
```

> **Bộ dữ liệu mẫu chuẩn (`db/seed/seed.sql`)**: mặc định học kỳ **`2026.2`** (`20` tuần), gồm 1 Admin, 18 giảng viên (`gv001..gv018`), 1.000 sinh viên (`sv20210001..sv20211000`), 100 môn học, **10 phòng học** tại các tòa `D9`, `B1`, `D4` (sức chứa `40..100`), **400 lớp học phần** xếp trên 6 ngày Thứ 2..Thứ 7 (`10` tiết/ngày, tuần liên tục và chẵn/lẻ, **0 xung đột phòng/giảng viên**) và bảng đơn giá học phí mẫu. Dữ liệu sinh viên mẫu có **7 ngành**: An toàn thông tin, Công nghệ dữ liệu, Điện tử viễn thông, Hệ thống thông tin, Khoa học máy tính, Kỹ thuật phần mềm, Mạng và truyền thông. Danh sách ngành dùng cho đơn giá được lấy động từ hồ sơ sinh viên. Sau khi nạp từ `schema.sql`, chỉ dùng `alembic stamp head` (không chạy chồng `alembic upgrade head`).

### Điểm truy cập

- **Ứng dụng Web (qua Gateway)**: `http://localhost:8080`
- **Tra cứu học phần công khai**: `http://localhost:8080/courses`
- **Tài liệu API (Swagger UI)**: `http://localhost:8080/api/docs`

---

## 2. Tài khoản đăng nhập mẫu

| Vai trò | Tên đăng nhập | Mật khẩu | Ghi chú |
|---|---|---|---|
| **Quản trị viên (`ADMIN`)** | `admin` | `admin` | Quản trị đào tạo, xếp lịch, cấu hình điểm & học phí |
| **Giảng viên (`LECTURER`)** | `gv001` .. `gv018` | `123456` | Mã giảng viên `GV001` .. `GV018` |
| **Sinh viên (`STUDENT`)** | `sv20210001` .. `sv20211000` | `123456` | Mã số sinh viên `20210001` .. `20211000` |

---

## 3. Kiểm thử & Đảm bảo chất lượng

```powershell
# 1. Kiểm tra lint, format & unit/API test cho Backend
python -m ruff check backend
python -m ruff format --check backend
$env:PYTHONPATH="backend"; python -m pytest backend/tests -q

# 2. Kiểm tra kiểu TypeScript & đóng gói Frontend
npm --prefix frontend run build

# 3. Chạy bộ 96 kịch bản UAT tự động trên hệ thống đang chạy (yêu cầu DB sạch từ seed.sql)
$env:QLDT_UAT_BASE_URL="http://localhost:8080/api"; python tests/uat/uat_api.py

# 4. Kiểm thử hiệu năng & chịu tải đăng ký lớp (tùy chọn với k6)
k6 run -e BASE_URL=http://localhost:8080 -e STUDENT_USERNAME=sv20210001 -e STUDENT_PASSWORD=123456 tests/performance/registration-load.js
```

---

## 4. Tài liệu dự án

- Danh mục toàn bộ tài liệu kỹ thuật & nghiệp vụ: [docs/00-INDEX.md](docs/00-INDEX.md)
- Hướng dẫn sử dụng chi tiết cho từng vai trò: [docs/huong-dan-su-dung.md](docs/huong-dan-su-dung.md)
- Đặc tả yêu cầu (UC001–UC010, Học phí) & quy tắc nghiệp vụ: [docs/srs-and-rules.md](docs/srs-and-rules.md)
- Quy ước API FE–BE, bảng mã lỗi & thiết kế CSDL 14 bảng: [docs/api-and-database.md](docs/api-and-database.md)
