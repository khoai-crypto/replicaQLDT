# UAT end-to-end (API)

`uat_api.py` là bộ kiểm thử UAT tự động gồm **96 ca kiểm thử API** cho **Hệ thống Quản lý và Đăng ký Lớp** trên học kỳ mặc định **`2026.2`** (xác thực, phân quyền, danh mục môn/lớp, đăng ký lớp, thời khóa biểu, điểm danh, bảng điểm, học phí và biên lai PDF).

## Yêu cầu

- Hệ thống đang chạy và truy cập được API (mặc định `http://localhost:8080/api`).
- CSDL ở **trạng thái seed chuẩn (`db/seed/seed.sql`, 14 bảng)**. Script sẽ tạo/sửa/xóa môn và lớp, đăng ký/hủy lớp, điểm danh, nhập điểm, phát hành hóa đơn và thanh toán học phí, nên cần nạp lại `schema.sql` + `seed.sql` trước mỗi lần chạy.
- Môi trường Python có cài `httpx` (khuyến nghị dùng `backend/.venv`).

## Chạy trên Windows PowerShell

```powershell
$env:QLDT_UAT_BASE_URL="http://localhost:8080/api"
python tests/uat/uat_api.py
```

Biến môi trường hỗ trợ:

- `QLDT_UAT_BASE_URL` (hoặc `UAT_BASE`): URL gốc API (mặc định `http://localhost:8080/api`).
- `QLDT_UAT_RESULTS`: đường dẫn lưu file kết quả JSON (mặc định `tests/uat/uat_results.json`).

Script in kết quả từng ca, tổng hợp PASS/FAIL, ghi file JSON và thoát với mã `0` khi toàn bộ đạt.

## Khôi phục dữ liệu sạch trước/sau khi chạy

```powershell
docker compose up -d db
docker compose cp db/schema.sql db:/tmp/schema.sql
docker compose cp db/seed/seed.sql db:/tmp/seed.sql
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -e "source /tmp/schema.sql"'
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 qldt -e "source /tmp/seed.sql"'
docker compose exec -T backend alembic stamp head
```
