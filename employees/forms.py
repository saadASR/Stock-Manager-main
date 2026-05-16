"""
Forms for employees app.
"""
from django import forms
from .models import Employee


class EmployeeForm(forms.ModelForm):
    """
    Form for creating and updating employees.
    """
    class Meta:
        model = Employee
        fields = [
            'first_name', 'last_name', 'email', 'phone_number',
            'position', 'salary', 'hire_date'
        ]
        widgets = {
            'hire_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'phone_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if Employee.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("An employee with this email already exists")
        return email.lower()

    def clean_phone_number(self):
        phone = self.cleaned_data.get('phone_number')
        return phone.strip()


class EmployeeFilterForm(forms.Form):
    """
    Form for filtering employees.
    """
    position = forms.CharField(required=False, label='Position',
                             widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search position...'}))
    search = forms.CharField(required=False, label='Search',
                          widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Search name or email...'}))
    min_salary = forms.DecimalField(required=False, label='Min Salary',
                               widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))
    max_salary = forms.DecimalField(required=False, label='Max Salary',
                                  widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}))