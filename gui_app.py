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
from PySide6.QtCore import Qt, QDate, Signal
from PySide6.QtGui import QIcon, QFont, QColor

from controllers.product_controller import ProductController
from controllers.inventory_controller import InventoryController
from controllers.customer_controller import CustomerController
from controllers.sale_controller import SaleController
from controllers.report_controller import ReportController
from controllers.category_controller import CategoryController
from views.store_window import StoreWindow


class MainWindow(QMainWindow):
    """Cửa sổ chính của ứng dụng"""
    logout_requested = Signal()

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

        # Header (Tiêu đề + Đăng xuất)
        header_layout = QHBoxLayout()
        title = QLabel("🛍️ HỆ THỐNG QUẢN LÝ BÁN ĐỒ ĂN VẶT")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title, 9)

        btn_logout = QPushButton("👋 Đăng xuất")
        btn_logout.setObjectName("btnLogout")
        btn_logout.clicked.connect(self.logout)
        header_layout.addWidget(btn_logout, 1)
        
        layout.addLayout(header_layout)

        # Tab widget
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # Tạo các tab
        self.tabs.addTab(self.create_product_tab(), "📦 Sản phẩm")
        self.tabs.addTab(self.create_inventory_tab(), "🏪 Kho hàng")
        self.tabs.addTab(self.create_customer_tab(), "👥 Khách hàng")
        self.tabs.addTab(self.create_invoice_tab(), "🧾 Hóa đơn")

        self.tabs.addTab(self.create_approval_tab(), "✅ Duyệt Đơn")
        self.tabs.addTab(self.create_category_tab(), "📁 Danh mục")
        self.tabs.addTab(self.create_report_tab(), "📊 Báo cáo")

        # Status bar
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage("Sẵn sàng")

    def logout(self):
        """Đăng xuất"""
        self.logout_requested.emit()
        self.close()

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

        # Filter danh mục
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Lọc theo danh mục:"))
        self.admin_category_filter = QComboBox()
        self.admin_category_filter.addItem("Tất cả", None)
        categories = CategoryController.get_all_categories()
        for cat in categories:
            self.admin_category_filter.addItem(cat.name, cat.id)
        self.admin_category_filter.currentIndexChanged.connect(self.refresh_product_table)
        filter_layout.addWidget(self.admin_category_filter)
        filter_layout.addStretch()
        layout.addLayout(filter_layout)

        layout.addLayout(btn_layout)

        # Tải dữ liệu ban đầu
        self.refresh_product_table()

        return widget

    def refresh_product_table(self):
        """Tải lại danh sách sản phẩm"""
        products = ProductController.get_all_products()
        
        if hasattr(self, 'admin_category_filter'):
            selected = self.admin_category_filter.currentData()
            if selected:
                products = [p for p in products if str(p.category) == str(selected)]

        self.product_table.setRowCount(0)

        for row, product in enumerate(products):
            self.product_table.insertRow(row)
            category = CategoryController.get_category_by_id(product.category)
            category_name = category.name if category else "Khác"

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
        dialog.setGeometry(200, 200, 400, 350)

        form_layout = QFormLayout(dialog)

        # Input fields
        name_input = QLineEdit()
        category_combo = QComboBox()
        categories = CategoryController.get_all_categories()
        for cat in categories:
            category_combo.addItem(cat.name, cat.id)

        buy_price = QDoubleSpinBox()
        buy_price.setMaximum(9999999)
        buy_price.setRange(0, 9999999)
        sell_price = QDoubleSpinBox()
        sell_price.setMaximum(9999999)
        sell_price.setRange(0, 9999999)
        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.currentDate().addDays(30))

        self.lbl_img_path = QLabel("Chưa chọn ảnh")
        btn_select_img = QPushButton("🖼️ Chọn ảnh")
        btn_select_img.clicked.connect(lambda: self.select_image_for_dialog(self.lbl_img_path))

        form_layout.addRow("Tên sản phẩm:", name_input)
        form_layout.addRow("Danh mục:", category_combo)
        form_layout.addRow("Giá nhập:", buy_price)
        form_layout.addRow("Giá bán:", sell_price)
        form_layout.addRow("Hạn sử dụng:", expiry_date)
        form_layout.addRow("Hình ảnh:", btn_select_img)
        form_layout.addRow("", self.lbl_img_path)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.save_product(
            dialog, name_input.text(), category_combo.currentData(),
            buy_price.value(), sell_price.value(), expiry_date.date().toString("yyyy-MM-dd"),
            self.lbl_img_path.text() if self.lbl_img_path.text() != "Chưa chọn ảnh" else None
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def save_product(self, dialog, name, category, buy_price, sell_price, expiry_date, image_path=None):
        """Lưu sản phẩm mới"""
        if not name:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập tên sản phẩm!")
            return

        success, message = ProductController.add_product(
            name, category, buy_price, sell_price, expiry_date, image_path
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
        categories = CategoryController.get_all_categories()
        for cat in categories:
            category_combo.addItem(cat.name, cat.id)
            if str(cat.id) == str(product.category):
                category_combo.setCurrentIndex(category_combo.count() - 1)

        buy_price = QDoubleSpinBox()
        buy_price.setRange(0, 9999999)
        buy_price.setValue(product.buy_price)
        
        sell_price = QDoubleSpinBox()
        sell_price.setRange(0, 9999999)
        sell_price.setValue(product.sell_price)
        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.fromString(product.expiry_date, "yyyy-MM-dd"))

        self.lbl_edit_img_path = QLabel(product.image_path if product.image_path else "Chưa chọn ảnh")
        btn_select_img = QPushButton("🖼️ Chọn ảnh")
        btn_select_img.clicked.connect(lambda: self.select_image_for_dialog(self.lbl_edit_img_path))

        form_layout.addRow("Tên sản phẩm:", name_input)
        form_layout.addRow("Danh mục:", category_combo)
        form_layout.addRow("Giá nhập:", buy_price)
        form_layout.addRow("Giá bán:", sell_price)
        form_layout.addRow("Hạn sử dụng:", expiry_date)
        form_layout.addRow("Hình ảnh:", btn_select_img)
        form_layout.addRow("", self.lbl_edit_img_path)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.update_product(
            dialog, product_id, name_input.text(), category_combo.currentData(),
            buy_price.value(), sell_price.value(), expiry_date.date().toString("yyyy-MM-dd"),
            self.lbl_edit_img_path.text() if self.lbl_edit_img_path.text() != "Chưa chọn ảnh" else None
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def update_product(self, dialog, product_id, name, category, buy_price, sell_price, expiry_date, image_path=None):
        """Cập nhật sản phẩm"""
        success, message = ProductController.update_product(
            product_id, name, category, buy_price, sell_price, expiry_date, image_path
        )

        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_product_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def select_image_for_dialog(self, label_target):
        """Mở hộp thoại chọn ảnh và cập nhật label hiển thị đường dẫn"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Chọn ảnh sản phẩm", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if file_path:
            label_target.setText(file_path)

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
        btn_add_product = QPushButton("📦 Thêm SP mới")
        btn_edit = QPushButton("✏️ Sửa")
        btn_delete = QPushButton("❌ Xóa")

        btn_refresh.clicked.connect(self.refresh_inventory_table)
        btn_add.clicked.connect(self.add_inventory_dialog)
        btn_add_product.clicked.connect(self.add_product_dialog)
        btn_edit.clicked.connect(self.edit_inventory_dialog)
        btn_delete.clicked.connect(self.delete_inventory_action)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_add_product)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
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

        # Layout chọn sản phẩm kèm nút thêm nhanh
        prod_layout = QHBoxLayout()
        self.inv_product_combo = QComboBox() # Lưu thành thuộc tính để dễ refresh
        self.refresh_inv_product_combo()
        
        btn_quick_add = QPushButton("+")
        btn_quick_add.setFixedWidth(30)
        btn_quick_add.setToolTip("Thêm sản phẩm mới")
        btn_quick_add.clicked.connect(self.quick_add_product)
        
        prod_layout.addWidget(self.inv_product_combo)
        prod_layout.addWidget(btn_quick_add)

        quantity = QSpinBox()
        quantity.setMaximum(999999)
        quantity.setValue(10)

        entry_date = QDateEdit()
        entry_date.setDate(QDate.currentDate())

        expiry_date = QDateEdit()
        expiry_date.setDate(QDate.currentDate().addDays(30))

        form_layout.addRow("Sản phẩm:", prod_layout)
        form_layout.addRow("Số lượng:", quantity)
        form_layout.addRow("Ngày nhập:", entry_date)
        form_layout.addRow("Hạn sử dụng:", expiry_date)

        # Nút
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(lambda: self.save_inventory(
            dialog, self.inv_product_combo.currentData(), quantity.value(),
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

    def refresh_inv_product_combo(self):
        """Làm mới danh sách sản phẩm trong combo box của inventory dialog"""
        if hasattr(self, 'inv_product_combo'):
            self.inv_product_combo.clear()
            products = ProductController.get_all_products()
            for product in products:
                self.inv_product_combo.addItem(f"{product.name} (ID: {product.id})", product.id)

    def quick_add_product(self):
        """Thêm nhanh sản phẩm và cập nhật combo box"""
        self.add_product_dialog()
        self.refresh_inv_product_combo()

    def edit_inventory_dialog(self):
        """Dialog sửa mục kho"""
        curr_row = self.inventory_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn mục kho cần sửa!")
            return

        inventory_id = int(self.inventory_table.item(curr_row, 0).text())
        from models.inventory import InventoryRepository
        item = InventoryRepository.get_by_id(inventory_id)
        if not item:
            return

        products = ProductController.get_all_products()
        dialog = QDialog(self)
        dialog.setWindowTitle("✏️ Sửa mục kho")
        dialog.setGeometry(200, 200, 400, 300)

        form_layout = QFormLayout(dialog)

        # Input fields
        product_combo = QComboBox()
        for product in products:
            product_combo.addItem(f"{product.name} (ID: {product.id})", product.id)
            if product.id == item.product_id:
                product_combo.setCurrentIndex(product_combo.count() - 1)

        quantity = QSpinBox()
        quantity.setMaximum(999999)
        quantity.setValue(item.quantity)

        entry_date = QDateEdit()
        entry_date.setDate(QDate.fromString(item.entry_date, "yyyy-MM-dd"))

        expiry_date = QDateEdit()
        if item.expiry_date:
            expiry_date.setDate(QDate.fromString(item.expiry_date, "yyyy-MM-dd"))
        else:
            expiry_date.setDate(QDate.currentDate().addDays(30))

        form_layout.addRow("Sản phẩm:", product_combo)
        form_layout.addRow("Số lượng:", quantity)
        form_layout.addRow("Ngày nhập:", entry_date)
        form_layout.addRow("Hạn sử dụng:", expiry_date)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(lambda: self.save_edit_inventory(
            dialog, inventory_id, product_combo.currentData(), quantity.value(),
            entry_date.date().toString("yyyy-MM-dd"),
            expiry_date.date().toString("yyyy-MM-dd")
        ))
        buttons.rejected.connect(dialog.reject)
        form_layout.addRow(buttons)

        dialog.exec()

    def save_edit_inventory(self, dialog, inventory_id, product_id, quantity, entry_date, expiry_date):
        """Lưu sửa đổi mục kho"""
        success, message = InventoryController.update_inventory(
            inventory_id, product_id, quantity, entry_date, expiry_date
        )
        if success:
            QMessageBox.information(self, "Thành công", message)
            self.refresh_inventory_table()
            dialog.accept()
        else:
            QMessageBox.warning(self, "Lỗi", message)

    def delete_inventory_action(self):
        """Xóa mục kho"""
        curr_row = self.inventory_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn mục kho cần xóa!")
            return

        inventory_id = int(self.inventory_table.item(curr_row, 0).text())
        reply = QMessageBox.question(self, "Xác nhận", "Bạn chắc chắn muốn xóa mục kho này?", QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            success, message = InventoryController.delete_inventory(inventory_id)
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.refresh_inventory_table()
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

        self.btn_complete = QPushButton("🏁 Hoàn thành")
        self.btn_complete.setObjectName("btnComplete")
        self.btn_complete.clicked.connect(self.complete_sale_action)

        btn_reject = QPushButton("❌ Từ Chối/Hủy")
        btn_reject.setObjectName("btnReject")
        btn_reject.clicked.connect(self.reject_sale_action)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_approve)
        btn_layout.addWidget(self.btn_complete)
        btn_layout.addWidget(btn_reject)
        layout.addLayout(btn_layout)

        self.refresh_approval_table()
        return widget

    def refresh_approval_table(self):
        """Làm mới danh sách đơn chờ duyệt và đơn đã duyệt"""
        sales = SaleController.get_all_sales()
        # Lọc ra những đơn pending và approved
        active_sales = [s for s in sales if s.status in ['pending', 'approved']]
        
        self.approval_table.setRowCount(0)
        for row, sale in enumerate(active_sales):
            self.approval_table.insertRow(row)
            self.approval_table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
            self.approval_table.setItem(row, 1, QTableWidgetItem(sale.sale_date.split('.')[0]))
            self.approval_table.setItem(row, 2, QTableWidgetItem(f"{sale.total_amount:,.0f}đ"))
            self.approval_table.setItem(row, 3, QTableWidgetItem(str(sale.user_id)))
            
            status_text = "⏳ Chờ duyệt" if sale.status == 'pending' else "✅ Đã duyệt"
            status_item = QTableWidgetItem(status_text)
            if sale.status == 'approved':
                status_item.setForeground(QColor(39, 174, 96))
            self.approval_table.setItem(row, 4, status_item)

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

    def complete_sale_action(self):
        """Hoàn thành đơn hàng"""
        curr_row = self.approval_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn đơn hàng!")
            return
            
        status = self.approval_table.item(curr_row, 4).text()
        if "Chờ duyệt" in status:
            QMessageBox.warning(self, "Thông báo", "Đơn hàng này cần được 'Duyệt' trước khi 'Hoàn thành'!")
            return

        sale_id = int(self.approval_table.item(curr_row, 0).text())
        success, msg = SaleController.complete_sale_status(sale_id)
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

    def create_category_tab(self):
        """Tab quản lý danh mục"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Bảng danh mục
        self.category_table = QTableWidget()
        self.category_table.setColumnCount(2)
        self.category_table.setHorizontalHeaderLabels(["ID", "Tên Danh Mục"])
        self.category_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(QLabel("📁 Danh sách danh mục:"))
        layout.addWidget(self.category_table)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_add = QPushButton("➕ Thêm")
        btn_edit = QPushButton("✏️ Sửa")
        btn_delete = QPushButton("❌ Xóa")

        btn_refresh.clicked.connect(self.refresh_category_table)
        btn_add.clicked.connect(self.add_category_dialog)
        btn_edit.clicked.connect(self.edit_category_dialog)
        btn_delete.clicked.connect(self.delete_category_dialog)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_edit)
        btn_layout.addWidget(btn_delete)
        btn_layout.addStretch()

        layout.addLayout(btn_layout)

        # Tải dữ liệu ban đầu
        self.refresh_category_table()

        return widget

    def refresh_category_table(self):
        """Tải lại danh sách danh mục"""
        categories = CategoryController.get_all_categories()
        self.category_table.setRowCount(0)

        for row, cat in enumerate(categories):
            self.category_table.insertRow(row)
            self.category_table.setItem(row, 0, QTableWidgetItem(str(cat.id)))
            self.category_table.setItem(row, 1, QTableWidgetItem(cat.name))

        # Cập nhật filter ở tab sản phẩm nếu tồn tại
        if hasattr(self, 'admin_category_filter'):
            current_id = self.admin_category_filter.currentData()
            self.admin_category_filter.blockSignals(True)
            self.admin_category_filter.clear()
            self.admin_category_filter.addItem("Tất cả", None)
            for cat in categories:
                self.admin_category_filter.addItem(cat.name, cat.id)
            
            # Khôi phục lại lựa chọn cũ nếu còn tồn tại
            index = self.admin_category_filter.findData(current_id)
            if index >= 0:
                self.admin_category_filter.setCurrentIndex(index)
            self.admin_category_filter.blockSignals(False)

    def add_category_dialog(self):
        """Dialog thêm danh mục"""
        name, ok = QInputDialog.getText(self, "➕ Thêm danh mục", "Tên danh mục mới:")
        if ok and name:
            success, message = CategoryController.add_category(name)
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.refresh_category_table()
            else:
                QMessageBox.warning(self, "Lỗi", message)

    def edit_category_dialog(self):
        """Dialog sửa danh mục"""
        curr_row = self.category_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn danh mục!")
            return

        cat_id = int(self.category_table.item(curr_row, 0).text())
        old_name = self.category_table.item(curr_row, 1).text()

        new_name, ok = QInputDialog.getText(self, "✏️ Sửa danh mục", "Tên danh mục:", text=old_name)
        if ok and new_name and new_name != old_name:
            success, message = CategoryController.update_category(cat_id, new_name)
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.refresh_category_table()
                self.refresh_product_table()
            else:
                QMessageBox.warning(self, "Lỗi", message)

    def delete_category_dialog(self):
        """Dialog xóa danh mục"""
        curr_row = self.category_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn danh mục!")
            return

        cat_id = int(self.category_table.item(curr_row, 0).text())
        cat_name = self.category_table.item(curr_row, 1).text()

        reply = QMessageBox.question(
            self, "Xác nhận",
            f"Bạn có chắc chắn muốn xóa danh mục '{cat_name}'?\nLưu ý: Không thể xóa nếu có sản phẩm thuộc danh mục này.",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            success, message = CategoryController.delete_category(cat_id)
            if success:
                QMessageBox.information(self, "Thành công", message)
                self.refresh_category_table()
            else:
                QMessageBox.warning(self, "Lỗi", message)

    def create_invoice_tab(self):
        """Tab quản lý hóa đơn"""
        widget = QWidget()
        layout = QVBoxLayout(widget)

        layout.addWidget(QLabel("🧾 Danh sách hóa đơn bán hàng:"))

        # Bảng hóa đơn
        self.invoice_table = QTableWidget()
        self.invoice_table.setColumnCount(7)
        self.invoice_table.setHorizontalHeaderLabels([
            "Mã HĐ", "Ngày Bán", "Khách Hàng", "Nhân Viên", "Tổng Tiền", "Giảm Giá", "Trạng Thái"
        ])
        self.invoice_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.invoice_table.doubleClicked.connect(self.view_invoice_details)
        layout.addWidget(self.invoice_table)

        # Nút điều khiển
        btn_layout = QHBoxLayout()
        btn_refresh = QPushButton("🔄 Tải lại")
        btn_view = QPushButton("👁️ Xem chi tiết")

        btn_refresh.clicked.connect(self.refresh_invoice_table)
        btn_view.clicked.connect(self.view_invoice_details)

        btn_layout.addWidget(btn_refresh)
        btn_layout.addWidget(btn_view)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        self.refresh_invoice_table()
        return widget

    def refresh_invoice_table(self):
        """Tải lại danh sách hóa đơn"""
        sales = SaleController.get_all_sales()
        self.invoice_table.setRowCount(0)

        for row, sale in enumerate(sales):
            self.invoice_table.insertRow(row)
            
            # Lấy tên khách hàng
            customer_name = "Khách vãng lai"
            if sale.customer_id:
                from models.customer import CustomerRepository
                customer = CustomerRepository.get_by_id(sale.customer_id)
                if customer:
                    customer_name = customer.name

            # Lấy tên nhân viên
            employee_name = "N/A"
            if sale.employee_id:
                from models.employee import EmployeeRepository
                emp = EmployeeRepository.get_by_id(sale.employee_id)
                if emp:
                    employee_name = emp.name
            elif sale.user_id:
                from models.user import UserRepository
                user = UserRepository.get_by_id(sale.user_id)
                if user:
                    employee_name = f"User: {user.username}"

            # Format ngày
            date_str = sale.sale_date.split('.')[0].replace('T', ' ') if sale.sale_date else "N/A"

            # Map trạng thái
            status_text = sale.status
            if status_text == 'pending': status_text = "⏳ Chờ duyệt"
            elif status_text == 'approved': status_text = "✅ Đã duyệt"
            elif status_text == 'completed': status_text = "✅ Hoàn thành"
            elif status_text == 'cancelled': status_text = "❌ Đã hủy"

            self.invoice_table.setItem(row, 0, QTableWidgetItem(str(sale.id)))
            self.invoice_table.setItem(row, 1, QTableWidgetItem(date_str))
            self.invoice_table.setItem(row, 2, QTableWidgetItem(customer_name))
            self.invoice_table.setItem(row, 3, QTableWidgetItem(employee_name))
            self.invoice_table.setItem(row, 4, QTableWidgetItem(f"{sale.total_amount:,.0f}đ"))
            self.invoice_table.setItem(row, 5, QTableWidgetItem(f"{sale.discount:,.0f}đ"))
            self.invoice_table.setItem(row, 6, QTableWidgetItem(status_text))

    def view_invoice_details(self):
        """Hiển thị chi tiết hóa đơn trong dialog"""
        curr_row = self.invoice_table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Lỗi", "Vui lòng chọn hóa đơn để xem!")
            return

        sale_id = int(self.invoice_table.item(curr_row, 0).text())
        sale = SaleController.get_sale_by_id(sale_id)
        
        if not sale:
            QMessageBox.warning(self, "Lỗi", "Không tìm thấy thông tin hóa đơn!")
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(f"📄 Chi tiết hóa đơn #{sale.id}")
        dialog.setMinimumSize(600, 400)
        
        layout = QVBoxLayout(dialog)
        
        # Thông tin chung
        info_layout = QFormLayout()
        info_layout.addRow("Mã hóa đơn:", QLabel(str(sale.id)))
        info_layout.addRow("Ngày bán:", QLabel(sale.sale_date.replace('T', ' ').split('.')[0]))
        
        # Bảng sản phẩm
        item_table = QTableWidget()
        item_table.setColumnCount(4)
        item_table.setHorizontalHeaderLabels(["Sản phẩm", "Số lượng", "Đơn giá", "Thành tiền"])
        item_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        total_before_discount = 0
        for row, item in enumerate(sale.items):
            item_table.insertRow(row)
            from models.product import ProductRepository
            product = ProductRepository.get_by_id(item.product_id)
            product_name = product.name if product else f"ID {item.product_id}"
            
            line_total = item.quantity * item.price
            total_before_discount += line_total
            
            item_table.setItem(row, 0, QTableWidgetItem(product_name))
            item_table.setItem(row, 1, QTableWidgetItem(str(item.quantity)))
            item_table.setItem(row, 2, QTableWidgetItem(f"{item.price:,.0f}đ"))
            item_table.setItem(row, 3, QTableWidgetItem(f"{line_total:,.0f}đ"))
            
        layout.addLayout(info_layout)
        layout.addWidget(item_table)
        
        # Tổng kết
        summary_layout = QVBoxLayout()
        summary_layout.addWidget(QLabel(f"<b>Tổng tiền hàng:</b> {total_before_discount:,.0f}đ"))
        summary_layout.addWidget(QLabel(f"<b>Giảm giá:</b> -{sale.discount:,.0f}đ"))
        summary_layout.addWidget(QLabel(f"<b><font size='4' color='blue'>THÀNH TIỀN: {sale.total_amount:,.0f}đ</font></b>"))
        summary_layout.setAlignment(Qt.AlignRight)
        layout.addLayout(summary_layout)
        
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(btn_close)
        
        dialog.exec()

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
            self.main_window.logout_requested.connect(self.handle_logout)
            self.main_window.show()
            return
        
        self.main_window = MainWindow()
        self.main_window.logout_requested.connect(self.handle_logout)
        self.main_window.statusBar.showMessage(f"Xin chào, {user.full_name} ({user.role})")
        self.main_window.show()

    def handle_logout(self):
        """Xử lý đăng xuất"""
        if self.main_window:
            self.main_window.close()
            self.main_window = None
        
        # Khởi tạo lại login window
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.show_main_window)
        self.login_window.show()

def main():
    """Hàm chính"""
    app = QApplication(sys.argv)

    controller = AppController()
    controller.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
