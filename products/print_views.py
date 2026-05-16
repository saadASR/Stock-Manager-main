"""
PDF Report generation views for the web application.
"""
from django.shortcuts import render
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone
from django.db.models import Sum, Count
from xhtml2pdf import pisa
from io import BytesIO
from products.models import Product, Category
from employees.models import Employee
from inventory.models import StockMovement
from accounts.models import User
from django.contrib.auth.decorators import login_required


def render_to_pdf(template_src, context_dict):
    """Render HTML template to PDF"""
    template = render_to_string(template_src, context_dict)
    result = BytesIO()
    pisa_status = pisa.CreatePDF(
        template,
        dest=result,
        encoding='utf-8'
    )
    if pisa_status.err:
        return None
    return result.getvalue()


@login_required
def products_report(request):
    """Generate PDF report for all products"""
    products = Product.objects.select_related('category').all()

    total_value = sum(p.price * p.quantity for p in products)
    low_stock = products.filter(quantity__lt=5, quantity__gt=0).count()
    out_of_stock = products.filter(quantity=0).count()

    context = {
        'products': products,
        'total_products': products.count(),
        'total_value': total_value,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
        'generated_at': timezone.now(),
    }

    pdf = render_to_pdf('products/print/products_print.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="products_report.pdf"'
        return response
    return HttpResponse('Error generating PDF')


@login_required
def product_detail_report(request, pk):
    """Generate PDF report for a single product"""
    try:
        product = Product.objects.select_related('category').get(pk=pk)
    except Product.DoesNotExist:
        return HttpResponse('Product not found', status=404)

    history = product.history.select_related('changed_by').order_by('-timestamp')[:20]

    context = {
        'product': product,
        'history': history,
        'total_value': product.price * product.quantity,
        'generated_at': timezone.now(),
    }

    pdf = render_to_pdf('products/print/product_detail_print.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="product_{product.name}_report.pdf"'
        return response
    return HttpResponse('Error generating PDF')


@login_required
def employees_report(request):
    """Generate PDF report for all employees"""
    employees = Employee.objects.all()

    total_salaries = sum(float(e.salary) for e in employees)

    context = {
        'employees': employees,
        'total_employees': employees.count(),
        'total_salaries': total_salaries,
        'generated_at': timezone.now(),
    }

    pdf = render_to_pdf('employees/print/employees_print.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="employees_report.pdf"'
        return response
    return HttpResponse('Error generating PDF')


@login_required
def categories_report(request):
    """Generate PDF report for all categories"""
    categories = Category.objects.annotate(product_count=Count('products'))

    context = {
        'categories': categories,
        'total_categories': categories.count(),
        'generated_at': timezone.now(),
    }

    pdf = render_to_pdf('products/print/categories_print.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="categories_report.pdf"'
        return response
    return HttpResponse('Error generating PDF')


@login_required
def movements_report(request):
    """Generate PDF report for stock movements"""
    movements = StockMovement.objects.select_related('product', 'performed_by').order_by('-date')[:50]

    total_in = sum(m.quantity for m in movements if m.movement_type == 'IN')
    total_out = sum(abs(m.quantity) for m in movements if m.movement_type == 'OUT')

    context = {
        'movements': movements,
        'total_movements': movements.count(),
        'total_in': total_in,
        'total_out': total_out,
        'generated_at': timezone.now(),
    }

    pdf = render_to_pdf('inventory/print/movements_print.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="movements_report.pdf"'
        return response
    return HttpResponse('Error generating PDF')