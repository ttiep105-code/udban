"""Giao diện menu chính của ứng dụng"""

import os
import sys
from datetime import datetime

from controllers.product_controller import ProductController
from controllers.inventory_controller import InventoryController
from controllers.customer_controller import CustomerController
from controllers.sale_controller import SaleController
from controllers.report_controller import ReportController
from controllers.category_controller import CategoryController


class Menu:
    """Quản lý giao diện menu"""

    @staticmethod
    def clear_screen():
        """Xóa màn hình"""
        os.system('cls' if os.name == 'nt' else 'clear')

    @staticmethod
    def print_header(title):
        """In tiêu đề"""
        Menu.clear_screen()
        print("╔" + "═" * 78 + "╗")
        print("║" + title.center(78) + "║")
        print("╚" + "═" * 78 + "╝\n")

    @staticmethod
    def main_menu():
        """Menu chính"""
        while True:
            Menu.print_header("🛍️ HỆ THỐNG QUẢN LÝ BÁN ĐỒ ĂN VẶT")
            print("1. 📦 Quản lý sản phẩm")
            print("2. 🏪 Quản lý kho")
            print("3. 👥 Quản lý khách hàng")
            print("4. 🛒 Bán hàng")
            print("5. 📊 Báo cáo & thống kê")
            print("6. 🚨 Kiểm tra cảnh báo")
            print("0. 🚪 Thoát")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                Menu.product_menu()
            elif choice == '2':
                Menu.inventory_menu()
            elif choice == '3':
                Menu.customer_menu()
            elif choice == '4':
                Menu.sale_menu()
            elif choice == '5':
                Menu.report_menu()
            elif choice == '6':
                Menu.check_warnings()
            elif choice == '0':
                print("\n👋 Cảm ơn đã sử dụng hệ thống!")
                sys.exit(0)
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def product_menu():
        """Menu quản lý sản phẩm"""
        while True:
            Menu.print_header("📦 QUẢN LÝ SẢN PHẨM")
            print("1. 📋 Xem tất cả sản phẩm")
            print("2. ➕ Thêm sản phẩm")
            print("3. ✏️  Sửa sản phẩm")
            print("4. ❌ Xóa sản phẩm")
            print("0. ⬅️  Quay lại")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                ProductController.display_all_products()
                input("Nhấn Enter để tiếp tục...")
            elif choice == '2':
                Menu.add_product()
            elif choice == '3':
                Menu.update_product()
            elif choice == '4':
                Menu.delete_product()
            elif choice == '0':
                break
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def add_product():
        """Thêm sản phẩm mới"""
        Menu.print_header("➕ THÊM SẢN PHẨM MỚI")

        print("Danh mục sản phẩm:")
        categories = CategoryController.get_all_categories()
        for cat in categories:
            print(f"  {cat.id}. {cat.name}")

        name = input("\nTên sản phẩm: ").strip()
        category = input("Danh mục (ID): ").strip()
        buy_price = input("Giá nhập (VNĐ): ").strip()
        sell_price = input("Giá bán (VNĐ): ").strip()
        expiry_date = input("Hạn sử dụng (YYYY-MM-DD): ").strip()

        success, message = ProductController.add_product(
            name, category, buy_price, sell_price, expiry_date
        )

        print(f"\n{message}")
        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def update_product():
        """Cập nhật sản phẩm"""
        Menu.print_header("✏️  CẬP NHẬT SẢN PHẨM")

        ProductController.display_all_products()
        product_id = input("Nhập ID sản phẩm cần sửa: ").strip()

        try:
            product_id = int(product_id)
            product = ProductController.get_product_by_id(product_id)

            if not product:
                print("✗ Sản phẩm không tồn tại")
                input("Nhấn Enter để tiếp tục...")
                return

            print(f"\nThông tin hiện tại:")
            print(f"Tên: {product.name}")
            category_obj = CategoryController.get_category_by_id(product.category)
            print(f"Danh mục: {category_obj.name if category_obj else 'Khác'}")
            print(f"Giá nhập: {product.buy_price}")
            print(f"Giá bán: {product.sell_price}")
            print(f"Hạn sử dụng: {product.expiry_date}")

            name = input("\nTên mới (Enter để giữ nguyên): ").strip() or product.name
            category = input("Danh mục mới (Enter để giữ nguyên): ").strip() or str(product.category)
            buy_price = input("Giá nhập mới (Enter để giữ nguyên): ").strip() or str(product.buy_price)
            sell_price = input("Giá bán mới (Enter để giữ nguyên): ").strip() or str(product.sell_price)
            expiry_date = input("Hạn sử dụng mới (Enter để giữ nguyên): ").strip() or product.expiry_date

            success, message = ProductController.update_product(
                product_id, name, category, buy_price, sell_price, expiry_date
            )

            print(f"\n{message}")
        except ValueError:
            print("✗ ID không hợp lệ")

        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def delete_product():
        """Xóa sản phẩm"""
        Menu.print_header("❌ XÓA SẢN PHẨM")

        ProductController.display_all_products()
        product_id = input("Nhập ID sản phẩm cần xóa: ").strip()

        try:
            product_id = int(product_id)
            confirm = input(f"Bạn chắc chắn muốn xóa? (y/n): ").strip().lower()

            if confirm == 'y':
                success, message = ProductController.delete_product(product_id)
                print(f"\n{message}")
        except ValueError:
            print("✗ ID không hợp lệ")

        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def inventory_menu():
        """Menu quản lý kho"""
        while True:
            Menu.print_header("🏪 QUẢN LÝ KHO HÀNG")
            print("1. 📊 Xem tồn kho")
            print("2. ➕ Nhập hàng")
            print("3. ❌ Xóa mục kho")
            print("4. 🚨 Kiểm tra cảnh báo")
            print("0. ⬅️  Quay lại")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                InventoryController.display_inventory()
                input("Nhấn Enter để tiếp tục...")
            elif choice == '2':
                Menu.add_inventory()
            elif choice == '3':
                print("Chức năng này chưa được triển khai")
                input("Nhấn Enter để tiếp tục...")
            elif choice == '4':
                InventoryController.display_warnings()
                input("Nhấn Enter để tiếp tục...")
            elif choice == '0':
                break
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def add_inventory():
        """Nhập hàng"""
        Menu.print_header("➕ NHẬP HÀNG")

        ProductController.display_all_products()
        product_id = input("Nhập ID sản phẩm: ").strip()
        quantity = input("Số lượng: ").strip()
        entry_date = input("Ngày nhập (YYYY-MM-DD) [mặc định hôm nay]: ").strip() or datetime.now().strftime('%Y-%m-%d')
        expiry_date = input("Hạn sử dụng (YYYY-MM-DD): ").strip()

        try:
            product_id = int(product_id)
            quantity = int(quantity)
            success, message = InventoryController.add_inventory(
                product_id, quantity, entry_date, expiry_date
            )
            print(f"\n{message}")
        except ValueError:
            print("✗ Dữ liệu không hợp lệ")

        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def customer_menu():
        """Menu quản lý khách hàng"""
        while True:
            Menu.print_header("👥 QUẢN LÝ KHÁCH HÀNG")
            print("1. 📋 Xem tất cả khách hàng")
            print("2. ➕ Thêm khách hàng")
            print("3. 📍 Xem thông tin khách hàng")
            print("4. ✏️  Sửa thông tin khách hàng")
            print("0. ⬅️  Quay lại")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                CustomerController.display_all_customers()
                input("Nhấn Enter để tiếp tục...")
            elif choice == '2':
                Menu.add_customer()
            elif choice == '3':
                Menu.view_customer_info()
            elif choice == '4':
                Menu.update_customer()
            elif choice == '0':
                break
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def add_customer():
        """Thêm khách hàng"""
        Menu.print_header("➕ THÊM KHÁCH HÀNG MỚI")

        name = input("Tên khách hàng: ").strip()
        phone = input("Số điện thoại: ").strip()

        success, message = CustomerController.add_customer(name, phone)
        print(f"\n{message}")
        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def view_customer_info():
        """Xem thông tin khách hàng"""
        Menu.print_header("📍 THÔNG TIN KHÁCH HÀNG")

        phone = input("Nhập số điện thoại khách hàng: ").strip()
        customer = CustomerController.get_customer_by_phone(phone)

        if customer:
            CustomerController.display_customer_info(customer.id)
        else:
            print("✗ Không tìm thấy khách hàng")

        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def update_customer():
        """Cập nhật thông tin khách hàng"""
        Menu.print_header("✏️  CẬP NHẬT THÔNG TIN KHÁCH HÀNG")

        phone = input("Nhập số điện thoại khách hàng: ").strip()
        customer = CustomerController.get_customer_by_phone(phone)

        if not customer:
            print("✗ Không tìm thấy khách hàng")
            input("Nhấn Enter để tiếp tục...")
            return

        print(f"Thông tin hiện tại:")
        print(f"Tên: {customer.name}")
        print(f"SĐT: {customer.phone}")

        new_name = input("\nTên mới (Enter để giữ nguyên): ").strip() or customer.name
        new_phone = input("SĐT mới (Enter để giữ nguyên): ").strip() or customer.phone

        success, message = CustomerController.update_customer(customer.id, new_name, new_phone)
        print(f"\n{message}")
        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def sale_menu():
        """Menu bán hàng"""
        while True:
            Menu.print_header("🛒 BÁN HÀNG")
            print("1. ➕ Tạo hóa đơn mới")
            print("2. 📋 Xem hóa đơn")
            print("0. ⬅️  Quay lại")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                Menu.create_sale()
            elif choice == '2':
                Menu.view_sale()
            elif choice == '0':
                break
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def create_sale():
        """Tạo hóa đơn bán hàng"""
        Menu.print_header("➕ TẠO HÓA ĐƠN BÁN HÀNG")

        ProductController.display_all_products()

        items = []
        while True:
            product_id = input("\nNhập ID sản phẩm (0 để kết thúc): ").strip()

            if product_id == '0':
                break

            try:
                product_id = int(product_id)
                product = ProductController.get_product_by_id(product_id)

                if not product:
                    print("✗ Sản phẩm không tồn tại")
                    continue

                quantity = int(input(f"Số lượng {product.name}: ").strip())
                items.append((product_id, quantity))
                print(f"✓ Thêm {quantity} x {product.name}")
            except ValueError:
                print("✗ Dữ liệu không hợp lệ")

        if not items:
            print("✗ Không có sản phẩm nào")
            input("Nhấn Enter để tiếp tục...")
            return

        # Khách hàng
        phone = input("\nSố điện thoại khách hàng (Enter để bỏ qua): ").strip()
        customer_id = None

        if phone:
            customer = CustomerController.get_customer_by_phone(phone)
            if customer:
                customer_id = customer.id
                print(f"✓ Khách hàng: {customer.name}")
            else:
                print("⚠️ Khách hàng mới, sẽ tạo tài khoản")
                name = input("Tên khách hàng: ").strip()
                success, msg = CustomerController.add_customer(name, phone)
                if success:
                    customer = CustomerController.get_customer_by_phone(phone)
                    customer_id = customer.id

        # Nhân viên (tuỳ chọn)
        employee_id = None
        emp_input = input("ID nhân viên bán (Enter để bỏ qua): ").strip()
        if emp_input:
            employee_id = int(emp_input)

        # Giảm giá
        discount = 0
        discount_input = input("Giảm giá (VNĐ, Enter để bỏ qua): ").strip()
        if discount_input:
            discount = float(discount_input)

        # Tạo hóa đơn
        success, message = SaleController.create_sale(
            items, customer_id, employee_id, discount
        )

        print(f"\n{message}")
        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def view_sale():
        """Xem hóa đơn"""
        Menu.print_header("📋 XEM HÓA ĐƠN")

        sale_id = input("Nhập ID hóa đơn: ").strip()

        try:
            sale_id = int(sale_id)
            SaleController.display_sale_details(sale_id)
        except ValueError:
            print("✗ ID không hợp lệ")

        input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def report_menu():
        """Menu báo cáo"""
        while True:
            Menu.print_header("📊 BÁO CÁO & THỐNG KÊ")
            print("1. 📈 Doanh thu ngày")
            print("2. 📅 Doanh thu tháng")
            print("3. 🔥 Sản phẩm bán chạy")
            print("4. 💰 Lợi nhuận")
            print("5. 👤 Bán hàng nhân viên")
            print("0. ⬅️  Quay lại")

            choice = input("\nChọn chức năng: ").strip()

            if choice == '1':
                date = input("Nhập ngày (YYYY-MM-DD) [hôm nay]: ").strip() or datetime.now().strftime('%Y-%m-%d')
                ReportController.display_daily_report(date)
                input("Nhấn Enter để tiếp tục...")
            elif choice == '2':
                year = input("Nhập năm (YYYY): ").strip() or str(datetime.now().year)
                month = input("Nhập tháng (MM): ").strip() or str(datetime.now().month)
                ReportController.display_monthly_report(int(year), int(month))
                input("Nhấn Enter để tiếp tục...")
            elif choice == '3':
                start_date = input("Từ ngày (YYYY-MM-DD): ").strip()
                end_date = input("Đến ngày (YYYY-MM-DD): ").strip()
                ReportController.display_best_selling(start_date, end_date)
                input("Nhấn Enter để tiếp tục...")
            elif choice == '4':
                start_date = input("Từ ngày (YYYY-MM-DD): ").strip()
                end_date = input("Đến ngày (YYYY-MM-DD): ").strip()
                ReportController.display_profit_report(start_date, end_date)
                input("Nhấn Enter để tiếp tục...")
            elif choice == '5':
                employee_id = int(input("ID nhân viên: ").strip())
                start_date = input("Từ ngày (YYYY-MM-DD): ").strip()
                end_date = input("Đến ngày (YYYY-MM-DD): ").strip()
                ReportController.display_employee_report(employee_id, start_date, end_date)
                input("Nhấn Enter để tiếp tục...")
            elif choice == '0':
                break
            else:
                print("❌ Lựa chọn không hợp lệ!")
                input("Nhấn Enter để tiếp tục...")

    @staticmethod
    def check_warnings():
        """Kiểm tra cảnh báo"""
        Menu.print_header("🚨 KIỂM TRA CẢNH BÁO")
        InventoryController.display_warnings()
        input("Nhấn Enter để tiếp tục...")
