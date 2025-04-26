from django.db import models
from django.utils import timezone
from datetime import datetime
from django.utils.timezone import now
from django.conf import settings
from decimal import Decimal
import math
from django.db.models import Sum, F
from django.core.validators import MinValueValidator

from Coupon.models import Coupon
from products.models import Cart, Device, DeviceVariant


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# this is the model for order
class SequentialNumber(models.Model):
    year = models.IntegerField()
    month = models.IntegerField()
    current_number = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("year", "month")  # Ensure only one record per year-month

    def __str__(self):
        return f"SequentialNumber for {self.year}-{self.month:02d}: {self.current_number}"


class Order(BaseModel):
    Delivery_type_CHOICES = [
        ("cod", "Cash on Delivery"),
        ("preorder", "Pre-order"),
        ("prepaid", "Pyment Now"),
    ]
    delivery_type = models.CharField(max_length=100, choices=Delivery_type_CHOICES, default="cod", help_text="chooce delivery type")

    PAYMENT_METHOD_CHOICES = [
        ("wallet", "Pay from Wallet"),
        ("mobile_banking", "Mobile Banking"),
        ("bank_transfer", "Bank Transfer"),
    ]
    MOBILE_BANK_CHOICES = [
        ("bkash", "Bkash"),
        ("rocket", "Rocket"),
        ("nogod", "Nogod"),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)

    # For mobile banking
    mobile_bank = models.CharField(max_length=20, choices=MOBILE_BANK_CHOICES, blank=True, null=True)
    mobile_account_number = models.CharField(max_length=50, blank=True, null=True)
    reference_id = models.CharField(max_length=50, blank=True, null=True)

    # For bank transfer
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    account_holder_name = models.CharField(max_length=100, blank=True, null=True)
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    receipt_image = models.ImageField(upload_to="receipts/", blank=True, null=True)

    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending Verification"),
        ("verified", "Payment Verified"),
        ("rejected", "Payment Rejected"),
    ]
    payment_later = models.BooleanField(default=False, help_text="If True, payment will be verified later")
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending")
    
    ORDER_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]
    order_status = models.CharField(max_length=20, choices=ORDER_STATUS_CHOICES, default="pending")

    # Order Tracking
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    cat_char = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 'Smartphone > S', 'Tablet > T', etc.")
    order_ref = models.CharField(max_length=100, unique=True, blank=True, null=True)
    
    # Customer Information
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    full_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    notes = models.TextField(blank=True, null=True)

    # Pyment Amount Checker
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)   # How much customer already paid
    amount_due = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)    # How much customer still needs to pay
    
    # Device Total Price
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)  # What the customer needs to pay
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)   # Your internal cost (profit calculation)

    # after apply coupon
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, blank=True, null=True)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    
    def __str__(self):
        return f"Order #{self.id} by {self.user.username if self.user else 'Guest'}"
    
    def get_status_display(self):
        return dict(self.ORDER_STATUS_CHOICES).get(self.order_status, self.order_status)

    def calculate_total_price(self):
        # Called after order is saved and OrderItems are created
        return self.items.aggregate(total=Sum("total_price"))["total"] or Decimal("0.00")
    
    def calculate_total_cost(self):
        # Called after order is saved and OrderItems are created
        return self.items.aggregate(total=Sum("total_cost"))["total"] or Decimal("0.00")

    def generate_order_ref(self):
        now = datetime.now()
        year = now.year
        month = now.month
        sequential_number, created = SequentialNumber.objects.get_or_create(
            year=year,
            month=month,
            defaults={"current_number": 0}
        )
        sequential_number.current_number += 1
        sequential_number.save()
        padded_number = f"{sequential_number.current_number:05d}"
        return f"EXT-{self.categories_charecteristics}-{year}{month:02d}-{padded_number}"

    def save(self, *args, **kwargs):
        # Calculate total price and cost before saving
        is_new = self.pk is None
        old_status = None

        if not is_new:
            try:
                old_status = Order.objects.get(pk=self.pk).status
            except Order.DoesNotExist:
                pass
        # 🚫 Do NOT access self.items or any reverse relations here
        if not self.order_ref:
            self.order_ref = self.generate_order_ref()
        
        super().save(*args, **kwargs)
        
        if is_new or (old_status and old_status != self.status):
            OrderStatusHistory.objects.create(order=self, status=self.status)
            

class OrderItem(BaseModel):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Device, on_delete=models.SET_NULL, null=True, blank=True)

    product_name= models.CharField(max_length=255, help_text="Product name to display")
    variant = models.ForeignKey(DeviceVariant, on_delete=models.SET_NULL, null=True, blank=True)
    model_name = models.CharField(max_length=255, help_text="Unique model identifier")
    brand = models.CharField(max_length=100, blank=True, null=True, default="Unknown", help_text="Brand name of the product")
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    color = models.CharField(max_length=50, blank=True, null=True, help_text="Color of the product")

    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f"{self.quantity} x {self.name if self.name else 'Unknown Product'}"

    def save(self, *args, **kwargs):
        self.total_price = Decimal(self.unit_price) * self.quantity
        self.total_cost = Decimal(self.cost_price) * self.quantity
        super().save(*args, **kwargs)

class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, related_name="status_history", on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=Order.ORDER_STATUS_CHOICES)
    changed_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.order} changed to {self.get_status_display()} on {self.changed_at.strftime('%Y-%m-%d %H:%M:%S')}"