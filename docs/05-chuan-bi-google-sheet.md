# 05 — Chuẩn bị Google Sheet

Toàn bộ quy trình chạy quanh **một Google Sheet**. Sheet là nơi bạn liệt kê từ khoá, và cũng là nơi Claude ghi kết quả (link Google Doc, link bài WordPress, trạng thái). Đây là "bảng điều khiển" của bạn.

## Định dạng bắt buộc: 7 cột A–G

Tab (tên sheet) phải đặt là **`Content Pipeline`**. Hàng đầu là tiêu đề, dữ liệu bắt đầu từ hàng 2.

| Cột | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| **Tiêu đề** | # | Keyword | Title | Google Docs URL | Content Status | WP Publish Status | WordPress URL |
| **Ai điền** | Bạn | **Bạn** | Claude | Claude | Claude | Claude | Claude |

Bạn **chỉ cần điền cột B (Keyword)**. Các cột còn lại Claude tự điền khi chạy.

Ví dụ ban đầu:

| # | Keyword | Title | Google Docs URL | Content Status | WP Publish Status | WordPress URL |
|---|---|---|---|---|---|---|
| 1 | dịch vụ seo tổng thể | | | | | |
| 2 | cách viết content chuẩn seo | | | | | |
| 3 | seo onpage là gì | | | | | |

Sau khi chạy `/content-write`, sheet thành:

| # | Keyword | Title | Google Docs URL | Content Status | ... |
|---|---|---|---|---|---|
| 1 | dịch vụ seo tổng thể | Dịch Vụ SEO Tổng Thể... | docs.google.com/... | Done | |

Sau khi chạy `/wp-publish`, hai cột cuối cũng đầy: `WP Publish Status = Published`, `WordPress URL = https://...`.

## Cách tạo sheet

1. Vào https://sheets.google.com → tạo sheet mới.
2. Đổi tên tab dưới cùng (mặc định "Sheet1") thành **`Content Pipeline`**.
3. Dòng 1 điền 7 tiêu đề như bảng trên (đúng thứ tự; tên tiêu đề không bắt buộc giống hệt nhưng nên giữ để dễ đọc).
4. Từ dòng 2, điền từ khoá vào cột B. Mỗi dòng một từ khoá.
5. Sheet này dùng cùng tài khoản Google bạn đã kết nối ở [`03-ket-noi-google.md`](03-ket-noi-google.md) (để Claude có quyền ghi).

## Lấy URL để đưa cho Claude

Copy URL trên thanh địa chỉ, dạng:
```
https://docs.google.com/spreadsheets/d/1AbC...XyZ/edit
```
Đây là URL bạn dán sau lệnh `/content-write` và `/wp-publish`.

## Cơ chế thông minh: chỉ làm việc còn thiếu

- `/content-write` chỉ viết những dòng **cột D (Docs URL) còn trống** — đã có bài thì bỏ qua.
- `/wp-publish` chỉ đăng những dòng **có Docs URL nhưng cột F còn trống** — đã đăng thì bỏ qua.

Nhờ vậy bạn có thể chạy lại nhiều lần an toàn: thêm từ khoá mới vào sheet → chạy lại → chỉ phần mới được xử lý. Không lo trùng lặp.

## Kiểm tra trước khi chạy

Hỏi Claude:
```
Đọc sheet này và cho tôi biết có bao nhiêu từ khoá chưa có bài: <dán URL>
```
Claude chạy: `python .claude/skills/lib/gsheets.py read "<URL>" --missing D`
Nếu nó liệt kê đúng danh sách từ khoá của bạn → sheet sẵn sàng.

Tiếp theo: [`06-quy-trinh-content-seo.md`](06-quy-trinh-content-seo.md).
