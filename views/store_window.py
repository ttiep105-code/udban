"""Giao diện dành riêng cho khách hàng (User Store)"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QSpinBox, QMessageBox, QHeaderView, QMainWindow
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor

from controllers.product_controller import ProductController
from controllers.sale_controller import SaleController
from controllers.inventory_controller import InventoryController

class StoreWindow(QMainWindow):
    """Cửa sổ mua hàng dành cho User"""

    def __init__(self, user):
        super().__init__()
        self.user = user
        self.setWindowTitle(f"🛍️ Cửa Hàng - {user.full_name}")
        self.setGeometry(150, 150, 1000, 600)

        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        self.apply_styles()

        # Tiêu đề
        title = QLabel(f"🛒 XIN CHÀO, {user.full_name.upper()}!")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self.tabs.addTab(self.create_shop_tab(), "🛍️ Trang chủ")
        self.tabs.addTab(self.create_history_tab(), "📜 Lịch Sử Đơn Hàng")

        # Nút Đăng xuất
        btn_logout = QPushButton("👋 Đăng Xuất")
        btn_logout.setObjectName("btnLogout")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout, alignment=Qt.AlignRight)

    def logout(self):
        """Đăng xuất khỏi hệ thống"""
        self.close()
        # MainWindow/AppController sẽ lo việc hiển thị lại Login

    def apply_styles(self):
        import os
        css_path = os.path.join(os.path.dirname(__file__), '..', 'resource', 'css', 'store.css')
        try:
            with open(css_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Lỗi tải CSS: {e}")

    def create_shop_tab(self):
        """Tab tạo đơn mua hàng"""
        widget = QWidget()
        layout = QHBoxLayout(widget)

        # Bên trái: Danh sách sản phẩm
        left_layout = QVBoxLayout()
        left_layout.addWidget(QLabel("📦 Sản Phẩm Hiện Có"))
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(4)
        self.product_table.setHorizontalHeaderLabels(["ID", "Tên Sản Phẩm", "Giá Bán", "Hành động"])
        self.product_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        left_layout.addWidget(self.product_table)
        
        btn_refresh_prod = QPushButton("🔄 Tải Lại Sản Phẩm")
        btn_refresh_prod.clicked.connect(self.refresh_products)
        left_layout.addWidget(btn_refresh_prod)

        layout.addLayout(left_layout, 6)

        # Bên phải: Giỏ hàng
        right_layout = QVBoxLayout()
        right_layout.addWidget(QLabel("🛒 Giỏ Hàng Của Bạn"))
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(4)
        self.cart_table.setHorizontalHeaderLabels(["ID", "Tên", "SL", "Thành tiền"])
        right_layout.addWidget(self.cart_table)

        self.lbl_total = QLabel("Tổng cộng: 0đ")
        self.lbl_total.setFont(QFont("Arial", 12, QFont.Bold))
        self.lbl_total.setObjectName("lblTotal")
        right_layout.addWidget(self.lbl_total)

        btn_checkout = QPushButton("💳 Đặt Hàng Ngay")
        btn_checkout.setObjectName("btnCheckout")
        btn_checkout.clicked.connect(self.checkout)
        right_layout.addWidget(btn_checkout)

        btn_clear_cart = QPushButton("🗑️ Xóa Giỏ Hàng")
        btn_clear_cart.clicked.connect(self.clear_cart)
        right_layout.addWidget(btn_clear_cart)

        layout.addLayout(right_layout, 4)

        self.refresh_products()
        return widget

    def refresh_products(self):
        products = ProductController.get_all_products()
        self.product_table.setRowCount(0)

        for row, prod in enumerate(products):
            self.product_table.insertRow(row)
            self.product_table.setItem(row, 0, QTableWidgetItem(str(prod.id)))
            self.product_table.setItem(row, 1, QTableWidgetItem(prod.name))
            self.product_table.setItem(row, 2, QTableWidgetItem(f"{prod.sell_price:,.0f}đ"))
            
            # Button Add to cart
            btn_add = QPushButton("Thêm vào giỏ")
            btn_add.clicked.connect(lambda checked, p=prod: self.add_to_cart(p))
            self.product_table.setCellWidget(row, 3, btn_add)

        self.product_table.resizeColumnsToContents()

    def add_to_cart(self, product):
        # Kiểm tra xem sản phẩm đã có trong giỏ chưa
        for row in range(self.cart_table.rowCount()):
            if self.cart_table.item(row, 0).text() == str(product.id):
                current_qty = int(self.cart_table.item(row, 2).text())
                new_qty = current_qty + 1
                self.cart_table.setItem(row, 2, QTableWidgetItem(str(new_qty)))
                total_item = new_qty * product.sell_price
                self.cart_table.setItem(row, 3, QTableWidgetItem(f"{total_item:,.0f}đ"))
                self.update_total_price()
                return

        # Nếu chưa có, thêm dòng mới
        row = self.cart_table.rowCount()
        self.cart_table.insertRow(row)
        self.cart_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
        self.cart_table.setItem(row, 1, QTableWidgetItem(product.name))
        self.cart_table.setItem(row, 2, QTableWidgetItem("1"))
        self.cart_table.setItem(row, 3, QTableWidgetItem(f"{product.sell_price:,.0f}đ"))
        
        self.update_total_price()

    def update_total_price(self):
        total = 0
        for row in range(self.cart_table.rowCount()):
            price_str = self.cart_table.item(row, 3).text().replace("đ", "").replace(",", "")
            total += float(price_str)
        self.lbl_total.setText(f"Tổng cộng: {total:,.0f}đ")

    def clear_cart(self):
        self.cart_table.setRowCount(0)
        self.update_total_price()

    def checkout(self):
        if self.cart_table.rowCount() == 0:
            QMessageBox.warning(self, "Giỏ hàng trống", "Vui lòng chọn sản phẩm trước khi thanh toán!")
            return

        items_data = []
        for row in range(self.cart_table.rowCount()):
            product_id = int(self.cart_table.item(row, 0).text())
            quantity = int(self.cart_table.item(row, 2).text())
            items_data.append((product_id, quantity))

        # Gọi SaleController để tạo hóa đơn
        # Chúng ta truyền user_id và status='pending' 
        success, message = SaleController.create_sale(
            items_data=items_data,
            user_id=self.user.id,
            status='pending'
        )

        if success:
            QMessageBox.information(self, "Thành công", f"Đã đặt hàng thành công! Vui lòng chờ duyệt.\n\nChi tiết: {message}")
            self.clear_cart()
            self.refresh_history() # Tải lại lịch sử
        else:
            QMessageBox.warning(self, "Lỗi đặt hàng", message)

    def create_history_tab(self):
        """Tab Lịch sử đơn hàng"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(5)
        self.history_table.setHorizontalHeaderLabels(["Mã Đơn", "Ngày Đặt", "Tổng Tiền", "Trạng Thái", "Chi Tiết"])
        self.history_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        layout.addWidget(self.history_table)

        btn_refresh = QPushButton("🔄 Cập Nhật Lịch Sử")
        btn_refresh.clicked.connect(self.refresh_history)
        layout.addWidget(btn_refresh)

        self.refresh_history()
        return widget

    def refresh_history(self):
        sales = SaleController.get_sales_by_user(self.user.id)
        self.history_table.setRowCount(0)

        for row, sale in enumerate(sales):
            self.history_table.insertRow(row)
            self.history_table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
            self.history_table.setItem(row, 1, QTableWidgetItem(sale.sale_date.split('.')[0])) # Bỏ phần microseconds
            self.history_table.setItem(row, 2, QTableWidgetItem(f"{sale.total_amount:,.0f}đ"))
            
            # Map Trạng Thái
            status_text = "Không rõ"
            color = QColor(0, 0, 0)
            if sale.status == 'pending':
                status_text = "⏳ Chờ duyệt"
                color = QColor(211, 84, 0) # Cam
            elif sale.status == 'approved':
                status_text = "✅ Đã duyệt"
                color = QColor(39, 174, 96) # Xanh lá
            elif sale.status == 'cancelled':
                status_text = "❌ Bị từ chối"
                color = QColor(192, 57, 43) # Đỏ
            elif sale.status == 'completed':
                status_text = "✅ Hoàn thành"
                color = QColor(41, 128, 185) # Xanh dương

            status_item = QTableWidgetItem(status_text)
            status_item.setForeground(color)
            self.history_table.setItem(row, 3, status_item)

            # Nút Xem chi tiết (giản lược: chỉ hiển thị số lượng items)
            items_desc = f"{len(sale.items)} loại sản phẩm"
            self.history_table.setItem(row, 4, QTableWidgetItem(items_desc))

        self.history_table.resizeColumnsToContents()
