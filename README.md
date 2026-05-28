# Khoá SEO Website — Buổi 7: Bộ công cụ Claude Code làm Content & Đăng bài

Tài liệu sau khoá. Đây là **một bộ công cụ chạy được**, không phải slide. Bạn clone về máy, kết nối tài khoản Google + WordPress, rồi giao cho Claude Code việc viết bài SEO hàng loạt và đăng lên website — tất cả từ một file Google Sheets.

> Dành cho người **chưa từng dùng Claude Code**. Mỗi bước đều có hướng dẫn riêng trong folder `docs/`. Cứ làm theo thứ tự, không cần biết lập trình.

---

## Bộ này làm được gì

Bạn đưa vào một Google Sheet liệt kê các từ khoá. Claude Code sẽ:

1. **Viết bài** — với mỗi từ khoá chưa có bài, viết một bài SEO tiếng Việt 1500–2500 từ, tạo Google Doc (có chèn ảnh), rồi ghi link Doc trở lại Sheet.
2. **Đăng bài** — lấy các Doc đã viết, đăng lên WordPress (mặc định ở chế độ nháp / draft), rồi ghi link bài + trạng thái trở lại Sheet.

Cả hai chạy song song nhiều bài cùng lúc. Bạn chỉ cần một câu lệnh.

```
Bạn:   /content-write https://docs.google.com/spreadsheets/d/.../edit
Claude: (viết 8 bài, tạo 8 Google Docs, cập nhật Sheet)

Bạn:   /wp-publish https://docs.google.com/spreadsheets/d/.../edit
Claude: (đăng 8 bài lên WordPress, cập nhật link + trạng thái)
```

Hoặc giao cả quy trình cho một "nhân viên ảo" duy nhất:

```
Bạn:   Giao cho Agent SEO xử lý sheet này: <URL Google Sheet>
Claude: (viết hết bài thiếu -> đăng hết bài chưa đăng -> báo cáo)
```

---

## Trong hộp có gì

```
khoa-seo-website-buoi-7/
├── README.md              ← bạn đang đọc
├── CLAUDE.md              ← bộ não: hướng dẫn Claude Code cách dùng folder này
├── .env.example           ← bản mẫu khai báo tài khoản (copy thành .env)
├── docs/                  ← 11 bài hướng dẫn, đọc theo số thứ tự
└── .claude/
    ├── settings.json      ← bật sẵn hook tự gia hạn token Google
    ├── agents/
    │   └── seo-agent.md       ← "nhân viên SEO ảo" chạy end-to-end
    ├── hooks/
    │   └── google_token_refresh.py   ← tự đăng nhập lại khi token Google hết hạn
    └── skills/
        ├── content-write/     ← /content-write — viết bài hàng loạt
        ├── tech-wp-publish/   ← /wp-publish   — đăng bài lên WordPress
        ├── google-connect/    ← /google-connect — kết nối tài khoản Google
        ├── create-skill/      ← /create-skill — tự đóng gói kỹ năng mới
        ├── create-agent/      ← /create-agent — tự tạo nhân viên ảo mới
        └── lib/               ← code dùng chung (Google Sheets, Google Docs)
```

`skill` = một kỹ năng đóng gói sẵn, gọi bằng dấu `/`. `agent` = một "nhân viên ảo" biết tự phối hợp nhiều kỹ năng. Chi tiết: `docs/09-tu-tao-skill-agent.md`.

---

## Bắt đầu nhanh (4 bước)

| Bước | Việc | Hướng dẫn |
|---|---|---|
| 1 | Cài Claude Code + Git + Python | [`docs/01-cai-dat-claude-code.md`](docs/01-cai-dat-claude-code.md) |
| 2 | Kết nối Google (Sheets + Docs) | [`docs/03-ket-noi-google.md`](docs/03-ket-noi-google.md) |
| 3 | Kết nối WordPress | [`docs/04-ket-noi-wordpress.md`](docs/04-ket-noi-wordpress.md) |
| 4 | Chuẩn bị Google Sheet & chạy | [`docs/05-chuan-bi-google-sheet.md`](docs/05-chuan-bi-google-sheet.md) |

