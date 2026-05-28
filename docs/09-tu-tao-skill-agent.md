# 09 — Tự mở rộng: tạo Skill & Agent mới

Bộ này có sẵn `/create-skill` và `/create-agent` — hai kỹ năng giúp bạn **đóng gói quy trình của riêng mình** thành skill/agent dùng lại được, mà không cần viết code tay. Phần này dành cho khi bạn đã quen quy trình SEO cơ bản và muốn tự động hoá thêm.

## Skill khác Agent thế nào

| | Skill | Agent |
|---|---|---|
| Là gì | Một quy trình đóng gói, gọi bằng `/ten` | Một "nhân viên ảo" tự phối hợp nhiều skill |
| Khi nào tạo | Một việc lặp đi lặp lại có các bước rõ ràng | Một vai trò cần tự quyết định và dùng nhiều công cụ |
| Ví dụ trong bộ | `content-write`, `wp-publish`, `google-connect` | `seo-agent` |

Quy tắc đơn giản: **một việc cụ thể → Skill. Một vai trò → Agent.**

## Tạo một Skill mới

```
/create-skill
```
Hoặc: *"Tạo cho tôi một skill làm <việc>."*

Ví dụ ý tưởng cho dân SEO:
- Skill tạo **meta title + meta description** hàng loạt từ sheet.
- Skill **kiểm tra internal link** giữa các bài đã đăng.
- Skill **lập lịch nội dung** từ một danh sách chủ đề.

`/create-skill` sẽ hỏi bạn về mục tiêu, phân loại skill, rồi sinh ra một folder skill chuẩn (có `SKILL.md`, template, ví dụ) trong `.claude/skills/`. Theo chuẩn của Anthropic: mô tả rõ ràng, tiết lộ thông tin theo lớp, đặt tên đúng quy ước.

## Tạo một Agent mới

```
/create-agent
```
Hoặc: *"Tạo cho tôi một agent đóng vai <vai trò>."*

Ví dụ:
- Agent **biên tập viên** — đọc bản nháp, góp ý chỉnh sửa theo checklist thương hiệu.
- Agent **báo cáo SEO** — tổng hợp số liệu định kỳ.

`/create-agent` phân loại agent (Reviewer / Specialist / Restricted-Doer), cảnh báo nếu agent có sẵn đã làm được việc đó, và sinh file agent chuẩn trong `.claude/agents/`.

## Mẹo cho người mới

- **Đừng tạo vội.** Làm tay quy trình vài lần trước. Khi thấy mình lặp đúng các bước đó nhiều lần → lúc đó đóng gói thành skill mới đáng.
- **Mô tả (description) là quan trọng nhất.** Đó là thứ giúp Claude biết khi nào tự gọi skill/agent của bạn. Viết rõ các cụm từ người dùng hay nói.
- **Học từ skill có sẵn.** Mở `.claude/skills/content-write/SKILL.md` đọc thử — đó là một skill thật, đang chạy, để bạn bắt chước cấu trúc.
- Khi bí, hỏi thẳng: *"Đọc skill content-write rồi tạo cho tôi một skill tương tự nhưng để <việc khác>."*

## Sau khi tạo

Skill/agent mới nằm trong `.claude/`. Nếu muốn chia sẻ cho đồng đội, commit lên git và push (xem cách trong README). Lưu ý: **không commit `.env`** — chỉ commit phần skill/agent.

Hết phần nâng cao. Gặp trục trặc → [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md).
