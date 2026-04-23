import mysql.connector
from mysql.connector import Error

def init_database():
    try:
        # Kết nối tạm không chọn database để tạo store_db
        conn = mysql.connector.connect(
            host="127.0.0.1",
            user="root",
            password=""
        )
        cursor = conn.cursor()
        
        # 1. Tạo database nếu chưa có
        cursor.execute("DROP DATABASE IF EXISTS store_db")
        cursor.execute("CREATE DATABASE IF NOT EXISTS store_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute("USE store_db")

        # 1.5. Tạo bảng categories
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL
        )
        """)

        # 2. Tạo bảng products
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            category INT,
            buy_price DOUBLE DEFAULT 0,
            sell_price DOUBLE DEFAULT 0,
            expiry_date VARCHAR(50),
            is_combo BOOLEAN DEFAULT FALSE,
            combo_items TEXT,
            created_date VARCHAR(50)
        )
        """)

        # 3. Tạo bảng customers
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            phone VARCHAR(20),
            points INT DEFAULT 0,
            total_spent DOUBLE DEFAULT 0,
            created_date VARCHAR(50)
        )
        """)

        # 4. Tạo bảng employees
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(255) NOT NULL,
            phone VARCHAR(20),
            position VARCHAR(100),
            created_date VARCHAR(50)
        )
        """)

        # 5. Tạo bảng inventory
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id INT NOT NULL,
            quantity INT DEFAULT 0,
            entry_date VARCHAR(50),
            expiry_date VARCHAR(50)
        )
        """)

        # 6. Tạo bảng sales
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INT AUTO_INCREMENT PRIMARY KEY,
            sale_date VARCHAR(50),
            customer_id INT,
            employee_id INT,
            user_id INT,
            discount DOUBLE DEFAULT 0,
            points_used INT DEFAULT 0,
            total_amount DOUBLE DEFAULT 0,
            status VARCHAR(20) DEFAULT 'completed'
        )
        """)

        # 7. Tạo bảng sale_items
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sale_items (
            id INT AUTO_INCREMENT PRIMARY KEY,
            sale_id INT NOT NULL,
            product_id INT NOT NULL,
            quantity INT DEFAULT 0,
            price DOUBLE DEFAULT 0
        )
        """)

        # 8. Tạo bảng users
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            full_name VARCHAR(255) NOT NULL,
            role VARCHAR(50) DEFAULT 'admin',
            customer_id INT,
            created_date VARCHAR(50)
        )
        """)

        conn.commit()
        print("Đã tạo cấu trúc bảng thành công trong cơ sở dữ liệu 'store_db'!")

    except Error as e:
        print(f"Lỗi: {e}")
    finally:
        if 'cursor' in locals() and cursor is not None:
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    init_database()
