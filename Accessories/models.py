from django.db import models
from decimal import Decimal
from django.core.validators import MinValueValidator
from products.models import Category, Color
from django.utils import timezone


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# this is the model for device
class Accessorise(BaseModel):
    name= models.CharField(max_length=100, help_text="e.g., 'iPhone 12 Pro Max'")
    device_ref = models.CharField(max_length=20, unique=True, primary_key=True, blank=True, editable=False)
    is_featured = models.BooleanField(default=False, help_text="Is this device featured?") 
    
    available = models.BooleanField(
        default=True, help_text="Is the device available for sale?"
    )
    device_type = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="+", help_text="Select the device Category"
    )
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    profit_margin = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, validators=[MinValueValidator(0)])
    colors = models.ManyToManyField(Color, related_name="accessory_devices", blank=True, help_text="Select the colors available for this device")
    description = models.TextField(max_length=500, blank=True, null=True, help_text="e.g., 'This is a great device with amazing features.'")
    created_at = models.DateTimeField(auto_now_add=True)  # Add this field for ordering

    class Meta:
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["device_ref"]),
            models.Index(fields=["available"]),
        ]
    
    @property
    def final_price_bdt(self):
        delivery_cost = Decimal(self.delivery_cost)
        profit_margin = Decimal(self.profit_margin)
        return self.price + delivery_cost + profit_margin
    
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


# this is the model for device image
class AccessoriseImage(BaseModel):  # Inherit from BaseModel
    accessorise = models.ForeignKey(Accessorise, on_delete=models.CASCADE, related_name="images")
    image_url = models.ImageField(upload_to="accessorise/")

    def __str__(self):
        return f"{self.accessorise.name} Image"
    
class AFeatures(BaseModel):
    accessorise = models.OneToOneField(
        "Accessorise", on_delete=models.CASCADE, related_name="features"
    )

    brand = models.CharField(max_length=20, blank=True, null=True, help_text="Write Product Brand Name")
    speaker = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 2 in 1 Wireless Charger Speaker")
    model = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., WiWU Wi-W021 2 in 1 Wireless Charger Speaker")
    made_by = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., ABS+PC")
    weight = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 1.5kg")

    battery = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 1500mAh")
    charging_port = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Type-C")
    Charging = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Wireless 5W | 7.5W | 10W | 15W")
    charging_time = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 2-3 hours")
    working_time = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 8-10 hours")
    
    dimensions = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 200*200*50mm")
    display = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., IPS")
    resolution = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 1920*1080")
    
    os = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Android 11")
    processor = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Android Wear OS 4, One UI Watch 5")
    memory = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 4GB RAM | 64GB ROM")
    connectivity = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Bluetooth 5.0")
    sensors = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Accelerometer, gyro, heart rate, barometer, altimeter, compass, SpO2, temperature (skin)")
    
    warranty = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., 1 Year")
    other_info = models.TextField(max_length=500, blank=True, null=True, help_text="e.g., 'This is a great device with amazing features.'")