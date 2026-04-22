"""Controller cho quản lý khách hàng"""

from models.customer import Customer, CustomerRepository
from models.sale import SaleRepository


class CustomerController:
    """Điều khiển quản lý khách hàng"""

    @staticmethod
    def add_customer(name, phone):
        """Thêm khách hàng mới"""
        try:
            existing = CustomerRepository.get_by_phone(phone)
            if existing:
                return False, "✗ Số điện thoại này đã tồn tại"

            customer = Customer(
                id=None,
                name=name,
                phone=phone
            )
            customer = CustomerRepository.add(customer)
            return True, f"✓ Thêm khách hàng '{name}' thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def update_customer(customer_id, name, phone):
        """Cập nhật thông tin khách hàng"""
        try:
            customer = CustomerRepository.get_by_id(customer_id)
            if not customer:
                return False, "✗ Khách hàng không tồn tại"

            customer.name = name
            customer.phone = phone
            CustomerRepository.update(customer)
            return True, f"✓ Cập nhật khách hàng thành công!"
        except Exception as e:
            return False, f"✗ Lỗi: {str(e)}"

    @staticmethod
    def get_customer_by_phone(phone):
        """Lấy khách hàng theo SĐT"""
        return CustomerRepository.get_by_phone(phone)

    @staticmethod
    def get_customer_by_id(customer_id):
        """Lấy khách hàng theo ID"""
        return CustomerRepository.get_by_id(customer_id)

    @staticmethod
    def get_all_customers():
        """Lấy tất cả khách hàng"""
        return CustomerRepository.get_all()

    @staticmethod
    def add_points_to_customer(customer_id, points):
        """Thêm điểm tích lũy cho khách hàng"""
        result = CustomerRepository.add_points(customer_id, points)
        if result:
            return True, f"✓ Thêm {points} điểm cho khách hàng"
        return False, "✗ Không thể thêm điểm"

    @staticmethod
    def use_points_for_customer(customer_id, points):
        """Sử dụng điểm tích lũy của khách hàng"""
        customer = CustomerRepository.get_by_id(customer_id)
        if not customer:
            return False, "✗ Khách hàng không tồn tại"

        if customer.points < points:
            return False, f"✗ Không đủ điểm! Hiện tại có {customer.points} điểm"

        success = CustomerRepository.use_points(customer_id, points)
        if success:
            return True, f"✓ Sử dụng {points} điểm thành công"
        return False, "✗ Lỗi khi sử dụng điểm"

    @staticmethod
    def display_all_customers():
        """Hiển thị tất cả khách hàng"""
        customers = CustomerRepository.get_all()
        if not customers:
            print("Không có khách hàng nào")
            return

        print("\n" + "=" * 100)
        print(f"{'ID':<5} {'Tên':<25} {'Số điện thoại':<15} {'Điểm tích lũy':<15} {'Tổng chi tiêu':<15}")
        print("=" * 100)

        for customer in customers:
            print(f"{customer.id:<5} {customer.name:<25} {customer.phone:<15} {customer.points:<15} {customer.total_spent:>14,.0f}đ")

        print("=" * 100 + "\n")

    @staticmethod
    def display_customer_info(customer_id):
        """Hiển thị thông tin chi tiết khách hàng"""
        customer = CustomerRepository.get_by_id(customer_id)
        if not customer:
            print("✗ Khách hàng không tồn tại")
            return

        sales = SaleRepository.get_by_customer_id(customer_id)
        total_purchases = len(sales)

        print("\n" + "=" * 60)
        print(f"THÔNG TIN KHÁCH HÀNG")
        print("=" * 60)
        print(f"ID: {customer.id}")
        print(f"Tên: {customer.name}")
        print(f"SĐT: {customer.phone}")
        print(f"Điểm tích lũy: {customer.points}")
        print(f"Tổng chi tiêu: {customer.total_spent:,.0f}đ")
        print(f"Lần mua: {total_purchases}")
        print("=" * 60 + "\n")
