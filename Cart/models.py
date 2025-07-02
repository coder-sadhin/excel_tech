from django.db import models
from django.forms import ValidationError
from django.utils.timezone import now
from django.conf import settings
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey

class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True



# this is the model for cart
class Cart(BaseModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    # apply coupon 
    coupon = models.ForeignKey('Core.Coupon', on_delete=models.SET_NULL, blank=True, null=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    delivery_location = models.CharField(max_length=255, blank=True, null=True, default='inside_dhaka')
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    # this is the total price before discount

    # total price after discount
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f"Cart of {self.user.username}"
    
    def update_total(self):
        delivery_charge = Decimal(self.delivery_charge )
        cost = Decimal(sum(item.total_price for item in self.items.all()))
        self.total_cost = Decimal(sum(item.total_original_price for item in self.items.all()))
        total_with_delivery = cost + delivery_charge
        self.total_price = total_with_delivery - Decimal(self.discount or 0)
        self.save()

    def add_coupon(self, coupon):
        if not coupon.is_valid():
            raise ValidationError("This coupon is invalid or expired.")
        self.coupon = coupon
        self.discount = coupon.get_discount_amount(self.total_price)
        self.save()
        self.update_total()

    def clear_cart(self):
        self.items.all().delete()
        self.coupon = None
        self.discount = Decimal('0.00')
        self.total_price = Decimal('0.00')
        self.total_cost = Decimal('0.00')
        self.save()

class CartItem(BaseModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.CharField(max_length=20)
    product = GenericForeignKey('content_type', 'object_id')
    # Fields specific to the product variant
    variant = models.ForeignKey('products.DeviceVariant', on_delete=models.CASCADE, blank=True, null=True)
    # Additional fields for accessories or other products 
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=50, blank=True, null=True)
    model = models.CharField(max_length=255, blank=True, null=True)
    ram = models.CharField(max_length=50, blank=True, null=True)
    storage = models.CharField(max_length=50, blank=True, null=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    is_preorder = models.BooleanField(default=False)

    @property
    def total_price(self):
        return self.quantity * self.unit_price
    
    @property
    def total_original_price(self):
        return self.quantity * self.original_price

    def __str__(self):
        return f"{self.quantity} x {self.name} in {self.cart.user.username}'s cart"
