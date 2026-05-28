# 03 — Kết nối Google

Bộ này cần quyền đọc/ghi Google Sheets và tạo Google Docs. Bạn cấp quyền một lần bằng skill `/google-connect`.

## Cách nhanh nhất: để skill lo

Mở Claude Code trong folder này, gõ:
```
/google-connect
```
Skill sẽ dẫn bạn qua 7 bước, hỏi từng câu một. Bạn chỉ cần làm theo. Tổng thời gian lần đầu: **8–12 phút**.

Skill làm gì cho bạn:
1. Kiểm tra Python + thư viện.
2. Hướng dẫn tạo Google Cloud project + OAuth credentials (nếu chưa có).
3. Ghi `GOOGLE_CLIENT_ID` + `GOOGLE_CLIENT_SECRET` vào `.env`.
4. Mở browser cho bạn đăng nhập Google → tự lấy `GOOGLE_REFRESH_TOKEN`.
5. Cài hook tự gia hạn token (đã có sẵn trong bộ này).
6. Chạy kiểm tra kết nối (smoke test).
7. Báo cáo hoàn tất.

## Phần bạn phải tự làm: lấy CLIENT_ID & CLIENT_SECRET

Đây là phần hay vướng nhất. Làm trong Google Cloud Console (~5 phút):

1. Vào https://console.cloud.google.com/projectcreate → tạo project (đặt tên gì cũng được, ví dụ `claude-seo`).
2. Bật 3 API tại https://console.cloud.google.com/apis/library — tìm và Enable từng cái:
   - **Google Sheets API**
   - **Google Drive API**
   - **Google Docs API**
3. Tạo **OAuth consent screen**: chọn **External** → điền tên app + email → ở mục **Test users**, thêm chính email Google bạn sẽ dùng (bước này quan trọng, thiếu sẽ bị "Access blocked").
4. Tạo **OAuth Client ID**: APIs & Services → Credentials → Create Credentials → OAuth client ID → **Application type: Desktop app**.
5. Bấm **Download JSON**, mở ra, copy 2 giá trị:
   - `client_id` (kết thúc bằng `.apps.googleusercontent.com`)
   - `client_secret` (bắt đầu bằng `GOCSPX-`)

Khi skill hỏi, dán 2 giá trị này vào. Hướng dẫn chi tiết kèm mô tả từng màn hình nằm ở:
`.claude/skills/google-connect/references/google-cloud-setup.md`

## Kết quả

Sau khi xong, file `.env` ở gốc folder có 3 dòng:
```
GOOGLE_CLIENT_ID=...apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=GOCSPX-...
GOOGLE_REFRESH_TOKEN=1//...
```

Kiểm tra ngay bằng cách hỏi Claude:
```
Đọc giúp tôi Google Sheet này: <dán URL một sheet bất kỳ của bạn>
```
Nếu Claude đọc được nội dung → kết nối thành công.

## Token tự gia hạn

Token Google sống khoảng 6 tháng. Khi hết hạn, hook `google_token_refresh.py` (đã bật trong `.claude/settings.json`) tự mở browser cho bạn đăng nhập lại. Bạn không phải làm gì thủ công.

## Gặp lỗi?
- "Access blocked" → bạn chưa thêm email vào **Test users** (bước 3).
- "invalid_grant" / lỗi 401 → token hỏng, chạy lại `/google-connect`.
- Chi tiết: `.claude/skills/google-connect/references/troubleshooting.md` và [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md).

Tiếp theo: [`04-ket-noi-wordpress.md`](04-ket-noi-wordpress.md).
