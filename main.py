"""File chính để chạy ứng dụng quản lý bán đồ ăn vặt"""

from utils.database import Database
from gui_app import main as run_gui


def main():
    """Hàm chính"""
    # Khởi tạo thư mục data
    Database.ensure_folder()

    # Chạy giao diện GUI
    run_gui()


if __name__ == "__main__":
    main()
