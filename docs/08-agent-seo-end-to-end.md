# 08 — Agent SEO: cả quy trình trong một lệnh

Hai skill `/content-write` và `/wp-publish` là hai việc riêng. **`seo-agent`** là một "nhân viên ảo" gộp cả hai lại: nhận một Google Sheet, **viết hết bài còn thiếu rồi đăng hết bài chưa đăng**, cuối cùng trả một báo cáo.

## Khi nào dùng agent thay vì skill riêng

| Bạn muốn | Dùng |
|---|---|
| Chỉ viết, chưa đăng | `/content-write` |
| Chỉ đăng (bài đã viết) | `/wp-publish` |
| Làm trọn gói, một phát xong | **`seo-agent`** |

## Cách gọi

Đơn giản nhất — nói bằng lời, Claude tự nhận ra cần dùng agent:
```
Giao cho Agent SEO xử lý sheet này: https://docs.google.com/spreadsheets/d/.../edit
```
Các câu khác cũng kích hoạt agent: *"viết bài SEO và đăng luôn"*, *"chạy full quy trình content cho sheet này"*, *"publish toàn bộ sheet lên WordPress"*.

Hoặc chọn thủ công: gõ `/agents` → chọn `seo-agent`.

## Ba chế độ

Nói rõ trong lệnh nếu muốn giới hạn:
- **full** (mặc định) — viết bài thiếu + đăng bài chưa đăng.
- **write_only** — chỉ viết: *"chỉ viết bài, đừng đăng"*.
- **publish_only** — chỉ đăng: *"chỉ đăng các bài đã có Doc"*.

## Agent chạy thế nào

1. **Phase A — Viết**: với các dòng cột D trống → viết bài → tạo Google Doc → cập nhật C/D/E.
2. **Phase B — Đăng**: với các dòng có Doc nhưng cột F trống → đăng WordPress (draft) → cập nhật F/G.
3. Trả **báo cáo** gồm: input, kết quả Phase A, kết quả Phase B, lỗi (nếu có), gợi ý bước tiếp theo.

Bài đăng vẫn mặc định **draft** — agent không tự publish công khai.

## Một lưu ý kỹ thuật về tốc độ

Agent chạy nhanh nhất khi bạn gọi nó **trực tiếp ở phiên chính** (qua `/agents` hoặc nói thẳng) — khi đó nó viết/đăng nhiều bài **song song**.

Nếu agent được một agent khác gọi lồng nhau, nó sẽ chạy **tuần tự** từng dòng (giới hạn của Claude Code: agent con không gọi được agent con khác). Kết quả vẫn đúng, chỉ chậm hơn. Với người mới, cứ gọi thẳng `seo-agent` là tối ưu.

## Khi nào agent dừng và báo bạn

Agent dừng sớm và báo nếu:
- Sheet/Doc không mở được (sai URL hoặc thiếu quyền).
- Sheet sai định dạng cột A–G.
- Thiếu tài khoản trong `.env` (Google hoặc WordPress).
- Lỗi liên tiếp trên 3 dòng.
- Yêu cầu ngoài phạm vi (ví dụ audit kỹ thuật, nghiên cứu từ khoá) — agent này chỉ lo viết + đăng.

## Ví dụ một phiên hoàn chỉnh

```
Bạn:   Giao cho Agent SEO xử lý sheet này: <URL>. Viết hết bài thiếu rồi đăng nháp lên WordPress.

Agent: # SEO Agent Report
       ## Phase A — Content Writing
       - Bài viết mới: 5 (thành công 5, lỗi 0)
       ## Phase B — WordPress Publishing
       - Bài publish: 5 (thành công 5, lỗi 0)
       ## Next steps
       - Vào WordPress duyệt 5 bản nháp, bổ sung meta + ảnh đại diện, rồi publish.
```

Tiếp theo (nâng cao): [`09-tu-tao-skill-agent.md`](09-tu-tao-skill-agent.md).
