"""Các hằng số chung cho ứng dụng"""

# Phân loại sản phẩm
CATEGORIES = {
    1: "Đồ uống",
    2: "Đồ khô",
    3: "Bánh/Bánh tráng",
    4: "Snack",
    5: "Topping",
    6: "Khác"
}

# Thư mục lưu dữ liệu
DATA_FOLDER = "data"
PRODUCTS_FILE = f"{DATA_FOLDER}/products.json"
INVENTORY_FILE = f"{DATA_FOLDER}/inventory.json"
CUSTOMERS_FILE = f"{DATA_FOLDER}/customers.json"
SALES_FILE = f"{DATA_FOLDER}/sales.json"
EMPLOYEES_FILE = f"{DATA_FOLDER}/employees.json"

# Cảnh báo kho
LOW_STOCK_WARNING = 5
EXPIRY_WARNING_DAYS = 7
