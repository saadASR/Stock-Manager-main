"""
Forms for inventory app.
"""
from django import forms
from .models import StockMovement


class StockMovementForm(forms.ModelForm):
    """
    Form for creating stock movements.
    """
    class Meta:
        model = StockMovement
        fields = ['product', 'quantity', 'movement_type', 'notes']
        widgets = {
            'product': forms.Select(attrs={'class': 'form-control'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'min': '1'}),
            'movement_type': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            if not isinstance(self.fields[field].widget, forms.Textarea):
                self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_quantity(self):
        quantity = self.cleaned_data.get('quantity')
        movement_type = self.cleaned_data.get('movement_type')

        if not quantity or quantity <= 0:
            raise forms.ValidationError("Quantity must be a positive number")

        product = self.cleaned_data.get('product')
        if product and movement_type == 'OUT':
            if product.quantity < quantity:
                raise forms.ValidationError(
                    f"Cannot remove {quantity} units. Only {product.quantity} units available in stock."
                )

        return quantity


class StockMovementFilterForm(forms.Form):
    """
    Form for filtering stock movements.
    """
    product = forms.CharField(required=False, label='Product',
                            widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search product...'}))
    movement_type = forms.ChoiceField(required=False, label='Type',
                                    choices=[
                                        ('', 'All'),
                                        ('IN', 'Stock In'),
                                        ('OUT', 'Stock Out'),
                                    ],
                                    widget=forms.Select(attrs={'class': 'form-control'}))
    date_from = forms.DateField(required=False, label='From Date',
                              widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))
    date_to = forms.DateField(required=False, label='To Date',
                            widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}))