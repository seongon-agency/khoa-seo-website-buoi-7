# 02 — Giao diện cơ bản Claude Code

Sau khi gõ `claude` trong folder làm việc, bạn thấy một ô chat. Gõ tiếng Việt bình thường để ra lệnh. Dưới đây là vài ký tự đặc biệt bạn sẽ dùng nhiều.

## `/` — Gọi lệnh hoặc skill

Gõ `/` rồi tên kỹ năng. Bộ này có sẵn:

| Lệnh | Làm gì |
|---|---|
| `/google-connect` | Kết nối tài khoản Google (lần đầu) |
| `/content-write <sheet-url>` | Viết bài SEO hàng loạt từ Google Sheet |
| `/wp-publish <url>` | Đăng bài lên WordPress |
| `/create-skill` | Tự tạo một kỹ năng mới |
| `/create-agent` | Tự tạo một nhân viên ảo mới |

Lệnh hệ thống có sẵn của Claude Code (gõ cùng kiểu):
- `/login` — đăng nhập lại khi hết session.
- `/model` — đổi model (Opus / Sonnet / Haiku).
- `/clear` — xoá cuộc trò chuyện, bắt đầu mới.
- `/compact` — nén lại khi trò chuyện quá dài.
- `/usage` — xem đã dùng bao nhiêu.

## `@` — Đưa file vào prompt

Gõ `@` rồi tên file để Claude đọc file đó:
```
@danh-sach-tu-khoa.txt Đọc giúp tôi danh sách này
```
Claude tự gợi ý tên file trong folder hiện tại.

## `!` — Chạy lệnh terminal trực tiếp

Đặt `!` đầu dòng để chạy thẳng một lệnh, không qua Claude:
```
! python --version
```
Hữu ích khi cần một lệnh tương tác (ví dụ đăng nhập). Tài liệu này sẽ bảo bạn dùng `!` khi cần.

## Duyệt hành động (Approval)

Khi Claude muốn làm việc có rủi ro (chạy lệnh truy cập internet, sửa file lạ), nó **hỏi bạn duyệt**:
```
This command requires approval
1. Yes
2. Yes, and don't ask again for: python *
3. No
```
- **Yes** — đồng ý một lần.
- **Yes, and don't ask again** — đồng ý vĩnh viễn cho dạng lệnh đó (cẩn thận, đừng đồng ý vĩnh viễn cho lệnh nguy hiểm như xoá file).
- **No** — từ chối, Claude tìm cách khác.

Với bộ này, bạn có thể "don't ask again" cho `python *` — vì mọi script đều an toàn và đọc từ `.env` của bạn.

## Plan Mode — cho việc lớn

Bấm `Shift + Tab` (2 lần) hoặc gõ `/plan`. Claude sẽ **lập kế hoạch trước, cho bạn duyệt, rồi mới làm**. Dùng khi việc nhiều bước (ví dụ viết 20 bài cùng lúc) và bạn muốn xem trước nó định làm gì.

## Vài mẹo

- **Luôn đứng đúng folder.** Claude chỉ thấy file trong folder hiện tại và folder con. Mở terminal trong folder `khoa-seo-website-buoi-7` rồi mới gõ `claude`.
- **Trò chuyện dài thì `/compact`** để nén — đỡ tốn và trả lời tốt hơn.
- **Việc khó dùng Opus, việc lặp đơn giản dùng Sonnet** — đổi bằng `/model`.
- **Xoá prompt dài**: bấm `Esc` 2 lần.

Tiếp theo: [`03-ket-noi-google.md`](03-ket-noi-google.md).
