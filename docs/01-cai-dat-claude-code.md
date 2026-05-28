# 01 — Cài đặt Claude Code

Làm một lần. Chọn đúng hệ điều hành của bạn. Đừng skip bước nào.

Cần cài 4 thứ: **Claude Code**, **Git**, **Python**, (tuỳ chọn) **Bun**. Python là bắt buộc cho bộ này — các script viết bài / đăng bài chạy bằng Python.

---

## Windows

### 1. Tài khoản Claude
Vào https://claude.ai đăng ký (Google sign-in nhanh nhất). Dùng dài hạn cần **Claude Pro** ($20/tháng) hoặc **Max**.

### 2. Cài Git
Git giúp Claude Code theo dõi thay đổi file. Tải: https://git-scm.com/download/win → chạy installer → next next next.
Kiểm tra trong PowerShell (Start → gõ "powershell" → Enter):
```powershell
git --version
```

### 3. Cài Python — QUAN TRỌNG
Tải: https://www.python.org/downloads/windows/ → chạy installer.
**Tick ô "Add Python to PATH" ở màn hình đầu tiên.** Bỏ qua bước này là phải cài lại.
Kiểm tra:
```powershell
python --version
```
Cần Python 3.8 trở lên (bộ này test trên 3.12+).

### 4. Cài Claude Code
```powershell
irm https://claude.ai/install.ps1 | iex
```
Đóng PowerShell, mở lại, gõ `claude`. Lần đầu sẽ yêu cầu đăng nhập — mở browser, đăng nhập, copy mã quay lại terminal.

### 5. (Tuỳ chọn) Cài Bun
Chỉ cần nếu sau này bạn build web app. Bỏ qua được cho khoá này.
```powershell
powershell -c "irm bun.sh/install.ps1 | iex"
```

### Kiểm tra cuối
```powershell
git --version
python --version
claude --version
```
Cả 3 ra số version → xong.

---

## Mac

### 1. Tài khoản Claude
Như trên: https://claude.ai

### 2. Cài Homebrew (nếu chưa có)
Mở Terminal (Cmd + Space → "terminal"):
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### 3. Git & Python
Mac thường có sẵn. Kiểm tra:
```bash
git --version
python3 --version
```
Nếu Python cũ (< 3.10): `brew install python@3.12`

### 4. Cài Claude Code
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Đóng Terminal, mở lại, gõ `claude`, đăng nhập theo hướng dẫn.

### Kiểm tra cuối
```bash
git --version
python3 --version
claude --version
```

> Lưu ý Mac: nếu lệnh `python` báo not found, dùng `python3`. Trong các bài sau, chỗ nào ghi `python` thì Mac gõ `python3`.

---

## Tải bộ công cụ này về

Sau khi cài xong, ở terminal:
```
git clone https://github.com/seongon-agency/khoa-seo-website-buoi-7
cd khoa-seo-website-buoi-7
claude
```

Khi ô chat Claude Code hiện ra (có biểu tượng pixel art) → cài đặt xong. Tiếp tục [`02-giao-dien-co-ban.md`](02-giao-dien-co-ban.md).

## Cài không được?
Xem [`10-xu-ly-su-co.md`](10-xu-ly-su-co.md) mục "Lỗi cài đặt".
