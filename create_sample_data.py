#!/usr/bin/env python
"""
Script to create sample data for the Stock Manager system.
Run this after running migrations: python manage.py migrate
"""
import os
import sys
import django
from datetime import date, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'stock_manager.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.models import User, Role
from employees.models import Employee
from products.models import Product, Category
from inventory.models import StockMovement, MovementType

User = get_user_model()


def create_users():
    """Create sample users."""
    print("Creating users...")

    admin, created = User.objects.get_or_create(
        username='admin',
        defaults={
            'email': 'admin@stockmanager.com',
            'first_name': 'System',
            'last_name': 'Administrator',
            'role': Role.ADMIN,
            'is_staff': True,
        }
    )
    if created:
        admin.set_password('admin123')
        admin.save()
        print("  - Created admin user (username: admin, password: admin123)")

    manager, created = User.objects.get_or_create(
        username='manager',
        defaults={
            'email': 'manager@stockmanager.com',
            'first_name': 'John',
            'last_name': 'Manager',
            'role': Role.MANAGER,
        }
    )
    if created:
        manager.set_password('manager123')
        manager.save()
        print("  - Created manager user (username: manager, password: manager123)")

    employee, created = User.objects.get_or_create(
        username='employee',
        defaults={
            'email': 'employee@stockmanager.com',
            'first_name': 'Jane',
            'last_name': 'Employee',
            'role': Role.EMPLOYEE,
        }
    )
    if created:
        employee.set_password('employee123')
        employee.save()
        print("  - Created employee user (username: employee, password: employee123)")


def create_categories():
    """Create sample categories."""
    print("Creating categories...")

    categories = [
        ('Electronics', 'Electronic devices and gadgets'),
        ('Office Supplies', 'Office stationery and supplies'),
        ('Furniture', 'Office and home furniture'),
        ('Hardware', 'Computer hardware and components'),
        ('Software', 'Software licenses and products'),
    ]

    for name, desc in categories:
        cat, created = Category.objects.get_or_create(name=name)
        if created:
            cat.description = desc
            cat.save()
            print(f"  - Created category: {name}")


def create_products():
    """Create sample products."""
    print("Creating products...")

    products = [
        ('Laptop HP ProBook', 'High-performance laptop for business', 'Electronics', 15, Decimal('899.99'), 'HP Inc'),
        ('Wireless Mouse', 'Ergonomic wireless mouse', 'Electronics', 50, Decimal('29.99'), 'Logitech'),
        ('USB-C Hub', '7-in-1 USB-C hub adapter', 'Hardware', 3, Decimal('49.99'), 'Anker'),
        ('Office Chair', 'Ergonomic office chair', 'Furniture', 8, Decimal('299.99'), 'Herman Miller'),
        ('Standing Desk', 'Adjustable standing desk', 'Furniture', 2, Decimal('599.99'), 'Uplift'),
        ('Notebook Pack', 'Pack of 10 notebooks', 'Office Supplies', 100, Decimal('19.99'), 'Office Depot'),
        ('Pen Set', 'Premium pen set of 12', 'Office Supplies', 75, Decimal('12.99'), 'Pilot'),
        ('Monitor 27"', '27-inch 4K monitor', 'Electronics', 4, Decimal('399.99'), 'Dell'),
        ('Keyboard', 'Mechanical keyboard', 'Hardware', 6, Decimal('129.99'), 'Corsair'),
        ('Webcam HD', 'HD webcam for video calls', 'Electronics', 2, Decimal('79.99'), 'Logitech'),
    ]

    for name, desc, category_name, qty, price, supplier in products:
        category = Category.objects.filter(name=category_name).first()
        product, created = Product.objects.get_or_create(
            name=name,
            defaults={
                'description': desc,
                'category': category,
                'quantity': qty,
                'price': price,
                'supplier': supplier,
            }
        )
        if created:
            print(f"  - Created product: {name}")


def create_employees():
    """Create sample employees."""
    print("Creating employees...")

    employees = [
        ('Alice', 'Johnson', 'alice@company.com', '+1234567890', 'Software Engineer', Decimal('85000'), date(2023, 3, 15)),
        ('Bob', 'Smith', 'bob@company.com', '+1234567891', 'Product Manager', Decimal('95000'), date(2022, 8, 1)),
        ('Carol', 'Williams', 'carol@company.com', '+1234567892', 'HR Specialist', Decimal('65000'), date(2021, 1, 10)),
        ('David', 'Brown', 'david@company.com', '+1234567893', 'Sales Representative', Decimal('55000'), date(2023, 6, 20)),
        ('Eve', 'Davis', 'eve@company.com', '+1234567894', 'Accountant', Decimal('70000'), date(2022, 11, 5)),
        ('Frank', 'Miller', 'frank@company.com', '+1234567895', 'IT Support', Decimal('60000'), date(2023, 9, 1)),
    ]

    for first, last, email, phone, position, salary, hire_date in employees:
        emp, created = Employee.objects.get_or_create(
            email=email,
            defaults={
                'first_name': first,
                'last_name': last,
                'phone_number': phone,
                'position': position,
                'salary': salary,
                'hire_date': hire_date,
            }
        )
        if created:
            print(f"  - Created employee: {first} {last}")


def create_stock_movements():
    """Create sample stock movements."""
    print("Creating stock movements...")

    admin = User.objects.filter(role=Role.ADMIN).first()
    if not admin:
        admin = User.objects.first()

    products = Product.objects.all()[:5]

    movements = [
        (products[0], 10, MovementType.IN, 'Initial stock'),
        (products[1], 25, MovementType.IN, 'Restock order'),
        (products[2], 5, MovementType.IN, 'New shipment'),
        (products[3], 3, MovementType.IN, 'Warehouse transfer'),
        (products[0], 2, MovementType.OUT, 'Sales order #101'),
        (products[1], 10, MovementType.OUT, 'Client demo'),
        (products[2], 2, MovementType.OUT, 'Damaged items'),
    ]

    for product, qty, mtype, notes in movements:
        StockMovement.objects.get_or_create(
            product=product,
            quantity=qty if mtype == MovementType.IN else -qty,
            movement_type=mtype,
            notes=notes,
            performed_by=admin,
        )

    print(f"  - Created {len(movements)} stock movements")


def main():
    """Main function to create all sample data."""
    print("=" * 50)
    print("Creating Sample Data for Stock Manager")
    print("=" * 50)

    create_users()
    create_categories()
    create_products()
    create_employees()
    create_stock_movements()

    print("=" * 50)
    print("Sample data created successfully!")
    print("=" * 50)
    print("\nLogin credentials:")
    print("  Admin: admin / admin123")
    print("  Manager: manager / manager123")
    print("  Employee: employee / employee123")


if __name__ == '__main__':
    main()