"""Giao diện GUI sử dụng PySide6"""

import sys
from datetime import datetime, timedelta
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QLabel, QLineEdit, QSpinBox, QDoubleSpinBox,
    QDateEdit, QComboBox, QTableWidget, QTableWidgetItem, QMessageBox,
    QDialog, QFormLayout, QTextEdit, QDialogButtonBox, QStatusBar,
    QHeaderView, QInputDialog, QFileDialog
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QIcon, QFont

from controllers.product_controller import ProductController
from controllers.inventory_controller import InventoryController
from controllers.customer_controller import CustomerController
from controllers.sale_controller import SaleController
from controllers.report_controller import ReportController
from utils.constants import CATEGORIES
from views.store_window import StoreWindow


class MainWindow(QMainWindow):
    """Cửa sổ chính của ứng dụng"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛍️ Hệ Thống Quản Lý Bán Đồ Ăn Vặt")
        self.setGeometry(100, 100, 1200, 700)

        # Tạo widget chính
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        # Layout chính
        layout = QVBoxLayout(main_widget)
        self.apply_styles()

        # Tiêu đề
        title = QLabel("🛍️ HỆ THỐNG QUẢN LÝ BÁN ĐỒ ĂN VẶT")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Tạo các tab
        self.tabs.addTab(self.create_product_tab(), "📦 Sản phẩm")
        self.tabs.addTab(self.create_inventory_tab(), "🏪 Kho hàng")
        self.tabs.addTab(self.create_customer_tab(), "👥 Khách hàng")

        self.tabs.addTab(self.create_approval_tab(), "✅ Duyệt Đơn")
        self.tabs.addTab(self.create_report_tab(), "📊 Báo cáo")

        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Sẵn sàng")

    def apply_styles(self):
        import os
        css_path = os.path.join(os.path.dirname(__file__), 'resource', 'css', 'admin.css')
        try:
            with open(css_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Lỗi tải CSS: {e}")

    def create_product_tab(self):
        """Tab quản lý sản phẩm"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Bảng sản phẩm
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(7)
        self.product_table.setHorizontalHeaderLabels(
            ["ID", "Tên", "Danh mục", "Giá nhập", "Giá bán", "Hạn sử dụng", "Hành động"]
        )
        layout.addWidget(QLabel("📋 Danh sách sản phẩm:"))
        layout.addWidget(self.product_table)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_add = QPushButton("➕ Thêm")
        btn_edit = QPushButton("✏️ Sửa")
        btn_delete = QPushButton("❌ Xóa")

        btn_refresh.clicked.connect(self.refresh_product_table)
        btn_add.clicked.connect(self.add_product_dialog)
        btn_edit.clicked.connect(self.edit_product_dialog)
        btn_delete.clicked.connect(self.delete_product_dialog)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Tải dữ liệu ban đầu
        self.refresh_product_table()

        return widget

    def refresh_product_table(self):
        """Tải lại danh sách sản phẩm"""
        products = ProductController.get_all_products()
        self.product_table.setRowCount(0)

        for row, product in enumerate(products):
            self.product_table.insertRow(row)
            category_name = CATEGORIES.get(product.category, "Khác")

            self.product_table.setItem(row, 0, QTableWidgetItem(str(product.id)))
            self.product_table.setItem(row, 1, QTableWidgetItem(product.name))
            self.product_table.setItem(row, 2, QTableWidgetItem(category_name))
            self.product_table.setItem(row, 3, QTableWidgetItem(f"{product.buy_price:,.0f}đ"))
            self.product_table.setItem(row, 4, QTableWidgetItem(f"{product.sell_price:,.0f}đ"))
            self.product_table.setItem(row, 5, QTableWidgetItem(product.expiry_date))

        # Tự động điều chỉnh chiều rộng cột
        self.product_table.resizeColumnsToContents()

    def add_product_dialog(self):
        """Dialog thêm sản phẩm"""
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Thêm sản phẩm mới")
        dialog.setGeometry(200, 200, 400, 300)

        form_layout = QFormLayout(dialog)

        # Input fields
        name_input = QLineEdit()
        category_combo = QComboBox()
        for cat_id, cat_name in CATEGORIES.items():
            category_combo.addItem(cat_name, cat_id)

        buy_price = QDoubleSpinBox()
        buy_price.setMaximum(999999)
        sell_price = QDoubleSpinBox()
        sell_price.setMaximum(999999)
        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.currentDate().addDays(30))

        form_layout.addRow("Tên sản phẩm:", name_input)
        form_layout.addRow("Danh mục:", category_combo)
        form_layout.addRow("Giá nhập:", buy_price)
        form_layout.addRow("Giá bán:", sell_price)
        form_layout.addRow("Hạn sử dụng:", expiry_date)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.save_product(
            dialog, name_input.text(), category_combo.currentData(),
            buy_price.value(), sell_price.value(), expiry_date.date().toString("yyyy-MM-dd")
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def save_product(self, dialog, name, category, buy_price, sell_price, expiry_date):
        """Lưu sản phẩm mới"""
        if not name:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên sản phẩm!")
            return

        success, message = ProductController.add_product(
            name, category, buy_price, sell_price, expiry_date
        )

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_product_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def edit_product_dialog(self):
        """Dialog sửa sản phẩm"""
        if self.product_table.currentRow() < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn sản phẩm!")
            return

        product_id = int(self.product_table.item(self.product_table.currentRow(), 0).text())
        product = ProductController.get_product_by_id(product_id)

        if not product:
            QMessageBox.warning(self, "Lỗi", "Sản phẩm không tồn tại!")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("✏️ Sửa sản phẩm")
        dialog.setGeometry(200, 200, 400, 300)

        form_layout = QFormLayout(dialog)

        # Input fields
        name_input = QLineEdit(product.name)
        category_combo = QComboBox()
        for cat_id, cat_name in CATEGORIES.items():
            category_combo.addItem(cat_name, cat_id)
            if cat_id == product.category:
                category_combo.setCurrentIndex(category_combo.count() - 1)

        buy_price = QDoubleSpinBox()
        buy_price.setValue(product.buy_price)
        buy_price.setMaximum(999999)
        sell_price = QDoubleSpinBox()
        sell_price.setValue(product.sell_price)
        sell_price.setMaximum(999999)
        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.fromString(product.expiry_date, "yyyy-MM-dd"))

        form_layout.addRow("Tên sản phẩm:", name_input)
        form_layout.addRow("Danh mục:", category_combo)
        form_layout.addRow("Giá nhập:", buy_price)
        form_layout.addRow("Giá bán:", sell_price)
        form_layout.addRow("Hạn sử dụng:", expiry_date)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.update_product(
            dialog, product_id, name_input.text(), category_combo.currentData(),
            buy_price.value(), sell_price.value(), expiry_date.date().toString("yyyy-MM-dd")
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def update_product(self, dialog, product_id, name, category, buy_price, sell_price, expiry_date):
        """Cập nhật sản phẩm"""
        success, message = ProductController.update_product(
            product_id, name, category, buy_price, sell_price, expiry_date
        )

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_product_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def delete_product_dialog(self):
        """Dialog xóa sản phẩm"""
        if self.product_table.currentRow() < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn sản phẩm!")
            return

        product_id = int(self.product_table.item(self.product_table.currentRow(), 0).text())
        product = ProductController.get_product_by_id(product_id)

        reply = QMessageBox.question(
            self, "Xác nhận",
            f"Bạn chắc chắn muốn xóa sản phẩm '{product.name}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success, message = ProductController.delete_product(product_id)
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.refresh_product_table()
            else:
                QMessageBox.warning(self, "Lỗi", message)

    def create_inventory_tab(self):
        """Tab quản lý kho"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Cảnh báo
        btn_warning = QPushButton("🚨 Kiểm tra cảnh báo")
        btn_warning.clicked.connect(self.show_warnings)
        layout.addWidget(btn_warning)

        # Bảng kho
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(6)
        self.inventory_table.setHorizontalHeaderLabels(
            ["ID", "Sản phẩm", "Số lượng", "Ngày nhập", "Hạn sử dụng", "Trạng thái"]
        )
        layout.addWidget(QLabel("📊 Tồn kho:"))
        layout.addWidget(self.inventory_table)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_add = QPushButton("➕ Nhập hàng")

        btn_refresh.clicked.connect(self.refresh_inventory_table)
        btn_add.clicked.connect(self.add_inventory_dialog)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_add)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Tải dữ liệu ban đầu
        self.refresh_inventory_table()

        return widget

    def refresh_inventory_table(self):
        """Tải lại tồn kho"""
        from models.inventory import InventoryRepository
        from models.product import ProductRepository

        inventory = InventoryRepository.get_all()
        self.inventory_table.setRowCount(0)

        for row, item in enumerate(inventory):
            self.inventory_table.insertRow(row)
            product = ProductRepository.get_by_id(item.product_id)
            product_name = product.name if product else f"ID {item.product_id}"

            status = "✓ OK"
            if item.quantity <= 5:
                status = "⚠️ Hết hàng"

            self.inventory_table.setItem(row, 0, QTableWidgetItem(str(item.id)))
            self.inventory_table.setItem(row, 1, QTableWidgetItem(product_name))
            self.inventory_table.setItem(row, 2, QTableWidgetItem(str(item.quantity)))
            self.inventory_table.setItem(row, 3, QTableWidgetItem(item.entry_date))
            self.inventory_table.setItem(row, 4, QTableWidgetItem(item.expiry_date or "-"))
            self.inventory_table.setItem(row, 5, QTableWidgetItem(status))

        self.inventory_table.resizeColumnsToContents()

    def add_inventory_dialog(self):
        """Dialog nhập hàng"""
        products = ProductController.get_all_products()
        if not products:
            QMessageBox.warning(self, "Lỗi", "Vui lòng thêm sản phẩm trước!")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Nhập hàng")
        dialog.setGeometry(200, 200, 400, 300)

        form_layout = QFormLayout(dialog)

        # Input fields
        product_combo = QComboBox()
        for product in products:
            product_combo.addItem(f"{product.name} (ID: {product.id})", product.id)

        quantity = QSpinBox()
        quantity.setMaximum(999999)
        quantity.setValue(10)

        entry_date = QDateEdit()
        entry_date.setDate(QDate.currentDate())

        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.currentDate().addDays(30))

        form_layout.addRow("Sản phẩm:", product_combo)
        form_layout.addRow("Số lượng:", quantity)
        form_layout.addRow("Ngày nhập:", entry_date)
        form_layout.addRow("Hạn sử dụng:", expiry_date)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.save_inventory(
            dialog, product_combo.currentData(), quantity.value(),
            entry_date.date().toString("yyyy-MM-dd"),
            expiry_date.date().toString("yyyy-MM-dd")
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def save_inventory(self, dialog, product_id, quantity, entry_date, expiry_date):
        """Lưu nhập hàng"""
        success, message = InventoryController.add_inventory(
            product_id, quantity, entry_date, expiry_date
        )

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_inventory_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def show_warnings(self):
        """Hiển thị cảnh báo"""
        low_stocks = InventoryController.check_low_stock()
        expiry_warnings = InventoryController.check_expiry_warnings()

        message = "🚨 CẢNH BÁO KHO\n\n"

        if low_stocks:
            message += "⚠️ HÀNG SẮP HẾT:\n"
            for item in low_stocks:
                message += f"• {item['product'].name}: chỉ còn {item['quantity']} sản phẩm\n"
        else:
            message += "✓ Tất cả sản phẩm còn đủ hàng\n"

        message += "\n"

        if expiry_warnings:
            message += "⏰ HÀNG SẮP HẾT HẠN:\n"
            for item in expiry_warnings:
                if item['status'] == 'expired':
                    message += f"• {item['product'].name}: ĐÃ HẾT HẠN ({item['expiry_date']})\n"
                else:
                    message += f"• {item['product'].name}: hết hạn {item['expiry_date']}\n"
        else:
            message += "✓ Không có sản phẩm sắp hết hạn"

        QMessageBox.information(self, "Cảnh báo kho", message)

    def create_customer_tab(self):
        """Tab quản lý khách hàng"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Bảng khách hàng
        self.customer_table = QTableWidget()
        self.customer_table.setColumnCount(5)
        self.customer_table.setHorizontalHeaderLabels(
            ["ID", "Tài Khoản", "Họ Tên", "Vai Trò", "Ngày Tạo"]
        )
        layout.addWidget(QLabel("👥 Danh sách người dùng hệ thống:"))
        layout.addWidget(self.customer_table)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_add = QPushButton("➕ Thêm")
        btn_view = QPushButton("👁️ Xem chi tiết")

        btn_refresh.clicked.connect(self.refresh_customer_table)
        btn_add.clicked.connect(self.add_customer_dialog)
        btn_view.clicked.connect(self.view_customer_detail)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_view)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Tải dữ liệu ban đầu
        self.refresh_customer_table()

        return widget

    def refresh_customer_table(self):
        """Tải lại danh sách khách hàng"""
        from models.user import UserRepository
        users = UserRepository.get_all()
        self.customer_table.setRowCount(0)

        for row, user in enumerate(users):
            self.customer_table.insertRow(row)

            date_str = user.created_date.split('T')[0] if user.created_date and 'T' in user.created_date else user.created_date
            self.customer_table.setItem(row, 0, QTableWidgetItem(str(user.id)))
            self.customer_table.setItem(row, 1, QTableWidgetItem(user.username))
            self.customer_table.setItem(row, 2, QTableWidgetItem(user.full_name))
            self.customer_table.setItem(row, 3, QTableWidgetItem(user.role))
            self.customer_table.setItem(row, 4, QTableWidgetItem(str(date_str)))

        self.customer_table.resizeColumnsToContents()

    def add_customer_dialog(self):
        """Dialog thêm khách hàng"""
        dialog = QDialog(self)
        dialog.setWindowTitle("➕ Thêm khách hàng")
        dialog.setGeometry(200, 200, 400, 200)

        form_layout = QFormLayout(dialog)

        name_input = QLineEdit()
        phone_input = QLineEdit()

        form_layout.addRow("Tên:", name_input)
        form_layout.addRow("SĐT:", phone_input)

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.save_customer(
            dialog, name_input.text(), phone_input.text()
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def save_customer(self, dialog, name, phone):
        """Lưu khách hàng"""
        if not name or not phone:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ thông tin!")
            return

        success, message = CustomerController.add_customer(name, phone)

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_customer_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def view_customer_detail(self):
        """Xem chi tiết khách hàng"""
        if self.customer_table.currentRow() < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn khách hàng!")
            return

        customer_id = int(self.customer_table.item(self.customer_table.currentRow(), 0).text())
        CustomerController.display_customer_info(customer_id)

    def create_sale_tab(self):
        """Tab bán hàng"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("🛒 Tạo hóa đơn bán hàng"))

        # Bảng sản phẩm trong hóa đơn
        self.sale_table = QTableWidget()
        self.sale_table.setColumnCount(4)
        self.sale_table.setHorizontalHeaderLabels(
            ["Sản phẩm", "Số lượng", "Đơn giá", "Thành tiền"]
        )
        layout.addWidget(QLabel("Sản phẩm trong hóa đơn:"))
        layout.addWidget(self.sale_table)

        # Form nhập
        form_layout = QHBoxLayout()

        self.product_combo = QComboBox()
        self.product_quantity = QSpinBox()
        self.product_quantity.setMinimum(1)

        btn_add_item = QPushButton("Thêm sản phẩm")
        btn_add_item.clicked.connect(self.add_sale_item)

        form_layout.addWidget(QLabel("Sản phẩm:"))
        form_layout.addWidget(self.product_combo)
        form_layout.addWidget(QLabel("Số lượng:"))
        form_layout.addWidget(self.product_quantity)
        form_layout.addWidget(btn_add_item)
        form_layout.addStretch()

        layout.addLayout(form_layout)

        # Thông tin hóa đơn
        info_layout = QHBoxLayout()
        self.customer_phone = QLineEdit()
        self.customer_phone.setPlaceholderText("SĐT khách hàng (Enter để bỏ qua)")
        self.discount_input = QSpinBox()
        self.discount_input.setMaximum(999999)

        info_layout.addWidget(QLabel("SĐT khách:"))
        info_layout.addWidget(self.customer_phone)
        info_layout.addWidget(QLabel("Giảm giá:"))
        info_layout.addWidget(self.discount_input)
        info_layout.addStretch()

        layout.addLayout(info_layout)

        # Nút
        btn_layout = QHBoxLayout()
        btn_create = QPushButton("✓ Hoàn tất bán hàng")
        btn_clear = QPushButton("🔄 Làm mới")

        btn_create.clicked.connect(self.complete_sale)
        btn_clear.clicked.connect(self.clear_sale_form)

        btn_layout.addWidget(btn_create)
        btn_layout.addWidget(btn_clear)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Tải danh sách sản phẩm
        self.refresh_product_combo()

        return widget

    def refresh_product_combo(self):
        """Tải lại combo sản phẩm"""
        products = ProductController.get_all_products()
        self.product_combo.clear()

        for product in products:
            self.product_combo.addItem(f"{product.name}", product.id)

    def add_sale_item(self):
        """Thêm sản phẩm vào hóa đơn"""
        product_id = self.product_combo.currentData()
        quantity = self.product_quantity.value()

        product = ProductController.get_product_by_id(product_id)

        row = self.sale_table.rowCount()
        self.sale_table.insertRow(row)

        total = quantity * product.sell_price

        self.sale_table.setItem(row, 0, QTableWidgetItem(product.name))
        self.sale_table.setItem(row, 1, QTableWidgetItem(str(quantity)))
        self.sale_table.setItem(row, 2, QTableWidgetItem(f"{product.sell_price:,.0f}đ"))
        self.sale_table.setItem(row, 3, QTableWidgetItem(f"{total:,.0f}đ"))

    def complete_sale(self):
        """Hoàn tất bán hàng"""
        if self.sale_table.rowCount() == 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng thêm sản phẩm!")
            return

        items = []
        for row in range(self.sale_table.rowCount()):
            product_name = self.sale_table.item(row, 0).text()
            quantity = int(self.sale_table.item(row, 1).text())

            # Tìm product_id từ tên
            products = ProductController.get_all_products()
            for product in products:
                if product.name == product_name:
                    items.append((product.id, quantity))
                    break

        customer_id = None
        phone = self.customer_phone.text().strip()

        if phone:
            customer = CustomerController.get_customer_by_phone(phone)
            if customer:
                customer_id = customer.id
            else:
                reply = QMessageBox.question(
                    self, "Khách hàng mới",
                    "Khách hàng này chưa tồn tại. Tạo mới?",
                    QMessageBox.Yes | QMessageBox.No
                )
                if reply == QMessageBox.Yes:
                    name, ok = QInputDialog.getText(self, "Tên khách hàng", "Nhập tên:")
                    if ok and name:
                        success, msg = CustomerController.add_customer(name, phone)
                        if success:
                            customer = CustomerController.get_customer_by_phone(phone)
                            customer_id = customer.id

        discount = self.discount_input.value()

        success, message = SaleController.create_sale(items, customer_id, None, discount)

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.clear_sale_form()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def clear_sale_form(self):
        """Xóa form bán hàng"""
        self.sale_table.setRowCount(0)
        self.customer_phone.clear()
        self.discount_input.setValue(0)
        self.product_quantity.setValue(1)

    def create_approval_tab(self):
        """Tab duyệt đơn hàng của User"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("✅ Danh sách đơn hàng chờ duyệt"))

        self.approval_table = QTableWidget()
        self.approval_table.setColumnCount(5)
        self.approval_table.setHorizontalHeaderLabels([
            "Mã Đơn", "Ngày Đặt", "Tổng Tiền", "User ID", "Trạng Thái"
        ])
        self.approval_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.approval_table)

        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_refresh.clicked.connect(self.refresh_approval_table)

        btn_approve = QPushButton("✅ Duyệt")
        btn_approve.setObjectName("btnApprove")
        btn_approve.clicked.connect(self.approve_sale_action)

        btn_reject = QPushButton("❌ Từ Chối")
        btn_reject.setObjectName("btnReject")
        btn_reject.clicked.connect(self.reject_sale_action)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_approve)
        btn_layout.addWidget(btn_reject)
        layout.addLayout(btn_layout)

        self.refresh_approval_table()
        return widget

    def refresh_approval_table(self):
        """Làm mới danh sách đơn chờ duyệt"""
        sales = SaleController.get_all_sales()
        # Lọc ra những đơn pending
        pending_sales = [s for s in sales if s.status == 'pending']
        
        self.approval_table.setRowCount(0)
        for row, sale in enumerate(pending_sales):
            self.approval_table.insertRow(row)
            self.approval_table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
            self.approval_table.setItem(row, 1, QTableWidgetItem(sale.sale_date.split('.')[0]))
            self.approval_table.setItem(row, 2, QTableWidgetItem(f"{sale.total_amount:,.0f}đ"))
            self.approval_table.setItem(row, 3, QTableWidgetItem(str(sale.user_id)))
            self.approval_table.setItem(row, 4, QTableWidgetItem("⏳ Chờ duyệt"))

    def approve_sale_action(self):
        curr_row = self.approval_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn đơn hàng để duyệt!")
            return
            
        sale_id = int(self.approval_table.item(curr_row, 0).text())
        success, msg = SaleController.approve_sale(sale_id)
        if success:
            QMessageBox.information(self, "Thành công", msg)
            self.refresh_approval_table()
        else:
            QMessageBox.warning(self, "Lỗi", msg)

    def reject_sale_action(self):
        curr_row = self.approval_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn đơn hàng để từ chối!")
            return
            
        sale_id = int(self.approval_table.item(curr_row, 0).text())
        confirm = QMessageBox.question(self, "Xác nhận", f"Từ chối đơn {sale_id} và hoàn lại kho hàng?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            success, msg = SaleController.cancel_sale(sale_id)
            if success:
                QMessageBox.information(self, "Thành công", msg)
                self.refresh_approval_table()
            else:
                QMessageBox.warning(self, "Lỗi", msg)

    def create_report_tab(self):
        """Tab báo cáo & thống kê"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Chọn loại báo cáo
        btn_layout = QHBoxLayout()

        btn_daily = QPushButton("📈 Doanh thu ngày")
        btn_monthly = QPushButton("📅 Doanh thu tháng")
        btn_best = QPushButton("🔥 Sản phẩm bán chạy")
        btn_profit = QPushButton("💰 Lợi nhuận")

        btn_daily.clicked.connect(self.show_daily_report)
        btn_monthly.clicked.connect(self.show_monthly_report)
        btn_best.clicked.connect(self.show_best_selling)
        btn_profit.clicked.connect(self.show_profit_report)

        btn_layout.addWidget(btn_daily)
        btn_layout.addWidget(btn_monthly)
        btn_layout.addWidget(btn_best)
        btn_layout.addWidget(btn_profit)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Bảng báo cáo
        self.report_table = QTableWidget()
        layout.addWidget(self.report_table)

        return widget

    def show_daily_report(self):
        """Hiển thị báo cáo ngày"""
        date_str, ok = QInputDialog.getText(
            self, "Nhập ngày", "Ngày (YYYY-MM-DD) [hôm nay]:",
            text=datetime.now().strftime("%Y-%m-%d")
        )

        if ok:
            revenue = ReportController.get_daily_revenue(date_str)
            self.report_table.setRowCount(0)
            self.report_table.setColumnCount(2)
            self.report_table.setHorizontalHeaderLabels(["Chỉ số", "Giá trị"])

            row = 0
            self.report_table.insertRow(row)
            self.report_table.setItem(row, 0, QTableWidgetItem("Tổng doanh thu"))
            self.report_table.setItem(row, 1, QTableWidgetItem(f"{revenue:,.0f}đ"))

            QMessageBox.information(self, "Báo cáo ngày", f"Doanh thu: {revenue:,.0f}đ")

    def show_monthly_report(self):
        """Hiển thị báo cáo tháng"""
        year, ok = QInputDialog.getInt(self, "Năm", "Năm:", datetime.now().year, 2000, 2100)
        if not ok:
            return

        month, ok = QInputDialog.getInt(self, "Tháng", "Tháng:", datetime.now().month, 1, 12)
        if not ok:
            return

        profit_data = ReportController.get_profit(
            f"{year}-{month:02d}-01",
            f"{year}-{month:02d}-31"
        )

        message = f"""
        Báo cáo tháng {month}/{year}
        
        Tổng doanh thu: {profit_data['revenue']:,.0f}đ
        Tổng chi phí: {profit_data['cost']:,.0f}đ
        Lợi nhuận: {profit_data['profit']:,.0f}đ
        Tỷ suất lợi nhuận: {profit_data['profit_rate']:.2f}%
        """

        QMessageBox.information(self, "Báo cáo tháng", message)

    def show_best_selling(self):
        """Hiển thị sản phẩm bán chạy"""
        start_date, ok = QInputDialog.getText(self, "Từ ngày", "Từ ngày (YYYY-MM-DD):")
        if not ok:
            return

        end_date, ok = QInputDialog.getText(self, "Đến ngày", "Đến ngày (YYYY-MM-DD):")
        if not ok:
            return

        products = ReportController.get_best_selling_products(start_date, end_date)

        self.report_table.setRowCount(0)
        self.report_table.setColumnCount(4)
        self.report_table.setHorizontalHeaderLabels(
            ["Sản phẩm", "Số lượng", "Doanh thu", "Giá bán"]
        )

        for row, item in enumerate(products):
            self.report_table.insertRow(row)
            self.report_table.setItem(row, 0, QTableWidgetItem(item['product'].name))
            self.report_table.setItem(row, 1, QTableWidgetItem(str(item['quantity'])))
            self.report_table.setItem(row, 2, QTableWidgetItem(f"{item['revenue']:,.0f}đ"))
            self.report_table.setItem(row, 3, QTableWidgetItem(f"{item['product'].sell_price:,.0f}đ"))

        self.report_table.resizeColumnsToContents()

    def show_profit_report(self):
        """Hiển thị báo cáo lợi nhuận"""
        start_date, ok = QInputDialog.getText(self, "Từ ngày", "Từ ngày (YYYY-MM-DD):")
        if not ok:
            return

        end_date, ok = QInputDialog.getText(self, "Đến ngày", "Đến ngày (YYYY-MM-DD):")
        if not ok:
            return

        profit_data = ReportController.get_profit(start_date, end_date)

        message = f"""
        Báo cáo lợi nhuận ({start_date} đến {end_date})
        
        Tổng doanh thu: {profit_data['revenue']:,.0f}đ
        Tổng chi phí: {profit_data['cost']:,.0f}đ
        Lợi nhuận: {profit_data['profit']:,.0f}đ
        Tỷ suất lợi nhuận: {profit_data['profit_rate']:.2f}%
        """

        QMessageBox.information(self, "Báo cáo lợi nhuận", message)

from views.login_view import LoginWindow

class AppController:
    """Điều khiển luồng hiển thị giao diện"""
    def __init__(self):
        self.login_window = LoginWindow()
        self.main_window = None
        self.login_window.login_successful.connect(self.show_main_window)

    def start(self):
        self.login_window.show()

    def show_main_window(self, user):
        self.login_window.close()
        if user.role == 'user':
            self.main_window = StoreWindow(user)
            self.main_window.show()
            return
        self.login_window.close()
        self.main_window = MainWindow()
        self.main_window.statusBar.showMessage(f"Xin chào, {user.full_name} ({user.role})")
        self.main_window.show()

def main():
    """Hàm chính"""
    app = QApplication(sys.argv)

    controller = AppController()
    controller.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
