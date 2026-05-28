# 06 — Viết content SEO hàng loạt (`/content-write`)

Đây là nghiệp vụ trung tâm: từ một Google Sheet liệt kê từ khoá, Claude viết hàng loạt bài SEO và tạo Google Docs cho từng bài.

## Điều kiện

- Đã kết nối Google ([`03`](03-ket-noi-google.md)).
- Sheet đúng định dạng A–G, cột B có từ khoá ([`05`](05-chuan-bi-google-sheet.md)).
- (Tuỳ chọn) `DATA_FOR_SEO_API_KEY` trong `.env` nếu muốn tự chèn ảnh. Thiếu cũng được — bài vẫn viết, chỉ không có ảnh.

## Chạy

```
/content-write https://docs.google.com/spreadsheets/d/.../edit
```
Hoặc nói bằng lời:
```
Viết content SEO cho các từ khoá chưa có bài trong sheet này: <URL>
```

## Claude làm gì, từng bước

1. **Đọc sheet**, tìm các dòng cột D (Docs URL) còn trống → đó là từ khoá cần viết.
2. Hiển thị danh sách tìm được để bạn xác nhận.
3. Với **mỗi** từ khoá (chạy song song nhiều bài cùng lúc):
   - Viết bài tiếng Việt **1500–2500 từ**, lưu ra `output/content/<ten-tu-khoa>.md`.
   - Tìm 3 ảnh minh hoạ theo từ khoá (nếu có DataForSEO).
   - Tạo **Google Doc** từ bài viết (định dạng tiêu đề H1/H2/H3, chèn ảnh, share công khai để WordPress đọc được sau này).
   - Ghi trở lại sheet: cột C = tiêu đề, cột D = link Doc, cột E = `Done`.
4. **Báo cáo** dạng bảng: từ khoá | tiêu đề | số từ | link Doc.

## Bài viết được cấu trúc thế nào

Mỗi bài tuân theo chuẩn SEO:
- 1 tiêu đề **H1** chứa từ khoá tự nhiên.
- 6–8 mục **H2** phủ chủ đề đầy đủ, có **H3** khi cần.
- Lời khuyên thực tế, ví dụ cụ thể, số liệu.
- Một mục **FAQ** với 3–5 câu hỏi.
- Từ khoá rải tự nhiên xuyên suốt, không nhồi.

Tiếng Việt **có dấu đầy đủ** — đây là quy tắc cứng trong skill.

## Sau khi chạy xong

- Mở sheet: cột C, D, E đã đầy cho các dòng vừa viết.
- Click link cột D để đọc/sửa bài trong Google Docs trước khi đăng.
- Bài thô lưu thêm ở `output/content/` (folder này được `.gitignore` bỏ qua, không lên git).

## Mẹo dùng

- **Chạy thử ít trước**: để 2–3 từ khoá trong sheet, chạy thử, xem chất lượng, chỉnh hướng (xem dưới) rồi mới chạy cả danh sách dài.
- **Điều chỉnh giọng văn / độ dài / góc nhìn**: nói thêm khi ra lệnh, ví dụ *"viết giọng chuyên gia, hướng tới chủ doanh nghiệp nhỏ, mỗi bài ~1800 từ"*. Claude sẽ áp dụng cho cả loạt.
- **Bổ sung từ khoá sau**: thêm dòng mới vào sheet, chạy lại `/content-write` — chỉ phần mới được viết.
- **Viết lại một bài**: xoá link ở cột D của dòng đó rồi chạy lại — Claude coi như bài chưa có và viết mới.

## Nếu lỗi giữa chừng

Claude tự cập nhật sheet theo từng bài, nên nếu một bài lỗi, các bài khác vẫn xong. Chạy lại lệnh để xử lý nốt phần còn thiếu. Lỗi token Google → hook tự gia hạn, bạn chỉ cần chạy lại lệnh. Chi tiết [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md).

Tiếp theo: [`07-dang-bai-wordpress.md`](07-dang-bai-wordpress.md).
