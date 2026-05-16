"""
Views for products app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.conf import settings
from .models import Product, Category, ProductHistory
from .forms import ProductForm, ProductFilterForm, CategoryForm
from accounts.models import Role


@login_required
def product_list(request):
    """
    List all products with search and filtering.
    """
    products = Product.objects.select_related('category').all()

    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category')
    stock_status = request.GET.get('stock_status')

    threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(supplier__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if category_filter:
        products = products.filter(category_id=category_filter)

    if stock_status == 'low':
        products = products.filter(quantity__lt=threshold, quantity__gt=0)
    elif stock_status == 'out':
        products = products.filter(quantity=0)
    elif stock_status == 'in':
        products = products.filter(quantity__gte=threshold)

    paginator = Paginator(products, 10)
    page = request.GET.get('page', 1)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    filter_form = ProductFilterForm(request.GET)
    categories = Category.objects.all()

    threshold = getattr(settings, 'LOW_STOCK_THRESHOLD', 5)
    all_products = Product.objects.all()
    in_stock_count = all_products.filter(quantity__gte=threshold).count()
    low_stock_count = all_products.filter(quantity__lt=threshold, quantity__gt=0).count()
    out_of_stock_count = all_products.filter(quantity=0).count()

    context = {
        'products': products,
        'filter_form': filter_form,
        'categories': categories,
        'search_query': search_query,
        'total_products': Product.objects.count(),
        'in_stock_count': in_stock_count,
        'low_stock_count': low_stock_count,
        'out_of_stock_count': out_of_stock_count,
    }
    return render(request, 'products/product_list.html', context)


@login_required
def product_detail(request, pk):
    """
    View details of a single product.
    """
    import json
    product = get_object_or_404(Product, pk=pk)
    history = product.history.select_related('changed_by').order_by('-timestamp')[:10]
    history_data = [
        {
            'timestamp': h.timestamp.strftime('%Y-%m-%d %H:%M'),
            'quantity': h.quantity,
            'change': h.change,
            'previous_quantity': h.previous_quantity
        }
        for h in history
    ]
    history_json = json.dumps(history_data)

    context = {
        'product': product,
        'history': history,
        'history_json': history_json,
    }
    return render(request, 'products/product_detail.html', context)


@login_required
def product_create(request):
    """
    Create a new product.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to create products")
        return redirect('product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            ProductHistory.objects.create(
                product=product,
                quantity=product.quantity,
                previous_quantity=0,
                change=product.quantity,
                changed_by=request.user
            )
            messages.success(request, f"Product {product.name} created successfully!")
            return redirect('product_list')
    else:
        form = ProductForm()

    categories = Category.objects.all()
    return render(request, 'products/product_form.html', {'form': form, 'action': 'Create', 'categories': categories})


@login_required
def product_update(request, pk):
    """
    Update an existing product.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to update products")
        return redirect('product_list')

    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            previous_quantity = product.quantity
            product = form.save()

            if previous_quantity != product.quantity:
                ProductHistory.objects.create(
                    product=product,
                    quantity=product.quantity,
                    previous_quantity=previous_quantity,
                    change=product.quantity - previous_quantity,
                    changed_by=request.user
                )

            messages.success(request, f"Product {product.name} updated successfully!")
            return redirect('product_list')
    else:
        form = ProductForm(instance=product)

    categories = Category.objects.all()
    return render(request, 'products/product_form.html', {'form': form, 'product': product, 'action': 'Update', 'categories': categories})


@login_required
def product_delete(request, pk):
    """
    Delete a product.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to delete products")
        return redirect('product_list')

    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f"Product {product_name} deleted successfully!")
        return redirect('product_list')

    return render(request, 'products/product_confirm_delete.html', {'product': product})


@login_required
def category_list(request):
    """
    List all categories.
    """
    categories = Category.objects.all()

    return render(request, 'products/category_list.html', {'categories': categories})


@login_required
def category_create(request):
    """
    Create a new category. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can create categories")
        return redirect('category_list')

    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f"Category {category.name} created successfully!")
            return redirect('category_list')
    else:
        form = CategoryForm()

    return render(request, 'products/category_form.html', {'form': form, 'action': 'Create'})


@login_required
@login_required
def category_update(request, pk):
    """
    Update a category. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can update categories")
        return redirect('category_list')

    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, f"Category updated successfully!")
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)

    return render(request, 'products/category_form.html', {'form': form, 'action': 'Update', 'category': category})


@login_required
def category_delete(request, pk):
    """
    Delete a category. Admin only.
    """
    if not request.user.is_admin:
        messages.error(request, "Only admins can delete categories")
        return redirect('category_list')

    category = get_object_or_404(Category, pk=pk)

    if request.method == 'POST':
        category_name = category.name
        category.delete()
        messages.success(request, f"Category {category_name} deleted successfully!")
        return redirect('category_list')

    return render(request, 'products/category_confirm_delete.html', {'category': category})