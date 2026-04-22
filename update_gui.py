import sys

with open('d:/code1/selling-snacks/gui_app.py', 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace(
    'btn_add = QPushButton("➕ Thêm")\n        btn_view = QPushButton("👁️ Xem chi tiết")',
    'btn_add = QPushButton("➕ Thêm")\n        btn_view = QPushButton("👁️ Xem chi tiết")\n        btn_add.setVisible(False)\n        btn_view.setVisible(False)'
)

old_loop = '''    def refresh_customer_table(self):
        """Tải lại danh sách khách hàng"""
        customers = CustomerController.get_all_customers()
        self.customer_table.setRowCount(0)

        for row, customer in enumerate(customers):
            self.customer_table.insertRow(row)

            self.customer_table.setItem(row, 0, QTableWidgetItem(str(customer.id)))
            self.customer_table.setItem(row, 1, QTableWidgetItem(customer.name))
            self.customer_table.setItem(row, 2, QTableWidgetItem(customer.phone))
            self.customer_table.setItem(row, 3, QTableWidgetItem(str(customer.points)))
            self.customer_table.setItem(row, 4, QTableWidgetItem(f"{customer.total_spent:,.0f}đ"))'''

new_loop = '''    def refresh_customer_table(self):
        """Tải lại danh sách người dùng"""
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
            self.customer_table.setItem(row, 4, QTableWidgetItem(str(date_str)))'''

content = content.replace(old_loop, new_loop)

with open('d:/code1/selling-snacks/gui_app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("Replaced successfully")
