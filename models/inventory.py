"""Model cho kho hàng"""

from datetime import datetime, timedelta
from utils.mysql_db import db
from utils.constants import LOW_STOCK_WARNING, EXPIRY_WARNING_DAYS


class InventoryItem:
    """Lớp đại diện cho một mục kho"""

    def __init__(self, id, product_id, quantity, entry_date, expiry_date=None):
        self.id = id
        self.product_id = product_id
        self.quantity = int(quantity)
        self.entry_date = entry_date  # Ngày nhập (YYYY-MM-DD)
        self.expiry_date = expiry_date  # Ngày hết hạn (YYYY-MM-DD)

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'entry_date': self.entry_date,
            'expiry_date': self.expiry_date
        }

    @staticmethod
    def from_dict(data):
        """Tạo InventoryItem từ dict"""
        return InventoryItem(
            id=data['id'],
            product_id=data['product_id'],
            quantity=data['quantity'],
            entry_date=data['entry_date'],
            expiry_date=data.get('expiry_date')
        )


class InventoryRepository:
    """Quản lý lưu trữ kho qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả mục kho"""
        rows = db.fetch_all("SELECT * FROM inventory")
        if not rows: return []
        return [InventoryItem.from_dict(row) for row in rows]

    @staticmethod
    def get_by_id(inventory_id):
        """Lấy mục kho theo ID"""
        rows = db.fetch_all("SELECT * FROM inventory WHERE id = %s", (inventory_id,))
        if rows:
            return InventoryItem.from_dict(rows[0])
        return None

    @staticmethod
    def get_by_product_id(product_id):
        """Lấy kho theo ID sản phẩm"""
        rows = db.fetch_all("SELECT * FROM inventory WHERE product_id = %s", (product_id,))
        if not rows: return []
        return [InventoryItem.from_dict(row) for row in rows]

    @staticmethod
    def get_total_quantity(product_id):
        """Lấy tổng số lượng của một sản phẩm"""
        res = db.fetch_all("SELECT SUM(quantity) as val FROM inventory WHERE product_id = %s", (product_id,))
        if res and res[0]['val']:
            return int(res[0]['val'])
        return 0

    @staticmethod
    def add(inventory_item):
        """Thêm mục kho"""
        query = """
        INSERT INTO inventory (product_id, quantity, entry_date, expiry_date)
        VALUES (%s, %s, %s, %s)
        """
        params = (inventory_item.product_id, inventory_item.quantity, inventory_item.entry_date, inventory_item.expiry_date)
        db.execute_query(query, params)
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            inventory_item.id = res[0]['id']
        return inventory_item

    @staticmethod
    def update(inventory_item):
        """Cập nhật mục kho"""
        query = """
        UPDATE inventory 
        SET product_id=%s, quantity=%s, entry_date=%s, expiry_date=%s
        WHERE id=%s
        """
        params = (inventory_item.product_id, inventory_item.quantity, inventory_item.entry_date, inventory_item.expiry_date, inventory_item.id)
        db.execute_query(query, params)

    @staticmethod
    def delete(inventory_id):
        """Xóa mục kho"""
        db.execute_query("DELETE FROM inventory WHERE id = %s", (inventory_id,))

    @staticmethod
    def deduct(product_id, quantity):
        """Trừ số lượng từ kho"""
        items = InventoryRepository.get_by_product_id(product_id)
        remaining = quantity

        # Ưu tiên trừ từ hàng sắp hết hạn (FIFO + expiry date)
        items_sorted = sorted(items, key=lambda x: x.expiry_date or '9999-12-31')

        for item in items_sorted:
            if remaining <= 0:
                break
            
            if item.quantity <= remaining:
                remaining -= item.quantity
                item.quantity = 0
            else:
                item.quantity -= remaining
                remaining = 0
            
            InventoryRepository.update(item)

        return remaining == 0

    @staticmethod
    def get_low_stock_warnings():
        """Lấy danh sách sản phẩm cảnh báo hết hàng"""
        rows = db.fetch_all("SELECT product_id, SUM(quantity) as total_qty FROM inventory GROUP BY product_id HAVING total_qty <= %s", (LOW_STOCK_WARNING,))
        if not rows: return []
        warnings = []
        for row in rows:
            warnings.append({'product_id': row['product_id'], 'quantity': row['total_qty']})
        return warnings

    @staticmethod
    def get_expiry_warnings():
        """Lấy danh sách hàng sắp hết hạn"""
        rows = db.fetch_all("SELECT * FROM inventory WHERE quantity > 0")
        if not rows: return []
        
        warnings = []
        today = datetime.now().date()
        warning_date = today + timedelta(days=EXPIRY_WARNING_DAYS)

        for row in rows:
            if row['expiry_date']:
                expiry = datetime.strptime(row['expiry_date'], '%Y-%m-%d').date()
                if today <= expiry <= warning_date:
                    warnings.append(row)
                elif expiry < today:
                    warnings.append({**row, 'status': 'expired'})

        return warnings
