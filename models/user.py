"""Model cho Người dùng (User)"""

from datetime import datetime
from utils.mysql_db import db

class User:
    """Lớp đại diện cho một người dùng hệ thống"""

    def __init__(self, id, username, password, full_name, role="user", customer_id=None, created_date=None):
        self.id = id
        self.username = username
        self.password = password
        self.full_name = full_name
        self.role = role
        self.customer_id = customer_id
        self.created_date = created_date or datetime.now().isoformat()

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'username': self.username,
            'full_name': self.full_name,
            'role': self.role,
            'customer_id': self.customer_id,
            'created_date': self.created_date
        }

    @staticmethod
    def from_dict(data):
        """Tạo User từ dict"""
        return User(
            id=data['id'],
            username=data['username'],
            password=data.get('password', ''),
            full_name=data['full_name'],
            role=data.get('role', 'user'),
            customer_id=data.get('customer_id'),
            created_date=data.get('created_date')
        )

class UserRepository:
    """Quản lý lưu trữ người dùng qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả người dùng"""
        rows = db.fetch_all("SELECT * FROM users")
        if not rows: return []
        return [User.from_dict(row) for row in rows]

    @staticmethod
    def get_by_username(username):
        """Lấy người dùng theo username"""
        rows = db.fetch_all("SELECT * FROM users WHERE username = %s", (username,))
        if rows:
            return User.from_dict(rows[0])
        return None

    @staticmethod
    def get_by_id(user_id):
        """Lấy người dùng theo ID"""
        rows = db.fetch_all("SELECT * FROM users WHERE id = %s", (user_id,))
        if rows:
            return User.from_dict(rows[0])
        return None

    @staticmethod
    def add(user):
        """Thêm người dùng mới"""
        query = """
        INSERT INTO users (username, password, full_name, role, customer_id, created_date)
        VALUES (%s, %s, %s, %s, %s, %s)
        """
        params = (user.username, user.password, user.full_name, user.role, user.customer_id, user.created_date)
        db.execute_query(query, params)
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            user.id = res[0]['id']
        return user
