# API Gateway (Nginx)

Điểm vào duy nhất của **Hệ thống Quản lý và Đăng ký Lớp**; client chỉ giao tiếp qua một địa chỉ mà không cần biết cấu trúc nội bộ của Backend và Frontend.

| Đường dẫn | Đi tới | Ghi chú |
|---|---|---|
| `/api/*` | Backend (FastAPI) | gồm `/api/docs`, `/api/openapi.json` |
| `/health` | chính Gateway | liveness |
| `/health/backend` | Backend `/health` | kiểm tra kết nối Gateway → Backend |
| `/*` | Frontend | cùng origin với API → **không cần CORS** khi đi qua Gateway |

## Gateway làm gì (và không làm gì)

**Làm:** định tuyến; giới hạn tốc độ theo IP (`/api/auth/login` chặt hơn); giới hạn kích thước body (`1 MB`); gắn `X-Request-Id` (chuyển tiếp xuống Backend và giữ nguyên trên mọi phản hồi kể cả `429`) cùng `X-Forwarded-*`; header bảo mật; nén gzip; timeout; **biến lỗi do Gateway sinh ra (`413`, `429`, `502`, `503`, `504`) thành JSON đúng cấu trúc `ErrorResponse`**; không retry request ghi (tránh đăng ký trùng); lỗi của Backend đi nguyên vẹn.

**Không làm:** xác thực JWT và phân quyền. Việc này thuộc tầng bảo mật ở Backend (kiểm tra trên mọi request, kể cả khi gọi trực tiếp vào Backend), nên Gateway không nhân đôi logic.

## Chạy và kiểm tra nhanh (PowerShell / Bash)

```powershell
# Khởi chạy toàn bộ stack (từ thư mục gốc repo)
docker compose up -d --build
docker compose cp db/schema.sql db:/tmp/schema.sql
docker compose cp db/seed/seed.sql db:/tmp/seed.sql
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 -e "source /tmp/schema.sql"'
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot --default-character-set=utf8mb4 qldt -e "source /tmp/seed.sql"'
docker compose exec -T backend alembic stamp head

# Kiểm tra nhanh qua Gateway (mặc định http://localhost:8080)
python gateway/smoke_test.py
```

Cấu hình qua biến môi trường (có mặc định trong `Dockerfile`): `BACKEND_URL`, `FRONTEND_URL`, `API_RATE` (`30r/s`), `LOGIN_RATE` (`30r/m`), `DNS_RESOLVER` (`127.0.0.11`, DNS nội bộ của Docker).

## Mã lỗi tầng Gateway

Gateway sử dụng chung cấu trúc `ErrorResponse` với Backend:
- `PAYLOAD_TOO_LARGE` (`413`): kích thước request vượt `1 MB`.
- `TOO_MANY_REQUESTS` (`429`, kèm header `Retry-After: 2`, `X-Request-Id` và security headers): vượt ngưỡng rate limit.
- `INTERNAL_ERROR` (`502`, `503`, `504`): upstream Backend chưa sẵn sàng hoặc quá thời gian phản hồi.

## Khi triển khai HTTPS thực tế

Gắn chứng chỉ TLS vào Gateway (`listen 443 ssl;`, `ssl_certificate*`), chuyển hướng `80` → `443`, bật `Strict-Transport-Security` và cân nhắc giới hạn truy cập `/api/docs` ở môi trường production.
