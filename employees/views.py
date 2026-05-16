"""
Views for employees app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from .models import Employee
from .forms import EmployeeForm, EmployeeFilterForm
from accounts.models import Role


@login_required
def employee_list(request):
    """
    List all employees with search and filtering.
    """
    employees = Employee.objects.all()

    search_query = request.GET.get('search', '')
    position_filter = request.GET.get('position', '')
    min_salary = request.GET.get('min_salary')
    max_salary = request.GET.get('max_salary')

    if search_query:
        employees = employees.filter(
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )

    if position_filter:
        employees = employees.filter(position__icontains=position_filter)

    if min_salary:
        employees = employees.filter(salary__gte=min_salary)

    if max_salary:
        employees = employees.filter(salary__lte=max_salary)

    paginator = Paginator(employees, 10)
    page = request.GET.get('page', 1)

    try:
        employees = paginator.page(page)
    except PageNotAnInteger:
        employees = paginator.page(1)
    except EmptyPage:
        employees = paginator.page(paginator.num_pages)

    filter_form = EmployeeFilterForm(request.GET)

    context = {
        'employees': employees,
        'filter_form': filter_form,
        'search_query': search_query,
    }
    return render(request, 'employees/employee_list.html', context)


@login_required
def employee_detail(request, pk):
    """
    View details of a single employee.
    """
    employee = get_object_or_404(Employee, pk=pk)
    return render(request, 'employees/employee_detail.html', {'employee': employee})


@login_required
def employee_create(request):
    """
    Create a new employee.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to create employees")
        return redirect('employee_list')

    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f"Employee {employee.get_full_name()} created successfully!")
            return redirect('employee_list')
    else:
        form = EmployeeForm()

    return render(request, 'employees/employee_form.html', {'form': form, 'action': 'Create'})


@login_required
def employee_update(request, pk):
    """
    Update an existing employee.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to update employees")
        return redirect('employee_list')

    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f"Employee {employee.get_full_name()} updated successfully!")
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employees/employee_form.html', {'form': form, 'employee': employee, 'action': 'Update'})


@login_required
def employee_delete(request, pk):
    """
    Delete an employee. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can delete employees")
        return redirect('employee_list')

    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        employee_name = employee.get_full_name()
        employee.delete()
        messages.success(request, f"Employee {employee_name} deleted successfully!")
        return redirect('employee_list')

    return render(request, 'employees/employee_confirm_delete.html', {'employee': employee})