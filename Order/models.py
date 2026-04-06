from django.db import models
from django.utils import timezone
from datetime import datetime
from django.utils.timezone import now
from django.conf import settings
from decimal import Decimal
import math
from django.db.models.signals import post_save
from django.db.models import Sum, F
from django.core.validators import MinValueValidator
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from Cart.models import Cart
from Core.models import Coupon
from products.models import Device, DeviceVariant
from django.dispatch import receiver
from simple_history.models import HistoricalRecords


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
        ("cod", "COD"),
        ("preorder", "Pre-order"),
        ("prepaid", "Pay Now"),
        ("incash", "InStore Cash Payment"),
    ]
    delivery_type = models.CharField(max_length=100, choices=Delivery_type_CHOICES, default="cod")

    PAYMENT_METHOD_CHOICES = [
        ("wallet", "Pay from Wallet"),
        ("mobile_banking", "Mobile Banking"),
        ("bank_transfer", "Bank Transfer"),
        ("combined", "Combined Payment"),
        ("cash", "Store Cash Payment")
    ]
    MOBILE_BANK_CHOICES = [
        ("bkash", "Bkash"),
        ("rocket", "Rocket"),
        ("nogod", "Nogod"),
    ]
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, blank=True, null=True)

    mobile_bank = models.CharField(max_length=20, choices=MOBILE_BANK_CHOICES, blank=True, null=True)
    mobile_account_number = models.CharField(max_length=50, blank=True, null=True)
    reference_id = models.CharField(max_length=50, blank=True, null=True)
    bank_name = models.CharField(max_length=100, blank=True, null=True)
    account_holder_name = models.CharField(max_length=100, blank=True, null=True)
    bank_account_number = models.CharField(max_length=50, blank=True, null=True)
    receipt_image = models.ImageField(upload_to="receipts/", blank=True, null=True)

    PAYMENT_STATUS_CHOICES = [
        ("pending", "Pending"),
        ("verified", "Verified"),
        ("rejected", "Rejected"),
    ]
    payment_later = models.BooleanField(default=False)
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default="pending")

    ORDER_STATUS_CHOICES = [
        # Internal statuses
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("processing", "Processing"),
        ("waiting_for_shipment", "Waiting for Shipment"),
        ("shipped", "Shipped"),
        ("out_for_delivery", "Out for Delivery"),

        # Delivered statuses
        ("delivered", "Delivered"),
        ("delivered_approval_pending", "Delivered - Approval Pending"),
        ("partial_delivered", "Partially Delivered"),
        ("partial_delivered_approval_pending", "Partially Delivered - Approval Pending"),

        # Cancelled statuses
        ("cancelled", "Cancelled"),
        ("cancelled_approval_pending", "Cancelled - Approval Pending"),

        # Unknown & Hold statuses
        ("unknown", "Unknown"),
        ("unknown_approval_pending", "Unknown - Approval Pending"),
        ("hold", "On Hold"),
        ("in_review", "In Review"),
    ]
    order_status = models.CharField(max_length=100, choices=ORDER_STATUS_CHOICES, default="pending")

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    order_ref = models.CharField(max_length=100, unique=True, blank=True, null=True)
    # Fields for Steadfast API integration
    consignment_id = models.CharField(max_length=100, blank=True, null=True, default="N/A")
    tracking_code = models.CharField(max_length=100, blank=True, null=True, default="N/A")
    
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    full_address = models.CharField(max_length=255)
    notes = models.TextField(blank=True, null=True)

    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    pay_form_wallet = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    pay_form_mobile_bank = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    pay_form_bank_transfer = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    amount_due = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    coupon = models.ForeignKey(Coupon, on_delete=models.SET_NULL, blank=True, null=True)
    delivery_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    cod_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    revenue = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    
    # Add history tracking
    history = HistoricalRecords()

    def __str__(self):
        return f"Order #{self.id} by {self.user.username if self.user else 'Guest'}"
    
    def get_status_display(self):
        return dict(self.ORDER_STATUS_CHOICES).get(self.order_status, self.order_status)

    def calculate_total_revenue(self):
        return self.total_price - self.total_cost
    
    def calculate_total_cost(self):
        return self.items.aggregate(total=Sum("total_cost"))["total"] or Decimal("0.00")

    def generate_order_ref(self):
        from datetime import datetime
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
        return f"EXT-{year}{month:02d}-{padded_number}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if not self.order_ref:
            self.order_ref = self.generate_order_ref()

        self.revenue = self.calculate_total_revenue()
        super().save(*args, **kwargs)
        
        # If it's a new order, create initial status history
        if is_new:
            OrderStatusHistory.objects.create(
                order=self,
                status=self.order_status,
            )