Chưa rõ Claude Code là gì? Đọc [`docs/00-bat-dau-tu-day.md`](docs/00-bat-dau-tu-day.md) trước.

### Tải bộ này về máy

```
git clone https://github.com/seongon-agency/khoa-seo-website-buoi-7
cd khoa-seo-website-buoi-7
claude
```

Khi ô chat Claude Code hiện ra, gõ thử:

```
Đọc README và CLAUDE.md. Tóm tắt cho tôi bộ công cụ này làm được gì và tôi cần chuẩn bị gì.
```

Claude Code đọc được toàn bộ folder này, nên bạn có thể **hỏi nó bất cứ điều gì** trong lúc làm — nó chính là người hướng dẫn của bạn.

---

## Mục lục tài liệu

| File | Nội dung |
|---|---|
| [`docs/00-bat-dau-tu-day.md`](docs/00-bat-dau-tu-day.md) | Claude Code là gì, vì sao dùng nó để làm SEO |
| [`docs/01-cai-dat-claude-code.md`](docs/01-cai-dat-claude-code.md) | Cài đặt trên Windows & Mac |
| [`docs/02-giao-dien-co-ban.md`](docs/02-giao-dien-co-ban.md) | Cách gõ lệnh: `/`, `@`, `!`, plan mode, duyệt hành động |
| [`docs/03-ket-noi-google.md`](docs/03-ket-noi-google.md) | Kết nối Google bằng `/google-connect` |
| [`docs/04-ket-noi-wordpress.md`](docs/04-ket-noi-wordpress.md) | Tạo Application Password cho WordPress |
| [`docs/05-chuan-bi-google-sheet.md`](docs/05-chuan-bi-google-sheet.md) | Định dạng Sheet A–G, copy sheet mẫu |
| [`docs/06-quy-trinh-content-seo.md`](docs/06-quy-trinh-content-seo.md) | Viết bài hàng loạt với `/content-write` |
| [`docs/07-dang-bai-wordpress.md`](docs/07-dang-bai-wordpress.md) | Đăng bài với `/wp-publish` |
| [`docs/08-agent-seo-end-to-end.md`](docs/08-agent-seo-end-to-end.md) | Giao cả quy trình cho `seo-agent` |
| [`docs/09-tu-tao-skill-agent.md`](docs/09-tu-tao-skill-agent.md) | Tự mở rộng: `/create-skill`, `/create-agent` |
| [`docs/10-xu-ly-su-co.md`](docs/10-xu-ly-su-co.md) | Lỗi thường gặp & cách sửa |

---

## Cần chuẩn bị

- Tài khoản **Claude** (Pro hoặc Max) — để chạy Claude Code.
- Tài khoản **Google** (Gmail) — để đọc/ghi Sheets, tạo Docs.
- Một **website WordPress** bạn có quyền quản trị — để đăng bài.
- (Tuỳ chọn) Tài khoản **DataForSEO** — để tự tìm ảnh minh hoạ cho bài.

Mọi tài khoản khai trong file `.env` (xem `.env.example`). **Không bao giờ commit `.env` lên git** — nó đã được chặn sẵn trong `.gitignore`.

---

## An toàn dữ liệu

- File `.env` chứa mật khẩu/token — đã được `.gitignore` chặn, không lên git.
- Bài viết WordPress mặc định đăng ở chế độ **nháp (draft)**, không tự xuất bản công khai. Bạn duyệt rồi mới publish.
- Claude Code chỉ sửa các cột C–G trong Sheet, không đụng dữ liệu khác.

---

Bản quyền: SEONGON. Tài liệu khoá học nội bộ — Khoá SEO Website.
