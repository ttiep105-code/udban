"""Model cho bán hàng"""

from datetime import datetime
from utils.mysql_db import db


class SaleItem:
    """Lớp đại diện cho một mục trong hóa đơn bán hàng"""

    def __init__(self, product_id, quantity, price):
        self.product_id = product_id
        self.quantity = int(quantity)
        self.price = float(price)

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'product_id': self.product_id,
            'quantity': self.quantity,
            'price': self.price
        }

    @staticmethod
    def from_dict(data):
        """Tạo SaleItem từ dict"""
        return SaleItem(
            product_id=data['product_id'],
            quantity=data['quantity'],
            price=data['price']
        )


class Sale:
    """Lớp đại diện cho một hóa đơn bán hàng"""

    def __init__(self, id, sale_date, items, customer_id=None, employee_id=None, 
                 discount=0, points_used=0, total_amount=0, user_id=None, status='completed'):
        self.id = id
        self.sale_date = sale_date  # Ngày bán (YYYY-MM-DD HH:MM:SS)
        self.items = items  # Danh sách SaleItem
        self.customer_id = customer_id
        self.employee_id = employee_id
        self.user_id = user_id
        self.discount = float(discount)
        self.points_used = int(points_used)
        self.total_amount = float(total_amount)
        self.status = status

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'sale_date': self.sale_date,
            'items': [item.to_dict() if isinstance(item, SaleItem) else item for item in self.items],
            'customer_id': self.customer_id,
            'employee_id': self.employee_id,
            'user_id': self.user_id,
            'discount': self.discount,
            'points_used': self.points_used,
            'total_amount': self.total_amount,
            'status': self.status
        }

    @staticmethod
    def from_dict(data):
        """Tạo Sale từ dict"""
        items = [SaleItem.from_dict(item) for item in data['items']]
        return Sale(
            id=data['id'],
            sale_date=data['sale_date'],
            items=items,
            customer_id=data.get('customer_id'),
            employee_id=data.get('employee_id'),
            discount=data.get('discount', 0),
            points_used=data.get('points_used', 0),
            total_amount=data.get('total_amount', 0),
            user_id=data.get('user_id'),
            status=data.get('status', 'completed')
        )

    @staticmethod
    def from_dict_mysql(data):
        """Tạo Sale từ dòng dữ liệu MySQL"""
        sale_id = data['id']
        items_rows = db.fetch_all("SELECT * FROM sale_items WHERE sale_id = %s", (sale_id,))
        items = [SaleItem(row['product_id'], row['quantity'], row['price']) for row in items_rows] if items_rows else []
        return Sale(
            id=sale_id,
            sale_date=data['sale_date'],
            items=items,
            customer_id=data.get('customer_id'),
            employee_id=data.get('employee_id'),
            discount=data.get('discount', 0),
            points_used=data.get('points_used', 0),
            total_amount=data.get('total_amount', 0),
            user_id=data.get('user_id'),
            status=data.get('status', 'completed')
        )


class SaleRepository:
    """Quản lý lưu trữ bán hàng qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả hóa đơn"""
        rows = db.fetch_all("SELECT * FROM sales")
        if not rows: return []
        sales = []
        for row in rows:
            sale = Sale.from_dict_mysql(row)
            sales.append(sale)
        return sales

    @staticmethod
    def get_by_id(sale_id):
        """Lấy hóa đơn theo ID"""
        rows = db.fetch_all("SELECT * FROM sales WHERE id = %s", (sale_id,))
        if rows:
            return Sale.from_dict_mysql(rows[0])
        return None

    @staticmethod
    def add(sale):
        """Thêm hóa đơn mới"""
        query = """
        INSERT INTO sales (sale_date, customer_id, employee_id, user_id, discount, points_used, total_amount, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        params = (sale.sale_date, sale.customer_id, sale.employee_id, sale.user_id, sale.discount, sale.points_used, sale.total_amount, sale.status)
        db.execute_query(query, params)
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            sale.id = res[0]['id']

        # Thêm các sale items
        for item in sale.items:
            item_query = "INSERT INTO sale_items (sale_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)"
            item_params = (sale.id, item.product_id, item.quantity, item.price)
            db.execute_query(item_query, item_params)
            
        return sale

    @staticmethod
    def update_status(sale_id, status):
        """Cập nhật trạng thái đơn hàng"""
        query = "UPDATE sales SET status = %s WHERE id = %s"
        db.execute_query(query, (status, sale_id))

    @staticmethod
    def get_by_date_range(start_date, end_date):
        """Lấy hóa đơn trong khoảng thời gian"""
        query = "SELECT * FROM sales WHERE DATE(sale_date) >= %s AND DATE(sale_date) <= %s"
        rows = db.fetch_all(query, (start_date, end_date))
        if not rows: return []
        return [Sale.from_dict_mysql(row) for row in rows]

    @staticmethod
    def get_by_customer_id(customer_id):
        """Lấy hóa đơn của khách hàng"""
        rows = db.fetch_all("SELECT * FROM sales WHERE customer_id = %s", (customer_id,))
        if not rows: return []
        return [Sale.from_dict_mysql(row) for row in rows]

    @staticmethod
    def get_by_employee_id(employee_id):
        """Lấy hóa đơn của nhân viên"""
        rows = db.fetch_all("SELECT * FROM sales WHERE employee_id = %s", (employee_id,))
        if not rows: return []
        return [Sale.from_dict_mysql(row) for row in rows]

    @staticmethod
    def get_by_user_id(user_id):
        """Lấy hóa đơn theo user_id"""
        rows = db.fetch_all("SELECT * FROM sales WHERE user_id = %s", (user_id,))
        if not rows: return []
        return [Sale.from_dict_mysql(row) for row in rows]
