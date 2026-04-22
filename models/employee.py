"""Model cho nhân viên"""

from datetime import datetime
from utils.mysql_db import db


class Employee:
    """Lớp đại diện cho một nhân viên"""

    def __init__(self, id, name, phone, position, created_date=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.position = position  # Nhân viên bán, quản lý kho, etc.
        self.created_date = created_date or datetime.now().isoformat()

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'position': self.position,
            'created_date': self.created_date
        }

    @staticmethod
    def from_dict(data):
        """Tạo Employee từ dict"""
        return Employee(
            id=data['id'],
            name=data['name'],
            phone=data['phone'],
            position=data['position'],
            created_date=data.get('created_date')
        )


class EmployeeRepository:
    """Quản lý lưu trữ nhân viên qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả nhân viên"""
        rows = db.fetch_all("SELECT * FROM employees")
        if not rows: return []
        return [Employee.from_dict(row) for row in rows]

    @staticmethod
    def get_by_id(employee_id):
        """Lấy nhân viên theo ID"""
        rows = db.fetch_all("SELECT * FROM employees WHERE id = %s", (employee_id,))
        if rows:
            return Employee.from_dict(rows[0])
        return None

    @staticmethod
    def add(employee):
        """Thêm nhân viên mới"""
        query = """
        INSERT INTO employees (name, phone, position, created_date)
        VALUES (%s, %s, %s, %s)
        """
        params = (employee.name, employee.phone, employee.position, employee.created_date)
        db.execute_query(query, params)
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            employee.id = res[0]['id']
        return employee

    @staticmethod
    def update(employee):
        """Cập nhật nhân viên"""
        query = """
        UPDATE employees 
        SET name=%s, phone=%s, position=%s
        WHERE id=%s
        """
        params = (employee.name, employee.phone, employee.position, employee.id)
        db.execute_query(query, params)

    @staticmethod
    def delete(employee_id):
        """Xóa nhân viên"""
        db.execute_query("DELETE FROM employees WHERE id = %s", (employee_id,))
