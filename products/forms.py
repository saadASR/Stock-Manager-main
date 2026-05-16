"""
Forms for products app.
"""
from django import forms
from .models import Product, Category


class ProductForm(forms.ModelForm):
    """
    Form for creating and updating products.
    """
    class Meta:
        model = Product
        fields = ['name', 'description', 'category', 'quantity', 'price', 'supplier']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'supplier': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        if quantity is not None and quantity < 0:
            raise forms.ValidationError("Quantity cannot be negative")
        return quantity

    def clean_price(self):
        price = self.cleaned_data.get('price')
        if price is not None and price < 0:
            raise forms.ValidationError("Price cannot be negative")
        return price


class ProductFilterForm(forms.Form):
    """
    Form for filtering products.
    """
    category = forms.ModelChoiceField(
        queryset=Category.objects.all(),
        required=False,
        label='Category',
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    search = forms.CharField(required=False, label='Search',
                        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search name or supplier...'}))
    stock_status = forms.ChoiceField(required=False, label='Stock Status',
                                   choices=[
                                       ('', 'All'),
                                       ('low', 'Low Stock'),
                                       ('out', 'Out of Stock'),
                                       ('in', 'In Stock'),
                                   ],
                                   widget=forms.Select(attrs={'class': 'form-control'}))


class CategoryForm(forms.ModelForm):
    """
    Form for creating and updating categories.
    """
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})