# 07 — Đăng bài lên WordPress (`/wp-publish`)

Sau khi đã có Google Docs (từ bước [`06`](06-quy-trinh-content-seo.md)), bước này đẩy chúng lên website WordPress.

## Điều kiện

- Đã kết nối WordPress ([`04`](04-ket-noi-wordpress.md)): `.env` có `WP_URL`, `WP_USERNAME`, `WP_APP_PASSWORD`.
- Sheet có các dòng đã điền cột D (Docs URL) nhưng cột F (WP status) còn trống.

## Hai cách chạy

### Cách 1 — Đăng hàng loạt từ Sheet
```
/wp-publish https://docs.google.com/spreadsheets/d/.../edit
```
Claude tìm các dòng có Docs URL nhưng chưa đăng → đăng tất cả (song song) → cập nhật sheet.

### Cách 2 — Đăng một bài lẻ từ link Google Doc
```
/wp-publish https://docs.google.com/document/d/.../edit
```
Dùng khi bạn chỉ muốn đăng một bài cụ thể.

Nói bằng lời cũng được: *"Đăng các bài đã viết trong sheet này lên WordPress: <URL>"*.

## Claude làm gì

1. Đọc sheet, lọc các dòng **có cột D, trống cột F** → danh sách bài cần đăng.
2. Với mỗi bài:
   - Xuất nội dung Google Doc ra HTML sạch.
   - Tải các ảnh trong bài lên thư viện media của WordPress.
   - Tạo bài viết WordPress ở chế độ **draft (nháp)**.
   - Ghi trở lại sheet: cột F = `Published`, cột G = link bài WordPress. (Lỗi thì cột F = `Failed`.)
3. Báo cáo: từ khoá | trạng thái | link WordPress.

## Quan trọng: bài đăng ở chế độ nháp

Mặc định `--status draft`. Bài **chưa hiển thị công khai**. Bạn vào WordPress Admin → Posts → Drafts để duyệt, chỉnh SEO (meta title, description, ảnh đại diện, category, internal link), rồi bấm **Publish** thủ công.

Đây là chủ đích — để con người kiểm soát chất lượng trước khi lên sóng. Muốn đăng công khai luôn, nói rõ:
```
Đăng các bài trong sheet này lên WordPress, publish công khai luôn: <URL>
```

## Việc nên làm sau khi đăng (con người)

Claude đăng được nội dung + ảnh, nhưng các yếu tố SEO sau bạn nên tự hoàn thiện trong WordPress:
- Meta title & meta description (qua Yoast/RankMath nếu có).
- Ảnh đại diện (featured image).
- Chuyên mục (category) & thẻ (tag).
- Liên kết nội bộ tới các bài liên quan.
- Đường dẫn (slug) gọn, chứa từ khoá.

## Lệnh tiện ích khác

- Xem bài gần đây: `python .claude/skills/tech-wp-publish/wp_publish.py list`
- Hoặc hỏi Claude: *"Liệt kê 10 bài WordPress mới nhất."*

## Nếu lỗi

- `Failed` ở cột F → mở báo cáo của Claude xem lý do (401 = sai tài khoản; 403 = thiếu quyền). Sửa `.env` hoặc quyền tài khoản rồi chạy lại — bài `Failed`/trống sẽ được thử lại.
- Chi tiết: [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md).

Tiếp theo: [`08-agent-seo-end-to-end.md`](08-agent-seo-end-to-end.md) — gộp cả viết và đăng vào một lệnh.
