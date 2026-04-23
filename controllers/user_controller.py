"""Controller cho Người dùng"""

import hashlib
from models.user import User, UserRepository

class UserController:
    """Quản lý các nghiệp vụ liên quan đến người dùng"""

    @staticmethod
    def _hash_password(password):
        """Mã hóa mật khẩu bằng SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def register(username, password, full_name):
        """Đăng ký người dùng mới"""
        if not username or not password or not full_name:
            return False, "Vui lòng nhập đầy đủ thông tin!"

        existing_user = UserRepository.get_by_username(username)
        if existing_user:
            return False, "Tên đăng nhập đã tồn tại!"

        hashed_pw = UserController._hash_password(password)
        
        try:
            # 1. Tạo Customer trước để lấy customer_id
            from models.customer import Customer, CustomerRepository
            new_customer = Customer(id=None, name=full_name, phone="")
            new_customer = CustomerRepository.add(new_customer)
            
            # 2. Tạo User và liên kết với customer_id
            new_user = User(
                id=None, 
                username=username, 
                password=hashed_pw, 
                full_name=full_name,
                customer_id=new_customer.id
            )
            UserRepository.add(new_user)
            return True, "Đăng ký thành công!"
        except Exception as e:
            return False, f"Lỗi đăng ký: {str(e)}"

    @staticmethod
    def login(username, password):
        """Đăng nhập hệ thống"""
        if not username or not password:
            return False, "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!", None

        user = UserRepository.get_by_username(username)
        if not user:
            return False, "Tài khoản không tồn tại!", None

        hashed_pw = UserController._hash_password(password)
        if user.password != hashed_pw:
            return False, "Mật khẩu không chính xác!", None

        return True, "Đăng nhập thành công!", user
