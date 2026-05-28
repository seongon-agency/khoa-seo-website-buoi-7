# 10 — Xử lý sự cố

Tra theo nhóm lỗi. Nếu không thấy, hỏi thẳng Claude: *"Tôi gặp lỗi sau: <dán lỗi>. Đoán nguyên nhân và hướng dẫn sửa."*

---

## Lỗi cài đặt

**`command not found: claude`** — PATH chưa cập nhật. Đóng hẳn terminal, mở lại. Vẫn lỗi: Windows chạy lại installer bằng quyền Admin; Mac chạy `source ~/.zshrc`.

**`python is not recognized` (Windows)** — lúc cài Python quên tick "Add Python to PATH". Gỡ Python, cài lại, **tick ô đó**.

**`git is not recognized` (Windows)** — thêm `C:\Program Files\Git\cmd` vào biến môi trường Path, đóng/mở lại PowerShell.

**Mac báo `python` not found** — Mac dùng `python3`. Chỗ nào tài liệu ghi `python`, bạn gõ `python3`.

**Login treo / hết hạn** — gõ `/login` trong Claude Code. Vẫn lỗi: xoá `~/.claude/credentials.json` (Mac) rồi `claude` lại.

---

## Lỗi kết nối Google

**"Access blocked" khi đăng nhập** — bạn chưa thêm email của mình vào **Test users** của OAuth consent screen. Vào Google Cloud Console → OAuth consent screen → Test users → Add → email đang dùng.

**`invalid_grant` / lỗi 401** — `GOOGLE_REFRESH_TOKEN` sai hoặc hết hạn. Chạy lại `/google-connect` (Step 4). Trong bộ này, hook tự gia hạn sẽ thử mở browser cho bạn đăng nhập lại — chỉ cần làm theo rồi chạy lại lệnh vừa lỗi.

**Lỗi 403 khi đọc Sheet/tạo Doc** — chưa Enable đủ API. Vào Cloud Console → APIs & Services → Library → Enable: Google Sheets API, Google Drive API, Google Docs API.

**Port 8080 bị chiếm (lúc OAuth)** — sửa `PORT` trong `.claude/skills/google-connect/scripts/sources/oauth_refresh.py` thành 8090, chạy lại.

**Browser không tự mở** — copy URL hiện trong terminal, dán thủ công vào trình duyệt.

Chi tiết Google: `.claude/skills/google-connect/references/troubleshooting.md`.

---

## Lỗi kết nối WordPress

**Không thấy mục Application Passwords** — website chưa bật HTTPS hoặc bị plugin bảo mật chặn. Bật SSL hoặc nhờ đội kỹ thuật.

**401 khi đăng** — sai `WP_USERNAME` hoặc `WP_APP_PASSWORD`. Tạo lại Application Password mới, cập nhật `.env`.

**403 / `rest_cannot_create`** — tài khoản thiếu quyền đăng bài. Dùng tài khoản Editor hoặc Admin.

**Ảnh trong bài bị mất** — script tải ảnh lên media WordPress; nếu thất bại nó bỏ ảnh để bài không vỡ. Kiểm tra quyền upload media của tài khoản.

---

## Lỗi khi chạy quy trình

**`.env` not found / thiếu biến** — chưa tạo `.env`. Copy từ mẫu: `Copy-Item .env.example .env` (Windows) / `cp .env.example .env` (Mac), rồi điền theo [`03`](03-ket-noi-google.md) và [`04`](04-ket-noi-wordpress.md).

**Tiếng Việt bị lỗi font / dấu hỏi** — luôn chạy script với tiền tố `PYTHONUTF8=1`. Claude tự làm điều này; nếu bạn gõ tay thì thêm vào.

**Sheet đọc ra rỗng** — kiểm tra tab tên đúng **`Content Pipeline`** và dữ liệu bắt đầu từ dòng 2 (dòng 1 là tiêu đề).

**Một số bài lỗi giữa chừng** — sheet được cập nhật theo từng bài, nên cứ chạy lại lệnh; chỉ phần còn thiếu được xử lý lại. Không tạo bản trùng.

**Bài viết tiếng Việt không có dấu** — báo Claude: *"viết lại có dấu tiếng Việt đầy đủ"*. Đây là quy tắc cứng, nếu sai là lỗi cần sửa.

---

## Claude Code chạy chậm / hết quota

- Chậm: `/model` đổi sang Sonnet, hoặc `/compact` để nén context, hoặc `/clear` bắt đầu mới.
- "Usage limit": đợi reset, nâng plan, hoặc tạm `/model` → Haiku. Gõ `/usage` xem quota.

---

## Vẫn không xong?

1. Hỏi Claude Code (nó đọc được cả folder này).
2. Đọc file references trong từng skill (`.claude/skills/<skill>/references/`).
3. Liên hệ trợ giảng SEONGON.
