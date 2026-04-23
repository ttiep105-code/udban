"""Controller cho quản lý kho"""

from datetime import datetime, timedelta
from models.inventory import InventoryItem, InventoryRepository
from models.product import ProductRepository
from utils.constants import LOW_STOCK_WARNING, EXPIRY_WARNING_DAYS


class InventoryController:
    """Điều khiển quản lý kho"""

    @staticmethod
    def add_inventory(product_id, quantity, entry_date, expiry_date):
        """Nhập hàng vào kho"""
        try:
            product = ProductRepository.get_by_id(product_id)
            if not product:
                return False, "✗ Sản phẩm không tồn tại"

            inventory = InventoryItem(
                id=None,  # ID sẽ được tạo tự động
                product_id=product_id,
                quantity=quantity,
                entry_date=entry_date,
                expiry_date=expiry_date
            )
            InventoryRepository.add(inventory)
            return True, f"✓ Nhập {quantity} sản phẩm '{product.name}' thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def update_inventory(inventory_id, product_id, quantity, entry_date, expiry_date):
        """Cập nhật mục kho"""
        try:
            item = InventoryRepository.get_by_id(inventory_id)
            if not item:
                return False, "✗ Không tìm thấy mục kho"
            
            item.product_id = product_id
            item.quantity = quantity
            item.entry_date = entry_date
            item.expiry_date = expiry_date
            
            InventoryRepository.update(item)
            return True, "✓ Cập nhật kho thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def delete_inventory(inventory_id):
        """Xóa mục kho"""
        try:
            InventoryRepository.delete(inventory_id)
            return True, "✓ Xóa mục kho thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def deduct_inventory(product_id, quantity):
        """Trừ hàng khi bán"""
        try:
            total_qty = InventoryRepository.get_total_quantity(product_id)
            if total_qty < quantity:
                return False, f"✗ Không đủ hàng! Hiện tại còn {total_qty} sản phẩm"

            success = InventoryRepository.deduct(product_id, quantity)
            if success:
                return True, f"✓ Trừ kho {quantity} sản phẩm thành công!"
            else:
                return False, f"✗ Không đủ hàng!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def get_stock_by_product(product_id):
        """Lấy tồn kho theo sản phẩm"""
        return InventoryRepository.get_total_quantity(product_id)

    @staticmethod
    def check_low_stock():
        """Kiểm tra sản phẩm cảnh báo hết hàng"""
        warnings = InventoryRepository.get_low_stock_warnings()
        products_low_stock = []

        for warning in warnings:
            product = ProductRepository.get_by_id(warning['product_id'])
            if product:
                products_low_stock.append({
                    'product': product,
                    'quantity': warning['quantity']
                })

        return products_low_stock

    @staticmethod
    def check_expiry_warnings():
        """Kiểm tra sản phẩm sắp hết hạn"""
        warnings = InventoryRepository.get_expiry_warnings()
        products_expiry = []

        for warning in warnings:
            product = ProductRepository.get_by_id(warning['product_id'])
            if product:
                products_expiry.append({
                    'product': product,
                    'quantity': warning['quantity'],
                    'expiry_date': warning['expiry_date'],
                    'status': warning.get('status', 'warning')
                })

        return products_expiry

    @staticmethod
    def display_inventory():
        """Hiển thị tồn kho"""
        inventory = InventoryRepository.get_all()
        if not inventory:
            print("Kho hàng trống!")
            return

        print("\n" + "=" * 110)
        print(f"{'ID':<5} {'Sản phẩm':<20} {'Số lượng':<12} {'Ngày nhập':<15} {'Hạn sử dụng':<15} {'Trạng thái':<15}")
        print("=" * 110)

        today = datetime.now().date()

        for item in inventory:
            product = ProductRepository.get_by_id(item.product_id)
            product_name = product.name if product else f"ID {item.product_id}"

            if item.quantity <= LOW_STOCK_WARNING:
                status = "⚠ CẢnh báo"
            else:
                status = "✓ OK"

            if item.expiry_date:
                expiry = datetime.strptime(item.expiry_date, '%Y-%m-%d').date()
                if expiry < today:
                    status = "✗ HẾT HẠN"
                elif expiry <= today + timedelta(days=EXPIRY_WARNING_DAYS):
                    status = "⚠ SẮP HẾT"

            print(f"{item.id:<5} {product_name:<20} {item.quantity:<12} {item.entry_date:<15} {item.expiry_date or '-':<15} {status:<15}")

        print("=" * 110 + "\n")

    @staticmethod
    def display_warnings():
        """Hiển thị cảnh báo"""
        print("\n" + "=" * 100)
        print("🚨 CẢNH BÁO HÀng HỰC")
        print("=" * 100)

        # Cảnh báo hết hàng
        low_stocks = InventoryController.check_low_stock()
        if low_stocks:
            print("\n⚠ CÓ HÀNG SẮP HẾT:")
            for item in low_stocks:
                print(f"  • {item['product'].name}: chỉ còn {item['quantity']} sản phẩm")
        else:
            print("\n✓ Tất cả sản phẩm còn đủ hàng")

        # Cảnh báo hạn sử dụng
        expiry_warnings = InventoryController.check_expiry_warnings()
        if expiry_warnings:
            print("\n⏰ CÓ HÀNG SẮP HẾT HẠN:")
            for item in expiry_warnings:
                if item['status'] == 'expired':
                    print(f"  • {item['product'].name}: ĐÃ HẾT HẠN ({item['expiry_date']})")
                else:
                    print(f"  • {item['product'].name}: hết hạn vào {item['expiry_date']}")
        else:
            print("\n✓ Không có sản phẩm sắp hết hạn")

        print("\n" + "=" * 100 + "\n")
