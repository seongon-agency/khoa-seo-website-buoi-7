# 04 — Kết nối WordPress

Để Claude đăng bài lên website, bạn cần 3 thông tin trong file `.env`:
- `WP_URL` — địa chỉ website.
- `WP_USERNAME` — tài khoản WordPress của bạn.
- `WP_APP_PASSWORD` — **Application Password** (không phải mật khẩu đăng nhập).

## Application Password là gì

WordPress cho phép tạo một mật khẩu riêng để app/công cụ ngoài kết nối, mà không cần đưa mật khẩu đăng nhập thật. Đây là cách an toàn và chính thức. Bạn có thể thu hồi nó bất cứ lúc nào mà không ảnh hưởng tài khoản chính.

> Điều kiện: WordPress 5.6 trở lên và website chạy HTTPS. Hầu hết website hiện nay đều đạt.

## Các bước tạo

1. Đăng nhập WordPress Admin của bạn (`https://tenmien.com/wp-admin`).
2. Vào **Users → Profile** (Người dùng → Hồ sơ). Cuộn xuống mục **Application Passwords**.
3. Ở ô "New Application Password Name", gõ tên gợi nhớ, ví dụ `claude-code`.
4. Bấm **Add New Application Password**.
5. WordPress hiện một chuỗi dạng `xxxx xxxx xxxx xxxx xxxx xxxx`. **Copy ngay** — nó chỉ hiện một lần.

Không thấy mục Application Passwords? Xem phần "Gặp lỗi" bên dưới.

## Điền vào file `.env`

Nếu chưa có file `.env`, tạo từ bản mẫu:
- Windows PowerShell: `Copy-Item .env.example .env`
- Mac/Linux: `cp .env.example .env`

Mở `.env`, điền 3 dòng (xoá khoảng trắng trong app password hay giữ đều được, WordPress chấp nhận cả hai):
```
WP_URL=https://tenmien-cua-ban.com
WP_USERNAME=ten_dang_nhap_cua_ban
WP_APP_PASSWORD=xxxx xxxx xxxx xxxx xxxx xxxx
```

Lưu ý:
- `WP_URL` **không có dấu `/` ở cuối**.
- Tài khoản `WP_USERNAME` phải có quyền đăng bài (Author trở lên; Editor/Admin chắc chắn được).

## Kiểm tra kết nối

Hỏi Claude:
```
Liệt kê 5 bài viết gần nhất trên WordPress của tôi.
```
Claude sẽ chạy: `python .claude/skills/tech-wp-publish/wp_publish.py list`
Nếu ra danh sách bài → kết nối thành công.

## Bài đăng ở chế độ nháp (draft)

Mặc định mọi bài Claude đăng đều ở trạng thái **draft** — chưa hiện công khai. Bạn vào WordPress Admin duyệt rồi mới bấm Publish. Đây là chủ đích để bạn kiểm soát chất lượng. Muốn đăng công khai luôn, nói rõ với Claude ("đăng publish luôn") — nó sẽ dùng `--status publish`.

## Gặp lỗi?

- **Không thấy mục Application Passwords**: website chưa bật HTTPS, hoặc bị plugin bảo mật chặn. Bật SSL, hoặc nhờ admin hosting/đội kỹ thuật mở.
- **Lỗi 401 khi đăng**: sai username hoặc app password. Tạo lại app password mới.
- **Lỗi 403 / rest_cannot_create**: tài khoản không đủ quyền đăng bài. Dùng tài khoản Editor/Admin.
- Thêm: [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md).

Tiếp theo: [`05-chuan-bi-google-sheet.md`](05-chuan-bi-google-sheet.md).
