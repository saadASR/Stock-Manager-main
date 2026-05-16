"""
User management views - Admin only.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db import models
from .models import User, Role
from .forms import UserUpdateForm, UserRegistrationForm


@login_required
def user_list(request):
    """
    List all users. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can manage users")
        return redirect('dashboard')

    users = User.objects.all()

    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')

    if search_query:
        users = users.filter(
            models.Q(username__icontains=search_query) |
            models.Q(email__icontains=search_query) |
            models.Q(first_name__icontains=search_query) |
            models.Q(last_name__icontains=search_query)
        )

    if role_filter:
        users = users.filter(role=role_filter)

    paginator = Paginator(users, 10)
    page = request.GET.get('page', 1)

    try:
        users = paginator.page(page)
    except PageNotAnInteger:
        users = paginator.page(1)
    except EmptyPage:
        users = paginator.page(paginator.num_pages)

    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
def user_create(request):
    """
    Create a new user. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can create users")
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        role = request.POST.get('role')

        if password1 != password2:
            messages.error(request, "Passwords do not match")
            return redirect('user_create')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('user_create')

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password1,
            first_name=first_name,
            last_name=last_name,
            role=role
        )
        messages.success(request, f"User {user.username} created successfully!")
        return redirect('user_list')

    return render(request, 'accounts/user_form.html', {'selected_user': None, 'action': 'Create'})


@login_required
def user_update(request, pk):
    """
    Update a user. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can update users")
        return redirect('dashboard')

    user = get_object_or_404(User, pk=pk)

    if request.method == 'POST':
        user.email = request.POST.get('email')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.role = request.POST.get('role')
        user.save()
        messages.success(request, f"User {user.username} updated successfully!")
        return redirect('user_list')

    return render(request, 'accounts/user_form.html', {'selected_user': user, 'action': 'Update'})


@login_required
def user_delete(request, pk):
    """
    Delete a user. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can delete users")
        return redirect('dashboard')

    user = get_object_or_404(User, pk=pk)

    if user == request.user:
        messages.error(request, "You cannot delete yourself")
        return redirect('user_list')

    if request.method == 'POST':
        username = user.username
        user.delete()
        messages.success(request, f"User {username} deleted successfully!")
        return redirect('user_list')

    return render(request, 'accounts/user_confirm_delete.html', {'user': user})