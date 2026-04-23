"""Controller cho bán hàng"""

from datetime import datetime
from models.sale import Sale, SaleItem, SaleRepository
from models.product import ProductRepository
from models.customer import CustomerRepository
from models.inventory import InventoryRepository
from controllers.inventory_controller import InventoryController


class SaleController:
    """Điều khiển bán hàng"""

    @staticmethod
    def create_sale(items_data, customer_id=None, employee_id=None, discount=0, points_used=0, user_id=None, status='completed'):
        """
        Tạo một hóa đơn bán hàng
        items_data: list of tuples (product_id, quantity)
        """
        try:
            items = []
            total_amount = 0

            # Kiểm tra tồn kho và tính tiền
            for product_id, quantity in items_data:
                product = ProductRepository.get_by_id(product_id)
                if not product:
                    return False, f"✗ Sản phẩm ID {product_id} không tồn tại"

                stock = InventoryRepository.get_total_quantity(product_id)
                if stock < quantity:
                    return False, f"✗ Sản phẩm '{product.name}' không đủ hàng (còn {stock})"

                sale_item = SaleItem(product_id, quantity, product.sell_price)
                items.append(sale_item)
                total_amount += product.sell_price * quantity

            # Kiểm tra điểm tích lũy nếu có sử dụng
            if customer_id and points_used > 0:
                customer = CustomerRepository.get_by_id(customer_id)
                if not customer or customer.points < points_used:
                    return False, f"✗ Bạn không đủ điểm để sử dụng! (Hiện có: {customer.points if customer else 0})"

            # Áp dụng giảm giá (bao gồm cả điểm đổi ra tiền, ví dụ 1 điểm = 1.000đ)
            point_discount = points_used * 1000
            final_discount = discount + point_discount
            total_amount = max(0, total_amount - final_discount)

            # Tạo hóa đơn
            sale = Sale(
                id=None,
                sale_date=datetime.now().isoformat(),
                items=items,
                customer_id=customer_id,
                employee_id=employee_id,
                discount=final_discount,
                points_used=points_used,
                total_amount=total_amount,
                user_id=user_id,
                status=status
            )

            # Trừ kho
            for product_id, quantity in items_data:
                InventoryController.deduct_inventory(product_id, quantity)

            # Cập nhật khách hàng
            if customer_id:
                customer = CustomerRepository.get_by_id(customer_id)
                if customer:
                    # 1. Trừ điểm đã dùng (Luôn trừ ngay lập tức để tránh dùng vô hạn)
                    customer.points -= points_used
                    
                    # 2. Nếu là đơn hàng hoàn thành ngay (tại quầy) thì mới cộng điểm và doanh thu luôn
                    if status == 'completed':
                        customer.total_spent += total_amount
                        # Tích điểm mới: 1 điểm = 10,000đ giá trị thanh toán
                        points_earned = int(total_amount // 10000)
                        customer.points += points_earned
                        
                    CustomerRepository.update(customer)

            # Lưu hóa đơn
            sale = SaleRepository.add(sale)
            return True, f"✓ Tạo hóa đơn thành công! Mã HĐ: {sale.id}"

        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def approve_sale(sale_id):
        """Duyệt đơn hàng"""
        try:
            sale = SaleRepository.get_by_id(sale_id)
            if not sale:
                return False, "Hóa đơn không tồn tại!"
            
            # Chỉ xử lý cộng điểm/doanh thu nếu đơn đang ở trạng thái 'pending'
            if sale.status == 'pending':
                if sale.customer_id:
                    customer = CustomerRepository.get_by_id(sale.customer_id)
                    if customer:
                        # Cộng doanh thu và điểm thưởng khi duyệt đơn
                        customer.total_spent += sale.total_amount
                        points_earned = int(sale.total_amount // 10000)
                        customer.points += points_earned
                        CustomerRepository.update(customer)
            
            SaleRepository.update_status(sale_id, 'approved')
            return True, f"✓ Đã duyệt đơn hàng {sale_id}!"
        except Exception as e:
            return False, f"✗ Lỗi duyệt đơn: {str(e)}"

    @staticmethod
    def complete_sale_status(sale_id):
        """Hoàn thành đơn hàng (Sau khi đã duyệt)"""
        try:
            SaleRepository.update_status(sale_id, 'completed')
            return True, f"✓ Đơn hàng {sale_id} đã hoàn thành!"
        except Exception as e:
            return False, f"✗ Lỗi hoàn thành đơn: {str(e)}"

    @staticmethod
    def cancel_sale(sale_id):
        """Từ chối đơn hàng và hoàn lại kho/điểm"""
        try:
            sale = SaleRepository.get_by_id(sale_id)
            if not sale:
                return False, "Hóa đơn không tồn tại!"
            if sale.status == 'cancelled':
                return False, "Đơn hàng đã bị hủy trước đó!"
            
            # 1. Hoàn lại số lượng vào kho
            for item in sale.items:
                InventoryController.deduct_inventory(item.product_id, -item.quantity) # truyền số âm để cộng lại
            
            # 2. Hoàn lại điểm nếu khách đã sử dụng trong đơn này
            if sale.points_used > 0 and sale.customer_id:
                customer = CustomerRepository.get_by_id(sale.customer_id)
                if customer:
                    customer.points += sale.points_used
                    CustomerRepository.update(customer)
                
            SaleRepository.update_status(sale_id, 'cancelled')
            return True, f"✓ Đã từ chối đơn hàng {sale_id} và hoàn kho/điểm!"
        except Exception as e:
            return False, f"✗ Lỗi từ chối đơn: {str(e)}"

    @staticmethod
    def get_sale_by_id(sale_id):
        """Lấy hóa đơn theo ID"""
        return SaleRepository.get_by_id(sale_id)

    @staticmethod
    def get_all_sales():
        """Lấy tất cả hóa đơn"""
        return SaleRepository.get_all()

    @staticmethod
    def get_sales_by_date(start_date, end_date):
        """Lấy hóa đơn theo khoảng ngày"""
        return SaleRepository.get_by_date_range(start_date, end_date)

    @staticmethod
    def get_sales_by_customer(customer_id):
        """Lấy hóa đơn của khách hàng"""
        return SaleRepository.get_by_customer_id(customer_id)

    @staticmethod
    def get_sales_by_employee(employee_id):
        """Lấy hóa đơn của nhân viên"""
        return SaleRepository.get_by_employee_id(employee_id)

    @staticmethod
    def get_sales_by_user(user_id):
        """Lấy hóa đơn của user"""
        return SaleRepository.get_by_user_id(user_id)

    @staticmethod
    def display_sale_details(sale_id):
        """Hiển thị chi tiết hóa đơn"""
        sale = SaleRepository.get_by_id(sale_id)
        if not sale:
            print("✗ Hóa đơn không tồn tại")
            return

        print("\n" + "=" * 70)
        print(f"HÓA ĐƠN BÁN HÀNG - Mã: {sale.id}")
        print("=" * 70)
        print(f"Ngày: {sale.sale_date}")
        print(f"Nhân viên: {sale.employee_id or 'N/A'}")

        if sale.customer_id:
            customer = CustomerRepository.get_by_id(sale.customer_id)
            if customer:
                print(f"Khách hàng: {customer.name} ({customer.phone})")

        print("\n" + "-" * 70)
        print(f"{'Sản phẩm':<25} {'Số lượng':<10} {'Đơn giá':<15} {'Thành tiền':<15}")
        print("-" * 70)

        for item in sale.items:
            product = ProductRepository.get_by_id(item.product_id)
            product_name = product.name if product else f"ID {item.product_id}"
            total_item = item.quantity * item.price
            print(f"{product_name:<25} {item.quantity:<10} {item.price:>14,.0f}đ {total_item:>14,.0f}đ")

        print("-" * 70)
        print(f"{'Tổng cộng':<46} {sale.total_amount + sale.discount:>14,.0f}đ")
        if sale.discount > 0:
            print(f"{'Giảm giá':<46} -{sale.discount:>13,.0f}đ")
        print(f"{'CỘNG TIỀN':<46} {sale.total_amount:>14,.0f}đ")
        print("=" * 70 + "\n")
