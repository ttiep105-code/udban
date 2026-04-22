"""Model cho khách hàng"""

from datetime import datetime
from utils.mysql_db import db


class Customer:
    """Lớp đại diện cho một khách hàng"""

    def __init__(self, id, name, phone, points=0, total_spent=0, created_date=None):
        self.id = id
        self.name = name
        self.phone = phone
        self.points = int(points)
        self.total_spent = float(total_spent)
        self.created_date = created_date or datetime.now().isoformat()

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'points': self.points,
            'total_spent': self.total_spent,
            'created_date': self.created_date
        }

    @staticmethod
    def from_dict(data):
        """Tạo Customer từ dict"""
        return Customer(
            id=data['id'],
            name=data['name'],
            phone=data['phone'],
            points=data.get('points', 0),
            total_spent=data.get('total_spent', 0),
            created_date=data.get('created_date')
        )


class CustomerRepository:
    """Quản lý lưu trữ khách hàng qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả khách hàng"""
        rows = db.fetch_all("SELECT * FROM customers")
        if not rows: return []
        return [Customer.from_dict(row) for row in rows]

    @staticmethod
    def get_by_id(customer_id):
        """Lấy khách hàng theo ID"""
        rows = db.fetch_all("SELECT * FROM customers WHERE id = %s", (customer_id,))
        if rows:
            return Customer.from_dict(rows[0])
        return None

    @staticmethod
    def get_by_phone(phone):
        """Lấy khách hàng theo SĐT"""
        rows = db.fetch_all("SELECT * FROM customers WHERE phone = %s", (phone,))
        if rows:
            return Customer.from_dict(rows[0])
        return None

    @staticmethod
    def add(customer):
        """Thêm khách hàng mới"""
        query = """
        INSERT INTO customers (name, phone, points, total_spent, created_date)
        VALUES (%s, %s, %s, %s, %s)
        """
        params = (customer.name, customer.phone, customer.points, customer.total_spent, customer.created_date)
        db.execute_query(query, params)
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            customer.id = res[0]['id']
        return customer

    @staticmethod
    def update(customer):
        """Cập nhật khách hàng"""
        query = """
        UPDATE customers 
        SET name=%s, phone=%s, points=%s, total_spent=%s
        WHERE id=%s
        """
        params = (customer.name, customer.phone, customer.points, customer.total_spent, customer.id)
        db.execute_query(query, params)

    @staticmethod
    def delete(customer_id):
        """Xóa khách hàng"""
        db.execute_query("DELETE FROM customers WHERE id = %s", (customer_id,))

    @staticmethod
    def add_points(customer_id, points):
        """Thêm điểm cho khách hàng"""
        customer = CustomerRepository.get_by_id(customer_id)
        if customer:
            customer.points += points
            CustomerRepository.update(customer)
            return customer
        return None

    @staticmethod
    def use_points(customer_id, points):
        """Sử dụng điểm của khách hàng"""
        customer = CustomerRepository.get_by_id(customer_id)
        if customer and customer.points >= points:
            customer.points -= points
            CustomerRepository.update(customer)
            return True
        return False
