"""Khởi tạo dữ liệu mẫu cho ứng dụng"""

import json
from datetime import datetime, timedelta
from utils.mysql_db import db
from init_mysql_db import init_database

def init_sample_data():
    """Khởi tạo dữ liệu mẫu vào MySQL"""
    
    print("Bắt đầu cấu hình lại Database để tránh lỗi cấu trúc...")
    init_database()
    
    # Kết nối lại db vì init_database có thể làm mới lại connection
    db.connect()

    print("Đang thêm dữ liệu sản phẩm...")
    # Dữ liệu mẫu sản phẩm
    products = [
        (1, "Trà sữa Đài Loan", "1", 12000, 25000, (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'), False, "[]", datetime.now().isoformat()),
        (2, "Bánh tráng nước mắm", "2", 8000, 15000, (datetime.now() + timedelta(days=60)).strftime('%Y-%m-%d'), False, "[]", datetime.now().isoformat()),
        (3, "Snack khoai tây", "4", 5000, 12000, (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d'), False, "[]", datetime.now().isoformat()),
        (4, "Topping boba", "5", 3000, 8000, (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'), False, "[]", datetime.now().isoformat()),
        (5, "Combo trà sữa + bánh tráng", "3", 20000, 38000, (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d'), True, "[1, 2]", datetime.now().isoformat())
    ]
    for p in products:
        db.execute_query("""
            INSERT INTO products (id, name, category, buy_price, sell_price, expiry_date, is_combo, combo_items, created_date)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, p)
    
    print("Đang thêm dữ liệu kho hàng...")
    # Dữ liệu mẫu kho
    inventory = [
        (1, 1, 50, datetime.now().strftime('%Y-%m-%d'), (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')),
        (2, 2, 100, datetime.now().strftime('%Y-%m-%d'), (datetime.now() + timedelta(days=60)).strftime('%Y-%m-%d')),
        (3, 3, 75, datetime.now().strftime('%Y-%m-%d'), (datetime.now() + timedelta(days=90)).strftime('%Y-%m-%d')),
        (4, 4, 200, datetime.now().strftime('%Y-%m-%d'), (datetime.now() + timedelta(days=45)).strftime('%Y-%m-%d'))
    ]
    for i in inventory:
        db.execute_query("""
            INSERT INTO inventory (id, product_id, quantity, entry_date, expiry_date)
            VALUES (%s, %s, %s, %s, %s)
        """, i)
    
    print("Đang thêm dữ liệu khách hàng...")
    # Dữ liệu mẫu khách hàng
    customers = [
        (1, "Nguyễn Văn A", "0912345678", 250, 250000, datetime.now().isoformat()),
        (2, "Trần Thị B", "0987654321", 100, 100000, datetime.now().isoformat())
    ]
    for c in customers:
        db.execute_query("""
            INSERT INTO customers (id, name, phone, points, total_spent, created_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, c)
    
    print("Đang thêm dữ liệu nhân viên...")
    # Dữ liệu mẫu nhân viên
    employees = [
        (1, "Lê Văn C", "0911111111", "Nhân viên bán", datetime.now().isoformat()),
        (2, "Phạm Thị D", "0922222222", "Quản lý kho", datetime.now().isoformat())
    ]
    for e in employees:
        db.execute_query("""
            INSERT INTO employees (id, name, phone, position, created_date)
            VALUES (%s, %s, %s, %s, %s)
        """, e)
    
    print("Đang thêm dữ liệu bán hàng...")
    # Dữ liệu mẫu bán hàng (cập nhật thêm user_id và status)
    sale = (1, (datetime.now() - timedelta(days=1)).isoformat(), 1, 1, 2, 0, 0, 65000, 'completed') # user_id = 2 là user mẫu
    db.execute_query("""
        INSERT INTO sales (id, sale_date, customer_id, employee_id, user_id, discount, points_used, total_amount, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """, sale)

    sale_items = [
        (1, 1, 1, 2, 25000),
        (2, 1, 2, 1, 15000)
    ]
    for si in sale_items:
        db.execute_query("""
            INSERT INTO sale_items (id, sale_id, product_id, quantity, price)
            VALUES (%s, %s, %s, %s, %s)
        """, si)
    
    # Khởi tạo mặc định 1 admin và 1 user
    print("Đang tạo người dùng mặc định (admin & user)...")
    admin_check = db.fetch_all("SELECT * FROM users WHERE username = 'admin'")
    if not admin_check:
        db.execute_query("""
            INSERT INTO users (id, username, password, full_name, role, created_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (1, "admin", "admin", "Quản trị viên", "admin", datetime.now().isoformat()))
        
    user_check = db.fetch_all("SELECT * FROM users WHERE username = 'user'")
    if not user_check:
        db.execute_query("""
            INSERT INTO users (id, username, password, full_name, role, created_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (2, "user", "user", "Khách hàng mẫu", "user", datetime.now().isoformat()))

    print("✓ Dữ liệu mẫu đã được khởi tạo và lưu vào MySQL thành công!")

if __name__ == "__main__":
    init_sample_data()