class OrderItem(BaseModel):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.CharField(max_length=20)
    product = GenericForeignKey('content_type', 'object_id')
    product_name = models.CharField(max_length=255)
    variant = models.ForeignKey(DeviceVariant, on_delete=models.SET_NULL, null=True, blank=True)
    model_name = models.CharField(max_length=255)
    brand = models.CharField(max_length=100, blank=True, null=True, default="Unknown")
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    color = models.CharField(max_length=50, blank=True, null=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    original_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    shipping_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f"{self.quantity} x {self.product_name if self.product_name else 'Unknown Product'}"
    
    def get_display_image(self):
        """Returns the best image URL for this order item"""
        # For Devices with Variant
        if self.variant:
            color_stocks = self.variant.color_stocks.all()
            # First try exact color match
            for stock in color_stocks:
                if stock.name and stock.name.lower() == str(self.color or '').lower():
                    if stock.image_url:
                        return stock.image_url.url
            
            # Fallback to first stock that has image
            for stock in color_stocks:
                if stock.image_url:
                    return stock.image_url.url

        # For Accessories (or any product with color_stocks)
        if hasattr(self.product, 'color_stocks'):
            color_stocks = self.product.color_stocks.all()
            for stock in color_stocks:
                if stock.name and stock.name.lower() == str(self.color or '').lower():
                    if stock.image_url:
                        return stock.image_url.url
            
            for stock in color_stocks:
                if stock.image_url:
                    return stock.image_url.url

        # Final fallback image
        return "https://via.placeholder.com/300x300?text=No+Image"

    def save(self, *args, **kwargs):
        self.total_price = Decimal(self.unit_price) * self.quantity
        self.total_cost = Decimal(self.original_price) * self.quantity
        super().save(*args, **kwargs)

# OrderStatusHistory model updated to include all relevant order details
class OrderStatusHistory(models.Model):
    order = models.ForeignKey(Order, related_name="status_history", on_delete=models.CASCADE)
    status = models.CharField(max_length=100, choices=Order.ORDER_STATUS_CHOICES)
    changed_at = models.DateTimeField(default=timezone.now)
    delivery_type = models.CharField(max_length=100, default="cod")  # Add default value
    payment_method = models.CharField(max_length=20, blank=True, null=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    final_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"{self.order} changed to {self.get_status_display()} on {self.changed_at.strftime('%Y-%m-%d %H:%M:%S')}"

    def save(self, *args, **kwargs):
        # Prevent updates to existing history records
        if self.pk:
            raise ValueError("Order history records are immutable and cannot be updated.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        # Prevent deletion of history records
        raise ValueError("Order history records cannot be deleted.")

# Signal to automatically create a history record whenever an order is created or updated
@receiver(post_save, sender=Order)
def create_order_history(sender, instance, created, **kwargs):
    OrderStatusHistory.objects.create(
        order=instance,
        status=instance.order_status,
        delivery_type=instance.delivery_type,
        payment_method=instance.payment_method,
        total_price=instance.total_price,
        total_cost=instance.total_cost,
        final_price=instance.final_price,
        user=instance.user,
    )