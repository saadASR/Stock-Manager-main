"""
Views for accounts app.
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .forms import UserRegistrationForm, UserLoginForm, UserUpdateForm
from .models import Role


@login_required
def dashboard(request):
    """
    Dashboard view showing overview statistics.
    """
    from django.utils import timezone
    from django.db.models import Count
    from datetime import timedelta
    from products.models import Product
    from employees.models import Employee
    from inventory.models import StockMovement

    total_products = Product.objects.count()
    total_employees = Employee.objects.count()
    low_stock_products = Product.objects.filter(quantity__lt=5)
    recent_movements = StockMovement.objects.select_related('product', 'performed_by').order_by('-date')[:10]

    category_data = list(
        Product.objects.filter(category__isnull=False)
        .values('category__name')
        .annotate(count=Count('id'))
        .order_by('-count')
    )
    category_labels = [c['category__name'] for c in category_data]
    category_counts = [c['count'] for c in category_data]

    now = timezone.now()
    months = []
    stock_in_data = []
    stock_out_data = []

    for i in range(5, -1, -1):
        month_start = (now - timedelta(days=30 * i)).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        month_end = month_start.replace(month=month_start.month + 1) if month_start.month < 12 else month_start.replace(year=month_start.year + 1, month=1)
        month_label = month_start.strftime('%b')

        stock_in = StockMovement.objects.filter(
            movement_type='IN',
            date__gte=month_start,
            date__lt=month_end
        ).count()
        stock_out = StockMovement.objects.filter(
            movement_type='OUT',
            date__gte=month_start,
            date__lt=month_end
        ).count()

        months.append(month_label)
        stock_in_data.append(stock_in)
        stock_out_data.append(stock_out)

    context = {
        'total_products': total_products,
        'total_employees': total_employees,
        'low_stock_products': low_stock_products,
        'low_stock_count': low_stock_products.count(),
        'recent_movements': recent_movements,
        'total_movements': StockMovement.objects.count(),
        'current_date': timezone.now(),
        'category_labels': category_labels,
        'category_counts': category_counts,
        'chart_labels': months,
        'stock_in_data': stock_in_data,
        'stock_out_data': stock_out_data,
    }
    return render(request, 'accounts/dashboard.html', context)


def user_login(request):
    """
    User login view.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                return redirect('dashboard')
            else:
                messages.error(request, "Invalid username or password")
        else:
            messages.error(request, "Invalid username or password")
    else:
        form = UserLoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def register(request):
    """
    User registration view.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data.get('role')
            user.save()
            login(request, user)
            messages.success(request, "Registration successful!")
            return redirect('dashboard')
        else:
            messages.error(request, "Please correct the errors below")
    else:
        form = UserRegistrationForm()

    return render(request, 'accounts/register.html', {'form': form})


def user_logout(request):
    """
    User logout view.
    """
    logout(request)
    return redirect('login')


@login_required
def profile(request):
    """
    User profile view.
    """
    if request.method == 'POST':
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = UserUpdateForm(instance=request.user)

    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def password_change(request):
    """
    Allow users to change their own password.
    """
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password1 = request.POST.get('new_password1')
        new_password2 = request.POST.get('new_password2')

        user = request.user

        if not user.check_password(old_password):
            messages.error(request, "Current password is incorrect")
            return redirect('password_change')

        if new_password1 != new_password2:
            messages.error(request, "New passwords do not match")
            return redirect('password_change')

        if len(new_password1) < 8:
            messages.error(request, "Password must be at least 8 characters")
            return redirect('password_change')

        user.set_password(new_password1)
        user.save()
        login(request, user)
        messages.success(request, "Password changed successfully!")
        return redirect('profile')

    return render(request, 'accounts/password_change.html')