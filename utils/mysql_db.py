import mysql.connector
from mysql.connector import Error

class MySQLDatabase:
    """Quản lý kết nối cơ sở dữ liệu MySQL (XAMPP)"""
    
    def __init__(self, host='127.0.0.1', user='root', password='', database='store_db'):
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None

    def connect(self):
        """Kết nối đến cơ sở dữ liệu"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            if self.connection.is_connected():
                print(f"Đã kết nối thành công tới database '{self.database}' trên XAMPP!")
                return self.connection
        except Error as e:
            print(f"Lỗi khi kết nối MySQL: {e}")
            return None

    def disconnect(self):
        """Đóng kết nối"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("Đã đóng kết nối MySQL.")

    def execute_query(self, query, params=None):
        """Thực thi câu lệnh (INSERT, UPDATE, DELETE)"""
        if not self.connection or not self.connection.is_connected():
            self.connect()
        
        cursor = self.connection.cursor()
        try:
            cursor.execute(query, params)
            self.connection.commit()
            return cursor.rowcount
        except Error as e:
            print(f"Lỗi truy vấn: {e}")
            self.connection.rollback()
            return None
        finally:
            cursor.close()

    def fetch_all(self, query, params=None):
        """Lấy tất cả dữ liệu (SELECT)"""
        if not self.connection or not self.connection.is_connected():
            self.connect()
            
        cursor = self.connection.cursor(dictionary=True)
        try:
            cursor.execute(query, params)
            return cursor.fetchall()
        except Error as e:
            print(f"Lỗi truy vấn: {e}")
            return None
        finally:
            cursor.close()

# Khởi tạo instance mặc định để sử dụng
db = MySQLDatabase()
