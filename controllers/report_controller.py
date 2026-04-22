"""Controller cho báo cáo và thống kê"""

from datetime import datetime, timedelta
from collections import defaultdict
from models.sale import SaleRepository
from models.product import ProductRepository
from models.employee import EmployeeRepository
from models.customer import CustomerRepository


class ReportController:
    """Điều khiển báo cáo và thống kê"""

    @staticmethod
    def get_daily_revenue(date):
        """Lấy doanh thu ngày"""
        sales = SaleRepository.get_by_date_range(date, date)
        return sum(sale.total_amount for sale in sales)

    @staticmethod
    def get_monthly_revenue(year, month):
        """Lấy doanh thu tháng"""
        start_date = f"{year}-{month:02d}-01"
        # Tính ngày cuối tháng
        if month == 12:
            end_date = f"{year + 1}-01-01"
            end_date = (datetime.strptime(end_date, '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            end_date = (datetime.strptime(f"{year}-{month + 1:02d}-01", '%Y-%m-%d') - timedelta(days=1)).strftime('%Y-%m-%d')

        sales = SaleRepository.get_by_date_range(start_date, end_date)
        return sum(sale.total_amount for sale in sales)

    @staticmethod
    def get_revenue_range(start_date, end_date):
        """Lấy doanh thu trong khoảng ngày"""
        sales = SaleRepository.get_by_date_range(start_date, end_date)
        return sum(sale.total_amount for sale in sales)

    @staticmethod
    def get_best_selling_products(start_date, end_date, limit=10):
        """Lấy sản phẩm bán chạy nhất"""
        sales = SaleRepository.get_by_date_range(start_date, end_date)
        product_sales = defaultdict(int)

        for sale in sales:
            for item in sale.items:
                product_sales[item.product_id] += item.quantity

        # Sắp xếp và lấy top
        sorted_products = sorted(product_sales.items(), key=lambda x: x[1], reverse=True)
        result = []

        for product_id, quantity in sorted_products[:limit]:
            product = ProductRepository.get_by_id(product_id)
            if product:
                result.append({
                    'product': product,
                    'quantity': quantity,
                    'revenue': quantity * product.sell_price
                })

        return result

    @staticmethod
    def get_profit(start_date, end_date):
        """Tính lợi nhuận"""
        sales = SaleRepository.get_by_date_range(start_date, end_date)
        total_revenue = sum(sale.total_amount for sale in sales)
        total_cost = 0

        for sale in sales:
            for item in sale.items:
                product = ProductRepository.get_by_id(item.product_id)
                if product:
                    total_cost += item.quantity * product.buy_price

        profit = total_revenue - total_cost
        return {
            'revenue': total_revenue,
            'cost': total_cost,
            'profit': profit,
            'profit_rate': (profit / total_revenue * 100) if total_revenue > 0 else 0
        }

    @staticmethod
    def get_employee_sales(employee_id, start_date, end_date):
        """Lấy doanh số của nhân viên"""
        sales = SaleRepository.get_by_employee_id(employee_id)
        period_sales = [s for s in sales if start_date <= s.sale_date[:10] <= end_date]
        return {
            'total_sales': len(period_sales),
            'total_revenue': sum(s.total_amount for s in period_sales),
            'sales': period_sales
        }

    @staticmethod
    def display_daily_report(date):
        """Hiển thị báo cáo ngày"""
        revenue = ReportController.get_daily_revenue(date)

        print("\n" + "=" * 70)
        print(f"BÁO CÁO DOANH THU NGÀY {date}")
        print("=" * 70)
        print(f"Tổng doanh thu: {revenue:>15,.0f}đ")
        print("=" * 70 + "\n")

    @staticmethod
    def display_monthly_report(year, month):
        """Hiển thị báo cáo tháng"""
        revenue = ReportController.get_monthly_revenue(year, month)
        profit_data = ReportController.get_profit(
            f"{year}-{month:02d}-01",
            f"{year}-{month:02d}-31"
        )

        print("\n" + "=" * 70)
        print(f"BÁO CÁO DOANH THU THÁNG {month}/{year}")
        print("=" * 70)
        print(f"Tổng doanh thu: {revenue:>15,.0f}đ")
        print(f"Tổng chi phí:   {profit_data['cost']:>15,.0f}đ")
        print(f"Lợi nhuận:      {profit_data['profit']:>15,.0f}đ")
        print(f"Tỷ suất lợi nhuận: {profit_data['profit_rate']:>10.2f}%")
        print("=" * 70 + "\n")

    @staticmethod
    def display_best_selling(start_date, end_date):
        """Hiển thị sản phẩm bán chạy"""
        products = ReportController.get_best_selling_products(start_date, end_date)

        print("\n" + "=" * 100)
        print(f"SẢN PHẨM BÁN CHẠY NHẤT ({start_date} đến {end_date})")
        print("=" * 100)
        print(f"{'#':<3} {'Sản phẩm':<25} {'Số lượng bán':<15} {'Doanh thu':<20} {'Giá bán':<12}")
        print("=" * 100)

        for idx, item in enumerate(products, 1):
            print(f"{idx:<3} {item['product'].name:<25} {item['quantity']:<15} {item['revenue']:>19,.0f}đ {item['product'].sell_price:>11,.0f}đ")

        print("=" * 100 + "\n")

    @staticmethod
    def display_profit_report(start_date, end_date):
        """Hiển thị báo cáo lợi nhuận"""
        profit_data = ReportController.get_profit(start_date, end_date)

        print("\n" + "=" * 70)
        print(f"BÁO CÁO LỢI NHUẬN ({start_date} đến {end_date})")
        print("=" * 70)
        print(f"Tổng doanh thu:        {profit_data['revenue']:>20,.0f}đ")
        print(f"Tổng chi phí:          {profit_data['cost']:>20,.0f}đ")
        print(f"Lợi nhuận:             {profit_data['profit']:>20,.0f}đ")
        print(f"Tỷ suất lợi nhuận:     {profit_data['profit_rate']:>20.2f}%")
        print("=" * 70 + "\n")

    @staticmethod
    def display_employee_report(employee_id, start_date, end_date):
        """Hiển thị báo cáo bán hàng của nhân viên"""
        employee = EmployeeRepository.get_by_id(employee_id)
        if not employee:
            print("✗ Nhân viên không tồn tại")
            return

        sales_data = ReportController.get_employee_sales(employee_id, start_date, end_date)

        print("\n" + "=" * 70)
        print(f"BÁO CÁO BÁN HÀNG - {employee.name}")
        print("=" * 70)
        print(f"Khoảng thời gian: {start_date} đến {end_date}")
        print(f"Số hóa đơn:       {sales_data['total_sales']:<20}")
        print(f"Tổng doanh số:    {sales_data['total_revenue']:>19,.0f}đ")
        print("=" * 70 + "\n")
