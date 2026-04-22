"""Giao diện Đăng nhập và Đăng ký"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QStackedWidget, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont, QIcon

from controllers.user_controller import UserController

class LoginWindow(QWidget):
    """Cửa sổ Đăng nhập và Đăng ký"""
    
    # Tín hiệu phát ra khi đăng nhập thành công
    login_successful = Signal(object) 

    def __init__(self):
        super().__init__()
        self.setWindowTitle("🛒 Hệ Thống Bán Đồ Ăn Vặt - Đăng Nhập")
        self.setGeometry(300, 200, 500, 600)
        self.setFixedSize(500, 600)
        
        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Header banner
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(150)
        header_layout = QVBoxLayout(header)
        
        title = QLabel("🍩 VĂN PHÒNG ĐỒ ĂN VẶT 🍩")
        title.setObjectName("mainTitle")
        title.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(title)
        
        subtitle = QLabel("Hệ Thống Quản Lý Bán Hàng")
        subtitle.setObjectName("subTitle")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle)
        
        main_layout.addWidget(header)
        
        # Stacked widget để chuyển đổi giữa Đăng nhập / Đăng ký
        self.stack = QStackedWidget()
        
        self.login_widget = self.create_login_widget()
        self.register_widget = self.create_register_widget()
        
        self.stack.addWidget(self.login_widget)
        self.stack.addWidget(self.register_widget)
        
        main_layout.addWidget(self.stack)
        
    def create_login_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 30, 50, 30)
        layout.setSpacing(15)
        
        lbl_title = QLabel("ĐĂNG NHẬP HỆ THỐNG")
        lbl_title.setObjectName("formTitle")
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addSpacing(20)
        
        # Input username
        self.txt_login_username = QLineEdit()
        self.txt_login_username.setPlaceholderText("Tên đăng nhập")
        layout.addWidget(self.txt_login_username)
        
        # Input password
        self.txt_login_password = QLineEdit()
        self.txt_login_password.setPlaceholderText("Mật khẩu")
        self.txt_login_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.txt_login_password)
        
        layout.addSpacing(20)
        
        # Button login
        btn_login = QPushButton("Đăng Nhập")
        btn_login.setObjectName("primaryButton")
        btn_login.clicked.connect(self.handle_login)
        layout.addWidget(btn_login)
        
        # Toggle register
        btn_go_register = QPushButton("Chưa có tài khoản? Đăng ký ngay")
        btn_go_register.setObjectName("linkButton")
        btn_go_register.setCursor(Qt.PointingHandCursor)
        btn_go_register.clicked.connect(lambda: self.stack.setCurrentIndex(1))
        layout.addWidget(btn_go_register)
        
        layout.addStretch()
        return widget

    def create_register_widget(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(50, 30, 50, 30)
        layout.setSpacing(15)
        
        lbl_title = QLabel("TẠO TÀI KHOẢN MỚI")
        lbl_title.setObjectName("formTitle")
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addSpacing(20)
        
        # Input full name
        self.txt_reg_fullname = QLineEdit()
        self.txt_reg_fullname.setPlaceholderText("Họ và tên")
        layout.addWidget(self.txt_reg_fullname)
        
        # Input username
        self.txt_reg_username = QLineEdit()
        self.txt_reg_username.setPlaceholderText("Tên đăng nhập")
        layout.addWidget(self.txt_reg_username)
        
        # Input password
        self.txt_reg_password = QLineEdit()
        self.txt_reg_password.setPlaceholderText("Mật khẩu")
        self.txt_reg_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.txt_reg_password)
        
        layout.addSpacing(20)
        
        # Button register
        btn_register = QPushButton("Đăng Ký")
        btn_register.setObjectName("primaryButton")
        btn_register.clicked.connect(self.handle_register)
        layout.addWidget(btn_register)
        
        # Toggle login
        btn_go_login = QPushButton("Đã có tài khoản? Đăng nhập")
        btn_go_login.setObjectName("linkButton")
        btn_go_login.setCursor(Qt.PointingHandCursor)
        btn_go_login.clicked.connect(lambda: self.stack.setCurrentIndex(0))
        layout.addWidget(btn_go_login)
        
        layout.addStretch()
        return widget
        
    def apply_styles(self):
        import os
        css_path = os.path.join(os.path.dirname(__file__), '..', 'resource', 'css', 'login.css')
        try:
            with open(css_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
        except Exception as e:
            print(f"Lỗi tải CSS: {e}")

    def handle_login(self):
        username = self.txt_login_username.text().strip()
        password = self.txt_login_password.text().strip()
        
        success, message, user = UserController.login(username, password)
        if success:
            QMessageBox.information(self, "Đăng nhập thành công", message)
            self.login_successful.emit(user)
        else:
            QMessageBox.warning(self, "Lỗi đăng nhập", message)

    def handle_register(self):
        fullname = self.txt_reg_fullname.text().strip()
        username = self.txt_reg_username.text().strip()
        password = self.txt_reg_password.text().strip()
        
        success, message = UserController.register(username, password, fullname)
        if success:
            QMessageBox.information(self, "Đăng ký thành công", message)
            # Tự động điền user name qua form đăng nhập và nhảy sang trang đăng nhập
            self.txt_login_username.setText(username)
            self.txt_login_password.clear()
            self.stack.setCurrentIndex(0)
        else:
            QMessageBox.warning(self, "Lỗi đăng ký", message)
