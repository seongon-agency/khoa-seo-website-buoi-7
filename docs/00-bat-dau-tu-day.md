# 00 — Bắt đầu từ đây

Đọc file này nếu bạn **chưa từng dùng Claude Code**. 5 phút.

## Claude Code là gì

Claude Code là **trợ lý AI dạng dòng lệnh** của Anthropic (công ty làm ra Claude). Khác với chatbot bình thường (như chat trên web), Claude Code:

- **Đọc và sửa được file trên máy bạn** — file Word, Excel, code, ảnh...
- **Chạy được lệnh trên máy** — ví dụ gọi API, chạy script.
- **Kết nối hệ thống ngoài** — Google Sheets, WordPress, v.v.
- **Nhớ việc trong file** — không chỉ trong đoạn chat.

Nói cách khác: thay vì bạn copy-paste qua lại giữa ChatGPT và công cụ làm việc, Claude Code **tự làm luôn** trên máy bạn.

## Vì sao dùng nó cho SEO

Công việc SEO content có nhiều việc lặp lại: nghiên cứu từ khoá → viết bài → đưa vào Google Docs → đăng lên website → cập nhật bảng theo dõi. Mỗi bài làm tay mất hàng giờ.

Bộ công cụ này biến chuỗi đó thành **một câu lệnh**. Bạn liệt kê từ khoá vào một Google Sheet, Claude Code lo phần còn lại — viết hàng loạt, đăng hàng loạt, tự cập nhật trạng thái.

## Bạn KHÔNG cần biết lập trình

Bạn chỉ cần biết:
- Mở một cửa sổ terminal (PowerShell trên Windows, Terminal trên Mac) — như mở một ô chat.
- Gõ tiếng Việt bình thường để ra lệnh.
- Copy-paste vài lệnh cài đặt một lần đầu.

Mọi đoạn "code" trong tài liệu này bạn chỉ cần **copy và dán**, không cần hiểu.

## 3 khái niệm cần nắm

| Khái niệm | Là gì | Trong bộ này |
|---|---|---|
| **Skill** (kỹ năng) | Một quy trình đóng gói sẵn, gọi bằng dấu `/` | `/content-write`, `/wp-publish`, `/google-connect` |
| **Agent** (nhân viên ảo) | Một "nhân viên" biết tự phối hợp nhiều skill | `seo-agent` — viết bài rồi đăng, end-to-end |
| **`.env`** | File chứa tài khoản/mật khẩu để kết nối Google, WordPress | Bạn tạo từ `.env.example`, không bao giờ chia sẻ |

## Đi tiếp

1. [`01-cai-dat-claude-code.md`](01-cai-dat-claude-code.md) — cài đặt (làm 1 lần).
2. [`02-giao-dien-co-ban.md`](02-giao-dien-co-ban.md) — cách gõ lệnh.
3. Sau đó theo thứ tự 03 → 08 để chạy quy trình SEO thật.

Mẹo: trong lúc làm, **cứ hỏi thẳng Claude Code**. Ví dụ gõ: *"Tôi đang ở bước nào? Tiếp theo làm gì?"* — nó đọc được folder này nên trả lời đúng việc.
