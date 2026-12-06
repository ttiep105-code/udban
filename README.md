# 🛍️ Hệ Thống Quản Lý Bán Đồ Ăn Vặt

Ứng dụng desktop quản lý bán đồ ăn vặt viết bằng **Python**, sử dụng giao diện đồ họa **PySide6** và cơ sở dữ liệu **MySQL** (tương thích XAMPP). Hệ thống hỗ trợ phân quyền **Quản trị viên (`admin`)** và **Khách hàng (`user`)** theo mô hình MVC.

---

## ✨ Tính năng chính

### 🔐 Đăng nhập & Phân quyền
- Đăng nhập và đăng ký tài khoản mới (`LoginWindow` trong `views/login_view.py`).
- Mã hóa mật khẩu bằng **SHA-256** (`controllers/user_controller.py`).
- Tự động tạo hồ sơ khách hàng (`customers`) liên kết với tài khoản khi đăng ký mới.
- Điều hướng giao diện theo vai trò (`AppController` trong `gui_app.py`):
  - `admin`: Mở giao diện quản lý (`MainWindow`).
  - `user`: Mở giao diện cửa hàng mua sắm (`StoreWindow`).

### 🛠️ Giao diện Quản trị (`admin` - `gui_app.py`)
- **📦 Sản phẩm**: Thêm, sửa, xóa, lọc theo danh mục; quản lý giá nhập, giá bán, hạn sử dụng, combo và hình ảnh sản phẩm.
- **🏪 Kho hàng**: Theo dõi số lượng tồn kho, ngày nhập, hạn sử dụng và cảnh báo tồn kho/hết hạn.
- **👥 Khách hàng**: Quản lý thông tin khách hàng, điểm tích lũy và tổng chi tiêu.
- **🧾 Hóa đơn**: Quản lý và theo dõi các hóa đơn bán hàng.
- **✅ Duyệt Đơn**: Xử lý và duyệt đơn hàng từ khách hàng.
- **📁 Danh mục**: Quản lý các danh mục sản phẩm.
- **📊 Báo cáo**: Thống kê doanh thu (theo ngày, tháng, khoảng thời gian), sản phẩm bán chạy và báo cáo lợi nhuận (doanh thu, chi phí, tỷ suất lợi nhuận).

### 🛒 Giao diện Cửa hàng (`user` - `views/store_window.py`)
- **🛍️ Trang chủ**: Xem danh sách sản phẩm, lọc theo danh mục và đặt mua hàng.
- **🎁 Tích điểm & Đổi điểm**: Tích 1 điểm cho mỗi 10.000đ thanh toán; quy đổi điểm khi mua hàng (1 điểm = 1.000đ).
- **📜 Lịch Sử Đơn Hàng**: Theo dõi các đơn hàng đã đặt.
- **👤 Thông Tin Cá Nhân**: Xem thông tin tài khoản và điểm tích lũy.

---

## 🏗️ Cấu trúc thư mục

```text
udban-main/
├── main.py                  # Điểm khởi chạy chính của ứng dụng
├── gui_app.py               # Giao diện quản trị (MainWindow) và điều hướng (AppController)
├── init_mysql_db.py         # Script tạo database 'store_db' và các bảng trong MySQL
├── init_sample_data.py      # Script khởi tạo dữ liệu mẫu và tài khoản mặc định
├── controllers/             # Xử lý nghiệp vụ (Product, Inventory, Customer, Sale, Report, Category, User)
├── models/                  # Định nghĩa dữ liệu & truy vấn MySQL (Repository)
├── views/                   # Giao diện đăng nhập (login_view.py) & cửa hàng (store_window.py)
├── utils/
│   ├── mysql_db.py          # Quản lý kết nối MySQL (mặc định XAMPP: 127.0.0.1, user root)
│   ├── database.py          # Tiện ích quản lý thư mục/JSON (legacy)
│   └── constants.py         # Các hằng số cấu hình
└── resource/
    └── css/                 # File CSS giao diện (admin.css, store.css)
```

---

## ⚙️ Yêu cầu hệ thống & Cài đặt

1. **Python 3.8+**
2. **MySQL Server** (khuyến nghị dùng **XAMPP** với MySQL chạy ở `127.0.0.1`, user `root`, mật khẩu rỗng).
3. Cài đặt các thư viện cần thiết:

```bash
pip install PySide6 mysql-connector-python
```

---

## 🚀 Hướng dẫn chạy ứng dụng

### Bước 1: Khởi động MySQL
Mở **XAMPP Control Panel** và bấm **Start** cho dịch vụ **MySQL**.

### Bước 2: Khởi tạo Database & Dữ liệu mẫu
Chạy lệnh sau để tạo database `store_db`, các bảng và thêm dữ liệu mẫu (sản phẩm, danh mục, kho, khách hàng, nhân viên, hóa đơn mẫu):

```bash
python init_sample_data.py
```

> **Lưu ý:** `init_mysql_db.py` sẽ xóa và tạo lại database `store_db` nếu đã tồn tại (`DROP DATABASE IF EXISTS store_db`). Nếu chỉ muốn tạo cấu trúc bảng mà không thêm dữ liệu mẫu, chạy `python init_mysql_db.py`.

### Bước 3: Chạy ứng dụng

```bash
python main.py
```

---

## 🔑 Tài khoản mặc định

Sau khi chạy `init_sample_data.py`, hệ thống tạo sẵn 2 tài khoản:

| Vai trò | Tên đăng nhập | Mật khẩu |
| :--- | :--- | :--- |
| Quản trị viên (`admin`) | `admin` | `admin` |
| Khách hàng (`user`) | `user` | `user` |
