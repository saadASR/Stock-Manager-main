# Stock Manager

A complete employee and inventory management system built with Django.

## Features

- **Authentication & Role-Based Access Control**
  - Admin: Full system access
  - Manager: Manage products, employees, and stock
  - Employee: View only access

- **Employee Management**
  - Full CRUD operations
  - Search and filtering
  - Position, hire date, salary tracking

- **Product/Storage Management**
  - CRUD operations
  - Low stock alerts (quantity < 5)
  - Stock history tracking
  - Category management

- **Inventory Movements**
  - Stock In/Out tracking
  - Automatic quantity updates
  - Movement history

- **Dashboard**
  - Total products/employees stats
  - Low stock alerts
  - Recent stock movements
  - Charts (stock overview, category distribution)

- **UI Features**
  - Dark/Light mode toggle
  - Modern gradient design
  - Auto-dismiss notifications
  - Responsive layout

## Project Structure

```
stock_manager/
├── accounts/          # Authentication, roles, dashboard
├── employees/          # Employee management
├── products/          # Product & category management
├── inventory/         # Stock movements
├── stock_manager/     # Project settings
├── templates/         # HTML templates
├── static/            # Static files
├── requirements.txt   # Dependencies
└── manage.py         # Django management
```

## Installation

### 1. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# OR
venv\Scripts\activate    # Windows
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Run Migrations
```bash
python manage.py migrate
```

### 4. Create Sample Data (Optional)
```bash
python create_sample_data.py
```

### 5. Run Server
```bash
python manage.py runserver
```

### 6. Access the Application
Open http://127.0.0.1:8000 in your browser.

## Login Credentials

| Role    | Username | Password     |
|---------|----------|--------------|
| Admin   | admin    | admin123     |
| Manager | manager  | manager123   |
| Employee| employee | employee123  |

## Default Pages

- `/` - Dashboard
- `/employees/` - Employee list
- `/products/` - Product list
- `/categories/` - Category list
- `/movements/` - Stock movements
- `/users/` - User management (admin only)
- `/profile/` - User profile
- `/password/` - Change password

## Admin Access

Access Django admin at `/admin/` with superuser credentials.

## Management Commands

```bash
# Create superuser
python manage.py createsuperuser

# Check for issues
python manage.py check

# Collect static files
python manage.py collectstatic
```

## Technology Stack

- Django 4.x
- Bootstrap 5.3
- Chart.js
- SQLite (default)
- Python 3.x