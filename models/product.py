"""Model cho sản phẩm"""

import json
from datetime import datetime
from utils.mysql_db import db

class Product:
    """Lớp đại diện cho một sản phẩm"""

    def __init__(self, id, name, category, buy_price, sell_price, expiry_date, is_combo=False, combo_items=None, image_path=None):
        self.id = id
        self.name = name
        self.category = category  # ID danh mục
        self.buy_price = float(buy_price)
        self.sell_price = float(sell_price)
        self.expiry_date = expiry_date  # Ngày hết hạn (format: YYYY-MM-DD)
        self.is_combo = is_combo
        self.combo_items = combo_items or []  # Danh sách ID sản phẩm trong combo
        self.image_path = image_path
        self.created_date = datetime.now().isoformat()

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'buy_price': self.buy_price,
            'sell_price': self.sell_price,
            'expiry_date': self.expiry_date,
            'is_combo': self.is_combo,
            'combo_items': self.combo_items,
            'image_path': self.image_path,
            'created_date': self.created_date
        }

    @staticmethod
    def from_dict(data):
        """Tạo Product từ dict"""
        return Product(
            id=data['id'],
            name=data['name'],
            category=data['category'],
            buy_price=data['buy_price'],
            sell_price=data['sell_price'],
            expiry_date=data['expiry_date'],
            is_combo=data.get('is_combo', False),
            combo_items=data.get('combo_items', []),
            image_path=data.get('image_path')
        )


class ProductRepository:
    """Quản lý lưu trữ sản phẩm qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả sản phẩm"""
        rows = db.fetch_all("SELECT * FROM products")
        if not rows: return []
        
        products = []
        for row in rows:
            # Chuyển đổi comb_items từ chuỗi sang list
            if row['combo_items']:
                try:
                    row['combo_items'] = json.loads(row['combo_items'])
                except:
                    row['combo_items'] = []
            else:
                row['combo_items'] = []
            row['is_combo'] = bool(row['is_combo'])
            products.append(Product.from_dict(row))
        return products

    @staticmethod
    def get_by_id(product_id):
        """Lấy sản phẩm theo ID"""
        rows = db.fetch_all("SELECT * FROM products WHERE id = %s", (product_id,))
        if rows:
            row = rows[0]
            if row['combo_items']:
                try:
                    row['combo_items'] = json.loads(row['combo_items'])
                except:
                    row['combo_items'] = []
            else:
                row['combo_items'] = []
            row['is_combo'] = bool(row['is_combo'])
            return Product.from_dict(row)
        return None

    @staticmethod
    def add(product):
        """Thêm sản phẩm mới"""
        query = """
        INSERT INTO products (name, category, buy_price, sell_price, expiry_date, is_combo, combo_items, image_path, created_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        import json
        combo_json = json.dumps(product.combo_items) if product.combo_items else "[]"
        params = (product.name, str(product.category), product.buy_price, product.sell_price, 
                  product.expiry_date, product.is_combo, combo_json, product.image_path, product.created_date)
        db.execute_query(query, params)
        # Để lấy ID vừa thêm, ta tìm ID lớn nhất.
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            product.id = res[0]['id']
        return product

    @staticmethod
    def update(product):
        """Cập nhật sản phẩm"""
        query = """
        UPDATE products 
        SET name=%s, category=%s, buy_price=%s, sell_price=%s, expiry_date=%s, is_combo=%s, combo_items=%s, image_path=%s
        WHERE id=%s
        """
        import json
        combo_json = json.dumps(product.combo_items) if product.combo_items else "[]"
        params = (product.name, str(product.category), product.buy_price, product.sell_price, 
                  product.expiry_date, product.is_combo, combo_json, product.image_path, product.id)
        db.execute_query(query, params)

    @staticmethod
    def delete(product_id):
        """Xóa sản phẩm"""
        db.execute_query("DELETE FROM products WHERE id = %s", (product_id,))

    @staticmethod
    def get_by_category(category_id):
        """Lấy sản phẩm theo danh mục"""
        rows = db.fetch_all("SELECT * FROM products WHERE category = %s", (str(category_id),))
        if not rows: return []
        
        products = []
        for row in rows:
            if row['combo_items']:
                try:
                    row['combo_items'] = json.loads(row['combo_items'])
                except:
                    row['combo_items'] = []
            else:
                row['combo_items'] = []
            row['is_combo'] = bool(row['is_combo'])
            products.append(Product.from_dict(row))
        return products
