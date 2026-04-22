"""Hệ thống lưu trữ dữ liệu JSON"""

import json
import os
from datetime import datetime
from utils.constants import DATA_FOLDER


class Database:
    """Quản lý lưu trữ dữ liệu dùng JSON"""

    @staticmethod
    def ensure_folder():
        """Đảm bảo thư mục data tồn tại"""
        if not os.path.exists(DATA_FOLDER):
            os.makedirs(DATA_FOLDER)

    @staticmethod
    def load_data(filename):
        """Tải dữ liệu từ file JSON"""
        Database.ensure_folder()
        if os.path.exists(filename):
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []

    @staticmethod
    def save_data(filename, data):
        """Lưu dữ liệu vào file JSON"""
        Database.ensure_folder()
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def get_next_id(data):
        """Lấy ID tiếp theo"""
        if not data:
            return 1
        return max(item.get('id', 0) for item in data) + 1


class DateTimeEncoder(json.JSONEncoder):
    """Encode datetime objects"""
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.isoformat()
        return super().default(obj)
