# 🎲 Discord Bot Tài Xỉu (Casino & Economy)

Một bot Discord giải trí đa người chơi với hệ thống kinh tế (Economy) và minigame Tài Xỉu / Chẵn Lẻ mang phong cách "Nhà Cái" chuyên nghiệp. Được xây dựng bằng Python (`discord.py`) và cơ sở dữ liệu SQLite.

## ✨ Tính Năng Nổi Bật

- **Hệ Thống Tiền Tệ (Economy):**
  - Quản lý ví tiền của người dùng thông qua cơ sở dữ liệu siêu nhẹ (SQLite).
  - Tặng ngay 10.000 VNĐ tiền khởi nghiệp cho người mới.
- **Tính Năng "Nhà Cái" (Đa người chơi):**
  - Mở sòng bài công khai với đếm ngược thời gian thực (60 giây).
  - Giao diện đặt cược chuyên nghiệp sử dụng **Buttons** và **Modals**.
  - Hỗ trợ đa dạng các cửa cược: `Tài`, `Xỉu`, `Chẵn`, `Lẻ`.
  - Tự động khóa bảng cược, tung xúc xắc và chia tiền cho toàn bộ người chiến thắng cùng lúc.
- **Tương Tác Hằng Ngày:**
  - Nhận lương hằng ngày (Daily) với số tiền ngẫu nhiên từ 10.000 - 100.000 VNĐ.
  - Tính năng chuyển khoản giữa các thành viên trong server.
- **Quản Trị Tiện Lợi:**
  - Lệnh thiết lập kênh chơi chuyên dụng (tránh spam lệnh ở các kênh chat chung).
  - Sử dụng 100% **Slash Commands** (`/`) hiện đại và dễ thao tác.
  - Bot tự động thay đổi trạng thái (Rich Presence) để tạo sự sinh động.

---

## 🛠️ Yêu Cầu Hệ Thống

- Python 3.8 trở lên
- Trình quản lý gói `pip`

## 🚀 Hướng Dẫn Cài Đặt

**Bước 1: Tải mã nguồn về máy**
Clone repository này hoặc tải trực tiếp bộ source code về một thư mục.

**Bước 2: Cài đặt các thư viện cần thiết**
Mở Terminal/Command Prompt tại thư mục dự án và chạy lệnh sau:
```bash
pip install -r requirements.txt
```

**Bước 3: Thiết lập biến môi trường**
1. Tạo một file tên là `.env` ở cùng thư mục với file `bot.py`.
2. Mở file `.env` và dán Token Discord Bot của bạn vào theo định dạng sau:
```env
BOT_TOKEN=thay_token_cua_ban_vao_day
```

**Bước 4: Khởi chạy Bot**
```bash
python bot.py
```
*Lưu ý: Ngay trong lần chạy đầu tiên, bot sẽ tự động tạo file `economy.db` để lưu trữ dữ liệu người chơi.*

---

## 📚 Danh Sách Lệnh (Slash Commands)

| Lệnh | Phân Quyền | Mô Tả |
| :--- | :--- | :--- |
| `/help` | Người dùng | Hiển thị bảng hướng dẫn sử dụng các lệnh của bot. |
| `/tx` | Người dùng | Mở sòng Tài Xỉu/Chẵn Lẻ đa người chơi (Tự động đóng sau 1 phút). |
| `/daily` | Người dùng | Điểm danh nhận tiền thưởng ngẫu nhiên (Cooldown 24h). |
| `/bal` | Người dùng | Kiểm tra số dư tài khoản hiện tại. |
| `/pay` | Người dùng | Chuyển tiền cho một người chơi khác trong server. |
| `/setchannel` | **Admin** | Thiết lập hoặc thay đổi kênh mặc định được phép gọi bot chơi game. |

---

## 👨‍💻 Tác giả
- Phát triển bởi: **Dương Thanh Tùng**
- Framework: `discord.py`
