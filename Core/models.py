from django.db import models
from django.utils import timezone
from datetime import datetime
from django.utils.timezone import now
from django.conf import settings
from decimal import Decimal
import math
from django.db.models import Sum, F
from django.core.validators import MinValueValidator


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Brand(BaseModel):
    brand = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to="brands/",
        blank=True,
        null=True,
        help_text="Upload one representative image for brands."
    )

    def __str__(self):
        return self.brand


# this is the model for category
class Category(BaseModel):
    name = models.CharField(max_length=100, unique=True, db_index=True)
    image = models.ImageField(
        upload_to='category_images/', 
        blank=True, 
        null=True,
        help_text="Upload one representative image for Category."
    )

    def __str__(self):
        return self.name


# this is the model for color
class Color(BaseModel):
    name = models.CharField(max_length=50, unique=True, db_index=True)
    hex_code = models.CharField(max_length=7, default="#FFFFFF")

    def __str__(self):
        return self.name
    
class Coupon(BaseModel):
    code = models.CharField(max_length=20, unique=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    discount_percentage = models.PositiveIntegerField(blank=True, null=True)  # Example: 10 for 10%
    minimum_order_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    valid_from = models.DateTimeField()
    valid_to = models.DateTimeField()
    active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def is_valid(self):
        from django.utils import timezone
        now = timezone.now()
        return self.active and self.valid_from <= now <= self.valid_to
    
    def get_discount_amount(self, order_total):
        if not self.is_valid():
            return Decimal('0.00')
        
        if order_total < self.minimum_order_amount:
            return Decimal('0.00')
        
        if self.discount_amount is not None:
            return self.discount_amount
        
        if self.discount_percentage is not None:
            discount = Decimal(self.discount_percentage / 100) * Decimal(order_total)
            return min(discount, order_total)
        
        return Decimal('0.00')

    def __str__(self):
        return self.code