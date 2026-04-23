"""Giao diện dành riêng cho khách hàng (User Store)"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTabWidget, QPushButton, QLabel,
    QTableWidget, QTableWidgetItem, QSpinBox, QMessageBox, QHeaderView, QMainWindow, 
    QComboBox, QLineEdit, QFormLayout, QCheckBox, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QColor

from controllers.product_controller import ProductController
from controllers.sale_controller import SaleController
from controllers.inventory_controller import InventoryController
from controllers.category_controller import CategoryController

class StoreWindow(QMainWindow):
    """Cửa sổ mua hàng dành cho User"""
    logout_requested = Signal()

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
        self.tabs.addTab(self.create_profile_tab(), "👤 Thông Tin Cá Nhân")

        # Nút Đăng xuất
        btn_logout = QPushButton("👋 Đăng Xuất")
        btn_logout.setObjectName("btnLogout")
        btn_logout.clicked.connect(self.logout)
        layout.addWidget(btn_logout, alignment=Qt.AlignRight)

    def logout(self):
        """Đăng xuất khỏi hệ thống"""
        self.logout_requested.emit()
        self.close()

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
        
        # Filter danh mục
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Danh mục:"))
        self.category_filter = QComboBox()
        self.category_filter.addItem("Tất cả", None)
        categories = CategoryController.get_all_categories()
        for cat in categories:
            self.category_filter.addItem(cat.name, cat.id)
        self.category_filter.currentIndexChanged.connect(self.refresh_products)
        filter_layout.addWidget(self.category_filter)
        left_layout.addLayout(filter_layout)

        left_layout.addWidget(QLabel("📦 Sản Phẩm Hiện Có"))
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(5)
        self.product_table.setHorizontalHeaderLabels(["Ảnh", "Tên Sản Phẩm", "Danh Mục", "Giá Bán", "Hành động"])
        self.product_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.product_table.verticalHeader().setDefaultSectionSize(60) # Tăng chiều cao hàng để hiện ảnh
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
        self.cart_table.setHorizontalHeaderLabels(["ID", "Tên", "Số lượng", "Thành tiền"])
        self.cart_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        right_layout.addWidget(self.cart_table)

        self.lbl_total = QLabel("Tổng cộng: 0đ")
        self.lbl_total.setFont(QFont("Arial", 12, QFont.Bold))
        self.lbl_total.setObjectName("lblTotal")
        right_layout.addWidget(self.lbl_total)

        # Sử dụng điểm
        points_layout = QHBoxLayout()
        self.chk_use_points = QCheckBox("Dùng điểm tích lũy")
        self.chk_use_points.stateChanged.connect(self.update_total_price)
        self.lbl_available_points = QLabel("(Đang tải...)")
        points_layout.addWidget(self.chk_use_points)
        points_layout.addWidget(self.lbl_available_points)
        right_layout.addLayout(points_layout)

        self.spn_points = QSpinBox()
        self.spn_points.setEnabled(False)
        self.spn_points.valueChanged.connect(self.update_total_price)
        self.chk_use_points.toggled.connect(self.spn_points.setEnabled)
        right_layout.addWidget(self.spn_points)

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
        
        if hasattr(self, 'category_filter'):
            selected_category = self.category_filter.currentData()
            if selected_category:
                products = [p for p in products if str(p.category) == str(selected_category)]
                
        self.product_table.setRowCount(0)

        for row, prod in enumerate(products):
            self.product_table.insertRow(row)
            category = CategoryController.get_category_by_id(prod.category)
            category_name = category.name if category else "Khác"
            
            # Hiển thị Ảnh
            img_label = QLabel()
            img_label.setAlignment(Qt.AlignCenter)
            if prod.image_path:
                from PySide6.QtGui import QPixmap
                pixmap = QPixmap(prod.image_path)
                if not pixmap.isNull():
                    # Scale ảnh cho vừa ô
                    img_label.setPixmap(pixmap.scaled(50, 50, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                else:
                    img_label.setText("🖼️")
            else:
                img_label.setText("🖼️")
            self.product_table.setCellWidget(row, 0, img_label)
            
            # Lưu ID sản phẩm vào UserRole của cột Tên để các hàm khác vẫn lấy được ID
            name_item = QTableWidgetItem(prod.name)
            name_item.setData(Qt.UserRole, prod.id)
            self.product_table.setItem(row, 1, name_item)
            
            self.product_table.setItem(row, 2, QTableWidgetItem(category_name))
            self.product_table.setItem(row, 3, QTableWidgetItem(f"{prod.sell_price:,.0f}đ"))
            
            # Button Add to cart
            btn_add = QPushButton("Thêm vào giỏ")
            btn_add.clicked.connect(lambda checked, p=prod: self.add_to_cart(p))
            self.product_table.setCellWidget(row, 4, btn_add)

        self.product_table.resizeColumnsToContents()

    def add_to_cart(self, product):
        # Kiểm tra xem sản phẩm đã có trong giỏ chưa
        for row in range(self.cart_table.rowCount()):
            if self.cart_table.item(row, 0).text() == str(product.id):
                current_qty = int(self.cart_table.item(row, 0).data(Qt.UserRole) or 1)
                new_qty = current_qty + 1
                self.update_cart_row_qty(row, new_qty, product.sell_price)
                return

        # Nếu chưa có, thêm dòng mới
        row = self.cart_table.rowCount()
        self.cart_table.insertRow(row)
        
        # Cột ID (Ẩn dữ liệu thực trong ID item)
        id_item = QTableWidgetItem(str(product.id))
        id_item.setData(Qt.UserRole, 1) # Dùng UserRole để lưu số lượng hiện tại
        self.cart_table.setItem(row, 0, id_item)
        
        self.cart_table.setItem(row, 1, QTableWidgetItem(product.name))
        
        # Cột SL: [-] 1 [+]
        qty_widget = QWidget()
        qty_layout = QHBoxLayout(qty_widget)
        qty_layout.setContentsMargins(0, 0, 0, 0)
        qty_layout.setSpacing(2)
        
        btn_minus = QPushButton("-")
        btn_minus.setFixedWidth(20)
        btn_minus.clicked.connect(lambda checked, r=product.id: self.change_cart_qty(r, -1))
        
        lbl_qty = QLabel("1")
        lbl_qty.setAlignment(Qt.AlignCenter)
        lbl_qty.setFixedWidth(20)
        lbl_qty.setObjectName(f"lbl_qty_{product.id}")
        
        btn_plus = QPushButton("+")
        btn_plus.setFixedWidth(20)
        btn_plus.clicked.connect(lambda checked, r=product.id: self.change_cart_qty(r, 1))
        
        qty_layout.addStretch()
        qty_layout.addWidget(btn_minus)
        qty_layout.addWidget(lbl_qty)
        qty_layout.addWidget(btn_plus)
        qty_layout.addStretch()
        
        self.cart_table.setCellWidget(row, 2, qty_widget)
        
        self.cart_table.setItem(row, 3, QTableWidgetItem(f"{product.sell_price:,.0f}đ"))
        
        self.update_total_price()

    def update_cart_row_qty(self, row, new_qty, unit_price):
        """Cập nhật UI cho một dòng trong giỏ hàng"""
        # Cập nhật số lượng trong data
        self.cart_table.item(row, 0).setData(Qt.UserRole, new_qty)
        
        # Cập nhật Label trong CellWidget
        qty_widget = self.cart_table.cellWidget(row, 2)
        if qty_widget:
            lbl = qty_widget.findChild(QLabel)
            if lbl:
                lbl.setText(str(new_qty))
        
        # Cập nhật thành tiền
        total_item = new_qty * unit_price
        self.cart_table.setItem(row, 3, QTableWidgetItem(f"{total_item:,.0f}đ"))
        self.update_total_price()

    def change_cart_qty(self, product_id, delta):
        """Thay đổi số lượng trong giỏ hàng"""
        for row in range(self.cart_table.rowCount()):
            if self.cart_table.item(row, 0).text() == str(product_id):
                current_qty = int(self.cart_table.item(row, 0).data(Qt.UserRole))
                new_qty = current_qty + delta
                
                if new_qty <= 0:
                    self.remove_from_cart(product_id)
                    return
                
                # Lấy giá gốc
                price_str = self.cart_table.item(row, 3).text().replace("đ", "").replace(",", "")
                unit_price = float(price_str) / current_qty
                
                self.update_cart_row_qty(row, new_qty, unit_price)
                return

    def remove_from_cart(self, product_id):
        """Xóa sản phẩm khỏi giỏ hàng"""
        for row in range(self.cart_table.rowCount()):
            if self.cart_table.item(row, 0).text() == str(product_id):
                self.cart_table.removeRow(row)
                self.update_total_price()
                return

    def update_total_price(self):
        total = 0
        for row in range(self.cart_table.rowCount()):
            price_str = self.cart_table.item(row, 3).text().replace("đ", "").replace(",", "")
            total += float(price_str)
        
        # Trừ điểm nếu được chọn
        discount = 0
        if self.chk_use_points.isChecked():
            points = self.spn_points.value()
            discount = points * 1000 # 1 điểm = 1.000đ
            
        final_total = max(0, total - discount)
        self.lbl_total.setText(f"Tổng cộng: {final_total:,.0f}đ (Giảm: {discount:,.0f}đ)")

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
            # Lấy số lượng từ UserRole
            quantity = int(self.cart_table.item(row, 0).data(Qt.UserRole))
            items_data.append((product_id, quantity))

        # Lấy điểm sử dụng
        points_used = 0
        if self.chk_use_points.isChecked():
            points_used = self.spn_points.value()

        # Gọi SaleController để tạo hóa đơn
        success, message = SaleController.create_sale(
            items_data=items_data,
            user_id=self.user.id,
            customer_id=self.user.customer_id,
            points_used=points_used,
            status='pending'
        )

        if success:
            QMessageBox.information(self, "Thành công", f"Đã đặt hàng thành công! Vui lòng chờ duyệt.\n\nChi tiết: {message}")
            self.clear_cart()
            self.refresh_history() # Tải lại lịch sử
            
            # Tự động tải lại thông tin điểm và reset UI điểm
            self.refresh_profile()
            self.chk_use_points.setChecked(False)
            self.spn_points.setValue(0)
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

    def create_profile_tab(self):
        """Tab thông tin cá nhân"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        form_frame = QFrame()
        form_frame.setObjectName("profileFrame")
        form_layout = QFormLayout(form_frame)
        
        self.txt_name = QLineEdit()
        self.txt_phone = QLineEdit()
        self.lbl_points = QLabel("0")
        self.lbl_points.setStyleSheet("font-weight: bold; color: blue; font-size: 14px;")
        self.lbl_spent = QLabel("0đ")
        
        form_layout.addRow("Họ và tên:", self.txt_name)
        form_layout.addRow("Số điện thoại:", self.txt_phone)
        form_layout.addRow("Điểm tích lũy:", self.lbl_points)
        form_layout.addRow("Tổng chi tiêu:", self.lbl_spent)
        
        btn_update = QPushButton("💾 Cập Nhật Thông Tin")
        btn_update.setObjectName("btnUpdate")
        btn_update.clicked.connect(self.update_profile)
        
        layout.addWidget(form_frame)
        layout.addWidget(btn_update)
        layout.addStretch()
        
        self.refresh_profile()
        return widget

    def refresh_profile(self):
        """Tải lại thông tin khách hàng từ database"""
        if not self.user.customer_id:
            return
            
        from models.customer import CustomerRepository
        customer = CustomerRepository.get_by_id(self.user.customer_id)
        if customer:
            self.txt_name.setText(customer.name)
            self.txt_phone.setText(customer.phone or "")
            self.lbl_points.setText(str(customer.points))
            self.lbl_spent.setText(f"{customer.total_spent:,.0f}đ")
            
            # Cập nhật thông tin điểm ở tab mua hàng
            if hasattr(self, 'lbl_available_points'):
                self.lbl_available_points.setText(f"(Bạn có: {customer.points} điểm)")
                self.spn_points.setMaximum(customer.points)
        
    def update_profile(self):
        """Cập nhật thông tin cá nhân"""
        name = self.txt_name.text().strip()
        phone = self.txt_phone.text().strip()
        
        if not name:
            QMessageBox.warning(self, "Lỗi", "Tên không được để trống!")
            return
            
        from models.customer import CustomerRepository
        customer = CustomerRepository.get_by_id(self.user.customer_id)
        if customer:
            customer.name = name
            customer.phone = phone
            CustomerRepository.update(customer)
            
            # Cập nhật lại tên hiển thị ở tiêu đề
            self.user.full_name = name
            self.setWindowTitle(f"🛍️ Cửa Hàng - {name}")
            
            QMessageBox.information(self, "Thành công", "Đã cập nhật thông tin thành công!")
            self.refresh_profile()
