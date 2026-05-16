"""
Views for inventory app.
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from django.utils import timezone
from datetime import datetime
from .models import StockMovement, MovementType
from .forms import StockMovementForm, StockMovementFilterForm
from products.models import Product


@login_required
def movement_list(request):
    """
    List all stock movements with filtering.
    """
    movements = StockMovement.objects.select_related('product', 'performed_by').all()

    product_search = request.GET.get('product', '')
    movement_type = request.GET.get('movement_type', '')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if product_search:
        movements = movements.filter(product__name__icontains=product_search)

    if movement_type:
        movements = movements.filter(movement_type=movement_type)

    if date_from:
        try:
            from_date = datetime.strptime(date_from, '%Y-%m-%d').date()
            movements = movements.filter(date__date__gte=from_date)
        except ValueError:
            pass

    if date_to:
        try:
            to_date = datetime.strptime(date_to, '%Y-%m-%d').date()
            movements = movements.filter(date__date__lte=to_date)
        except ValueError:
            pass

    paginator = Paginator(movements, 10)
    page = request.GET.get('page', 1)

    try:
        movements = paginator.page(page)
    except PageNotAnInteger:
        movements = paginator.page(1)
    except EmptyPage:
        movements = paginator.page(paginator.num_pages)

    filter_form = StockMovementFilterForm(request.GET)

    context = {
        'movements': movements,
        'filter_form': filter_form,
    }
    return render(request, 'inventory/movement_list.html', context)


@login_required
def movement_create(request):
    """
    Create a new stock movement.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to create stock movements")
        return redirect('movement_list')

    if request.method == 'POST':
        form = StockMovementForm(request.POST)
        if form.is_valid():
            movement = form.save(commit=False)
            movement.performed_by = request.user
            movement.save()
            messages.success(request, f"Stock movement created successfully!")
            return redirect('movement_list')
    else:
        form = StockMovementForm()

    products = Product.objects.all()
    return render(request, 'inventory/movement_form.html', {'form': form, 'action': 'Create', 'products': products})


@login_required
def movement_detail(request, pk):
    """
    View details of a single stock movement.
    """
    movement = get_object_or_404(StockMovement.objects.select_related('product', 'performed_by'), pk=pk)
    return render(request, 'inventory/movement_detail.html', {'movement': movement})


@login_required
def quick_stock_in(request, product_id):
    """
    Quick add stock to a product.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to add stock")
        return redirect('product_list')

    product = get_object_or_404(Product, pk=product_id)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 0))
        if quantity > 0:
            movement = StockMovement.objects.create(
                product=product,
                quantity=quantity,
                movement_type=MovementType.IN,
                performed_by=request.user,
                notes=request.POST.get('notes', 'Quick stock in')
            )
            messages.success(request, f"Added {quantity} units to {product.name}")
        return redirect('product_detail', pk=product_id)

    return render(request, 'inventory/quick_stock_form.html', {
        'product': product,
        'action': 'Add Stock'
    })


@login_required
def quick_stock_out(request, product_id):
    """
    Quick remove stock from a product.
    """
    if not request.user.is_manager:
        messages.error(request, "You don't have permission to remove stock")
        return redirect('product_list')

    product = get_object_or_404(Product, pk=product_id)

    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 0))
        if quantity > 0:
            if product.quantity < quantity:
                messages.error(request, f"Cannot remove {quantity} units. Only {product.quantity} available.")
                return redirect('product_detail', pk=product_id)

            movement = StockMovement.objects.create(
                product=product,
                quantity=-quantity,
                movement_type=MovementType.OUT,
                performed_by=request.user,
                notes=request.POST.get('notes', 'Quick stock out')
            )
            messages.success(request, f"Removed {quantity} units from {product.name}")
        return redirect('product_detail', pk=product_id)

    return render(request, 'inventory/quick_stock_form.html', {
        'product': product,
        'action': 'Remove Stock'
    })