"""Model cho danh mục sản phẩm"""

from utils.mysql_db import db

class Category:
    """Lớp đại diện cho một danh mục"""

    def __init__(self, id, name):
        self.id = id
        self.name = name

    def to_dict(self):
        """Chuyển đổi sang dict"""
        return {
            'id': self.id,
            'name': self.name
        }

    @staticmethod
    def from_dict(data):
        """Tạo Category từ dict"""
        return Category(
            id=data['id'],
            name=data['name']
        )


class CategoryRepository:
    """Quản lý lưu trữ danh mục qua MySQL"""

    @staticmethod
    def get_all():
        """Lấy tất cả danh mục"""
        rows = db.fetch_all("SELECT * FROM categories")
        if not rows: return []
        return [Category.from_dict(row) for row in rows]

    @staticmethod
    def get_by_id(category_id):
        """Lấy danh mục theo ID"""
        rows = db.fetch_all("SELECT * FROM categories WHERE id = %s", (category_id,))
        if rows:
            return Category.from_dict(rows[0])
        return None

    @staticmethod
    def add(category):
        """Thêm danh mục mới"""
        query = "INSERT INTO categories (name) VALUES (%s)"
        db.execute_query(query, (category.name,))
        res = db.fetch_all("SELECT LAST_INSERT_ID() as id")
        if res:
            category.id = res[0]['id']
        return category

    @staticmethod
    def update(category):
        """Cập nhật danh mục"""
        query = "UPDATE categories SET name = %s WHERE id = %s"
        db.execute_query(query, (category.name, category.id))

    @staticmethod
    def delete(category_id):
        """Xóa danh mục"""
        # Lưu ý: Cần kiểm tra xem có sản phẩm nào thuộc danh mục này không trước khi xóa
        # Hoặc để database tự handle nếu có foreign key constraint
        db.execute_query("DELETE FROM categories WHERE id = %s", (category_id,))
