"""Controller cho quản lý sản phẩm"""

from datetime import datetime
from models.product import Product, ProductRepository
from controllers.category_controller import CategoryController


class ProductController:
    """Điều khiển quản lý sản phẩm"""

    @staticmethod
    def add_product(name, category, buy_price, sell_price, expiry_date, image_path=None):
        """Thêm sản phẩm mới"""
        try:
            product = Product(
                id=None,
                name=name,
                category=int(category),
                buy_price=buy_price,
                sell_price=sell_price,
                expiry_date=expiry_date,
                image_path=image_path
            )
            ProductRepository.add(product)
            return True, f"✓ Thêm sản phẩm '{name}' thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def update_product(product_id, name, category, buy_price, sell_price, expiry_date, image_path=None):
        """Cập nhật sản phẩm"""
        try:
            product = ProductRepository.get_by_id(product_id)
            if not product:
                return False, "✗ Sản phẩm không tồn tại"

            product.name = name
            product.category = int(category)
            product.buy_price = float(buy_price)
            product.sell_price = float(sell_price)
            product.expiry_date = expiry_date
            product.image_path = image_path

            ProductRepository.update(product)
            return True, f"✓ Cập nhật sản phẩm '{name}' thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def delete_product(product_id):
        """Xóa sản phẩm"""
        try:
            product = ProductRepository.get_by_id(product_id)
            if not product:
                return False, "✗ Sản phẩm không tồn tại"

            ProductRepository.delete(product_id)
            return True, f"✓ Xóa sản phẩm thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def get_all_products():
        """Lấy tất cả sản phẩm"""
        return ProductRepository.get_all()

    @staticmethod
    def get_product_by_id(product_id):
        """Lấy sản phẩm theo ID"""
        return ProductRepository.get_by_id(product_id)

    @staticmethod
    def get_products_by_category(category_id):
        """Lấy sản phẩm theo danh mục"""
        return ProductRepository.get_by_category(category_id)

    @staticmethod
    def display_all_products():
        """Hiển thị tất cả sản phẩm"""
        products = ProductRepository.get_all()
        if not products:
            print("Không có sản phẩm nào")
            return

        print("\n" + "=" * 100)
        print(f"{'ID':<5} {'Tên':<20} {'Danh mục':<15} {'Giá nhập':<12} {'Giá bán':<12} {'Hạn sử dụng':<15}")
        print("=" * 100)

        for product in products:
            category = CategoryController.get_category_by_id(product.category)
            category_name = category.name if category else "Khác"
            print(f"{product.id:<5} {product.name:<20} {category_name:<15} {product.buy_price:<12.0f}đ {product.sell_price:<12.0f}đ {product.expiry_date:<15}")

        print("=" * 100 + "\n")
