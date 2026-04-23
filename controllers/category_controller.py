"""Controller cho quản lý danh mục"""

from models.category import Category, CategoryRepository
from models.product import ProductRepository

class CategoryController:
    """Điều khiển quản lý danh mục"""

    @staticmethod
    def get_all_categories():
        """Lấy tất cả danh mục"""
        return CategoryRepository.get_all()

    @staticmethod
    def get_category_by_id(category_id):
        """Lấy danh mục theo ID"""
        return CategoryRepository.get_by_id(category_id)

    @staticmethod
    def add_category(name):
        """Thêm danh mục mới"""
        if not name:
            return False, "✗ Tên danh mục không được để trống"
        
        try:
            category = Category(id=None, name=name)
            CategoryRepository.add(category)
            return True, f"✓ Thêm danh mục '{name}' thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def update_category(category_id, name):
        """Cập nhật danh mục"""
        if not name:
            return False, "✗ Tên danh mục không được để trống"
            
        try:
            category = CategoryRepository.get_by_id(category_id)
            if not category:
                return False, "✗ Danh mục không tồn tại"
                
            category.name = name
            CategoryRepository.update(category)
            return True, f"✓ Cập nhật danh mục thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def delete_category(category_id):
        """Xóa danh mục"""
        try:
            category = CategoryRepository.get_by_id(category_id)
            if not category:
                return False, "✗ Danh mục không tồn tại"
                
            # Kiểm tra xem có sản phẩm nào thuộc danh mục này không
            products = ProductRepository.get_by_category(category_id)
            if products:
                return False, f"✗ Không thể xóa: Có {len(products)} sản phẩm thuộc danh mục này!"
                
            CategoryRepository.delete(category_id)
            return True, "✓ Xóa danh mục thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"
