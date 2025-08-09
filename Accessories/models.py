from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator
from products.models import Category
from django.utils import timezone


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# this is the model for device
class Accessorise(BaseModel):
    name = models.CharField(max_length=100)
    model = models.CharField(max_length=255, blank=True, null=True)
    brand = models.CharField(max_length=20,blank=True, null=True, help_text="Write Product Brand Name")
    device_ref = models.CharField(max_length=20, unique=True, primary_key=True, blank=True, editable=False)
    is_featured = models.BooleanField(default=False)
    available = models.BooleanField(default=True)
    device_type = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="+")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    profit_margin = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    delivery_in_dhaka = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    delivery_out_dhaka = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, validators=[MinValueValidator(0)])
    description = models.TextField(max_length=2000, blank=True, null=True)

    class Meta:
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["device_ref"]),
            models.Index(fields=["available"]),
        ]
    
    @property
    def final_price_bdt(self):
        """Final price after applying discount"""
        original_price = self.price
        discount_amount = Decimal(self.discount)
        profit_margin = Decimal(self.profit_margin)
        return max(Decimal('0'), original_price - discount_amount + profit_margin)
    
    def save(self, *args, **kwargs):
        if not self.device_ref:
            now = timezone.now()
            last_device = Accessorise.objects.order_by("-created_at").first()
            try:
                last_number = int(last_device.device_ref[-6:]) if last_device and last_device.device_ref else 0
            except (ValueError, AttributeError):
                last_number = 0
            order_number = last_number + 1
            self.device_ref = f"etl-a-{now.year % 100:02d}{order_number:06d}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name}"


class AccessoryColorStock(BaseModel):
    accessory = models.ForeignKey(Accessorise, on_delete=models.CASCADE, related_name="color_stocks")
    name = models.CharField(max_length=50, blank=True, null=True, default='Unknown')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    profit_margin = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    image_url = models.ImageField(upload_to="accessorise/")
    stock = models.PositiveIntegerField(default=0)

    @property
    def final_p_bdt(self):
        """Final price after applying discount"""
        original_price = self.price
        discount_amount = Decimal(self.accessory.discount)
        profit_margin = Decimal(self.profit_margin)
        return max(Decimal('0'), original_price - discount_amount + profit_margin)


    def __str__(self):
        return f"{self.accessory.name} - {self.name} (Stock: {self.stock})"
    
class AFeatures(BaseModel):
    accessorise = models.OneToOneField(Accessorise, on_delete=models.CASCADE, related_name="features")
    brand = models.CharField(max_length=20, blank=True, null=True)
    speaker = models.CharField(max_length=100, blank=True, null=True)
    model = models.CharField(max_length=100, blank=True, null=True)
    made_by = models.CharField(max_length=100, blank=True, null=True)
    weight = models.CharField(max_length=100, blank=True, null=True)
    battery = models.CharField(max_length=100, blank=True, null=True)
    charging_port = models.CharField(max_length=100, blank=True, null=True)
    Charging = models.CharField(max_length=100, blank=True, null=True)
    charging_time = models.CharField(max_length=100, blank=True, null=True)
    working_time = models.CharField(max_length=100, blank=True, null=True)
    dimensions = models.CharField(max_length=100, blank=True, null=True)
    display = models.CharField(max_length=100, blank=True, null=True)
    resolution = models.CharField(max_length=100, blank=True, null=True)
    os = models.CharField(max_length=100, blank=True, null=True)
    processor = models.CharField(max_length=100, blank=True, null=True)
    memory = models.CharField(max_length=100, blank=True, null=True)
    connectivity = models.CharField(max_length=100, blank=True, null=True)
    sensors = models.CharField(max_length=100, blank=True, null=True)
    warranty = models.CharField(max_length=100, blank=True, null=True)
    other_info = models.TextField(max_length=500, blank=True, null=True)

