"""
Employee models.
"""
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import re


def validate_phone(value):
    """
    Validate phone number format.
    """
    pattern = r'^\+?1?\d{9,15}$'
    if not re.match(pattern, value.replace(' ', '').replace('-', '')):
        raise ValidationError("Enter a valid phone number (9-15 digits)")


def validate_email_format(value):
    """
    Validate email format.
    """
    if '@' not in value or '.' not in value.split('@')[-1]:
        raise ValidationError("Enter a valid email address")


class Employee(models.Model):
    """
    Employee model for employee management.
    """
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, validators=[validate_phone])
    position = models.CharField(max_length=100)
    salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Annual salary"
    )
    hire_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-hire_date', 'last_name']
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def years_of_service(self):
        from datetime import date
        today = date.today()
        return today.year - self.hire_date.year - (
            (today.month, today.day) < (self.hire_date.month, self.hire_date.day)
        )