from django.db import models
from django.forms import ValidationError
from django.utils import timezone
from datetime import datetime
from django.utils.timezone import now
from django.conf import settings
from decimal import Decimal
import math
from django.db.models import Sum, F
from django.core.validators import MinValueValidator
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from Core.models import Category, Color, Coupon


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# this is the model for device
class Device(BaseModel):
    device_ref = models.CharField(max_length=20, unique=True, primary_key=True, blank=True, help_text="Auto generated device reference number")
    brand = models.CharField(max_length=20, help_text="Write Product Brand Name")
    is_featured = models.BooleanField(default=False, help_text="Is this device featured?")
    
    model_name = models.CharField(max_length=150)
    made_by = models.CharField(
        max_length=100, blank=True, null=True, help_text="e.g., International version, Chinese version, Indian version, etc.",
    )
    available = models.BooleanField(
        default=True, help_text="Is the device available for sale?"
    )
    device_type = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="devices"
    )
    profit_margin = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    colors = models.ManyToManyField(Color, related_name="devices")
    description = models.TextField(max_length=500, blank=True, null=True, help_text="e.g., 'This is a great device with amazing features.'")
    created_at = models.DateTimeField(auto_now_add=True)  # Add this field for ordering

    class Meta:
        indexes = [
            models.Index(fields=["brand"]),
            models.Index(fields=["model_name"]),
            models.Index(fields=["available"]),
        ]
    
    # @property
    # def final_price_bdt(self):
    #     delivery_cost = Decimal(self.device_type.delivery_cost)
    #     profit_margin = Decimal(self.profit_margin)
    #     return self.price + delivery_cost + profit_margin

    def __str__(self):
        return f"{self.brand} {self.model_name}"

# this is the model for device variant
class DeviceVariant(BaseModel):
    device = models.ForeignKey(
        Device, on_delete=models.CASCADE, related_name="variants"
    )

    ram = models.CharField(max_length=50, null=True, blank=True)  # e.g., 8GB
    storage = models.CharField(max_length=50, null=True, blank=True)  # e.g., 256GB, 1TB
    price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def final_price_bdt(self):
        delivery_cost = self.device.delivery_cost
        profit_margin = self.device.profit_margin
        return self.price + delivery_cost + profit_margin

    def __str__(self):
        return f"{self.device.model_name} - {self.ram}+{self.storage} - {self.price} BDT"
    
# this is the model for color base stock
class ColorStock(BaseModel):
    variant = models.ForeignKey(
        DeviceVariant, on_delete=models.CASCADE, related_name="color_stocks"
    )
    color = models.CharField(max_length=50)  # e.g., "Black", "Silver"
    stock = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.variant} - {self.color}: {self.stock}"

# this is the model for device image
class DeviceImage(BaseModel):  # Inherit from BaseModel
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="images")
    image_url = models.ImageField(upload_to="devices/")

    def __str__(self):
        return f"{self.device.model_name} Image"

# this is the model for bodyInfo
class BodyInfo(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="body_info"
    )

    dimensions = models.CharField(
        max_length=100, blank=True, null=True, help_text="e.g., 161 x 73 x 8.0 mm or 8.3 mm"
    )
    weight = models.CharField(
        max_length=100, blank=True, null=True, help_text="e.g., 177.5 g or 180 g (6.28 oz)"
    )
    build = models.TextField(
        max_length=100, blank=True, null=True, help_text="e.g., Glass front (Gorilla Glass 7i), silicone polymer back (eco leather)"
    )
    sim_options = models.TextField(
        max_length=200, blank=True, null=True, help_text="e.g., Nano-SIM + eSIM or Nano-SIM + Nano-SIM",
    )
    ip_rating = models.CharField(
        max_length=50, blank=True, null=True, help_text="e.g., IP68/IP69 dust tight and water resistant",
    )
    drop_resistance = models.CharField(max_length=100, blank=True, null=True, help_text="e.g., Drop resistant up to 1.2m",
    )
    military_grade_cert = models.CharField(
        max_length=100, blank=True, null=True, help_text="e.g., MIL-STD-810H compliant"
    )
    disclaimer = models.TextField(
        max_length=50, blank=True, null=True, help_text="e.g., does not guarantee ruggedness or use in extreme conditions",
    )

    def __str__(self):
        return f"Body Info for {self.device.model_name}"

# this is the model for displayInfo
class Display(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="display_info"
    )
    
    display_type = models.CharField(
        max_length=100, null=True, blank=True, help_text="e.g., LTPO P-OLED, 120Hz, HDR10+, etc."
    )
    size = models.CharField(max_length=50, null=True, blank=True, help_text="e.g., 6.67 inches")
    screen_to_body_ratio = models.CharField(
        max_length=50, null=True, blank=True, help_text="e.g., ~91.4%"
    )
    resolution = models.CharField(max_length=100, help_text="e.g., 1220 x 2712 pixels")
    aspect_ratio = models.CharField(
        max_length=50, null=True, blank=True, help_text="e.g., 20:9"
    )
    pixel_density = models.CharField(
        max_length=50, null=True, blank=True, help_text="e.g., ~450 ppi"
    )
    refresh_rate = models.CharField(
        max_length=50, null=True, blank=True, help_text="e.g., 120Hz"
    )
    protection = models.CharField(
        max_length=100, null=True, blank=True, help_text="e.g., Corning Gorilla Glass 7i"
    )

    def __str__(self):
        return f"{self.device.model_name} Display"

# this is the model for platformInfo
class Platform(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="platform_info"
    )

    os = models.CharField(
        max_length=100, null=True, blank=True, help_text="Operating system version (e.g., Android 15, and update policy info).",
    )
    chipset_version_1 = models.CharField(
        max_length=100, blank=True, null=True, help_text="Chipset for version 1 (e.g., Mediatek Dimensity 7300).",
    )
    chipset_version_2 = models.CharField(
        max_length=100, null=True, blank=True, help_text="Chipset for version 2 (if applicable).",
    )
    cpu_version_1 = models.CharField(
        max_length=200, null=True, blank=True, help_text="CPU configuration for version 1 (e.g., Octa-core with frequencies and cores).",
    )
    cpu_version_2 = models.CharField(
        max_length=200, null=True, blank=True, help_text="CPU configuration for version 2 (if applicable).",
    )
    gpu = models.CharField(
        max_length=100, null=True, blank=True, help_text="GPU details (e.g., Mali-G615 MC2)."
    )

    def __str__(self):
        return f"{self.device.model_name} Platform Info"

# this is the model for memoryInfo
class Memory(BaseModel):
    device_variant = models.OneToOneField(
        "DeviceVariant",
        on_delete=models.CASCADE,
        related_name="memory",
        help_text="Links to a specific device variant (e.g., 8GB 256GB)",
    )
    card_slot = models.CharField(
        max_length=100, blank=True, null=True, help_text="Supported memory card slot (e.g., microSDXC) / expandable up to 1TB / no card slot",
    )
    internal_storage_type = models.CharField(
        max_length=100, blank=True, null=True, help_text="Storage type used, e.g., UFS 2.2",
    )

    def __str__(self):
        device = (
            self.device_variant.device
        )  # Get the related device from the device_variant
        return f"{device.model_name} - Memory Info"

CAMERA_COUNT_CHOICES = [
    ("Single", "Single"),
    ("Dual", "Dual"),
    ("Triple", "Triple"),
    ("Quad", "Quad"),
]

# this is the model for cameraInfo
class MainCamera(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="main_camera_info",
        help_text="Links to the specific device this camera belongs to.",
    )

    camera_count = models.CharField(max_length=20, choices=CAMERA_COUNT_CHOICES, blank=True, null=True)
    camera_specs = models.TextField(
       max_length=50, null=True, blank=True, help_text="Detailed specifications of the camera(s), including MP, aperture, sensor size, PDAF, OIS, etc."
    )
    features = models.TextField(
        max_length=50, null=True, blank=True, help_text="Features like LED flash, HDR, panorama."
    )
    video_specs = models.TextField(
        max_length=50, null=True, blank=True, help_text="Video capabilities, e.g., 4K@30fps, 1080p@30/60/120/240fps, gyro-EIS."
    )

    def __str__(self):
        return f"{self.device.model_name} - Main Camera"

class SelfieCamera(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="selfie_camera_info",
        help_text="Links to the specific device this selfie camera belongs to.",
    )
    camera_count = models.CharField(max_length=20, choices=CAMERA_COUNT_CHOICES, blank=True, null=True)
    camera_specs = models.TextField(
        max_length=50, null=True, blank=True, help_text="Detailed specifications of the selfie camera, including MP, aperture, sensor size, etc."
    )
    features = models.TextField(max_length=50, null=True, blank=True, help_text="Features like HDR.")
    video_specs = models.TextField(
        max_length=50, null=True, blank=True, help_text="Video capabilities, e.g., 4K@30fps, 1080p@30fps, gyro-EIS."
    )

    def __str__(self):
        return f"{self.device.model_name} - Selfie Camera"

# this is the model for soundInfo
class Sound(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="sound_info",
        help_text="Links to the specific device this sound info belongs to.",
    )
    loudspeaker = models.CharField(
        max_length=50, null=True, blank=True, help_text="Details about the loudspeaker, e.g., 'Yes, with stereo speakers'",
    )
    headphone_jack = models.CharField(
        max_length=50, null=True, blank=True, help_text="Details about the headphone jack, e.g., 'No', '3.5mm jack'.",
    )

    def __str__(self):
        return f"{self.device.model_name} - Sound Info"

# this is the model for connectivityInfo
class Connectivity(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="connectivity_info",
        help_text="Links to the specific device this connectivity info belongs to.",
    )

    wlan = models.CharField(
        max_length=255, blank=True, null=True, help_text="Details about WLAN, e.g., 'Wi-Fi 802.11 a/b/g/n/ac/6, dual-band'",
    )
    bluetooth = models.CharField(
        max_length=50, null=True, blank=True, help_text="Details about Bluetooth, e.g., '5.4, A2DP, LE'"
    )
    gps = models.CharField(
        max_length=50, null=True, blank=True, help_text="Details about GPS, e.g., 'GPS, GLONASS, GALILEO'"
    )
    nfc = models.CharField(
        max_length=50, null=True, blank=True, help_text="NFC support, e.g., 'Yes (market/region dependent)'"
    )
    fm_radio = models.CharField(
        max_length=50, null=True, blank=True, help_text="FM Radio availability, e.g., 'No'"
    )
    usb = models.CharField(
        max_length=50, null=True, blank=True, help_text="USB type and functionality, e.g., 'USB Type-C 2.0, OTG'",
    )
    infrared_port = models.BooleanField(
        default=False, help_text="Whether the device has an infrared port"
    )

    def __str__(self):
        return f" {self.device.model_name} - Connectivity Info"

# this is the model for featuresInfo
class Features(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="features_info",
        help_text="Links to the specific device this feature info belongs to.",
    )
    
    fingerprints = models.CharField(
        max_length=50, null=True, blank=True, help_text="Fingerprint sensor type and location (e.g., 'Under display, optical')/no fingerprint sensor",
    )
    face_id = models.CharField(
        max_length=50, null=True, blank=True, help_text="Face ID support (e.g., 'Yes, Face unlock')"
    )
    sensors = models.CharField(
        max_length=255, blank=True, null=True, help_text="List of sensors available in the device (e.g.,  accelerometer, gyro, proximity, compass')",
    )
    smart_connect = models.CharField(
        max_length=50, null=True, blank=True, help_text="Details about Smart Connect or Ready For support (e.g., 'Smart Connect (Ready For) support')",
    )

    def __str__(self):
        return f"{self.device.model_name} - Features & Sensors"

# this is the model for batteryInfo
class Battery(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="batteries",
        help_text="Links to the specific device this battery info belongs to.",
    )
    type = models.CharField(
        max_length=50, null=True, blank=True, help_text="The type of the battery, e.g., 'Non-removable Li-Po'.",
    )
    capacity = models.CharField(
        max_length=50, null=True, blank=True, help_text="The battery capacity, e.g., '5200 mAh' or '5500 mAh'.",
    )
    charging = models.CharField(
        max_length=50, null=True, blank=True, help_text="The charging specification, e.g., '68W wired'."
    )

    def __str__(self):
        return f"{self.device.brand} {self.device.model_name} - Battery Info"



# this is the model for cart
class Cart(BaseModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    # apply coupon 
    coupon = models.ForeignKey('Core.Coupon', on_delete=models.SET_NULL, blank=True, null=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    # total price after discount
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def __str__(self):
        return f"Cart of {self.user.username}"
    
    def update_total(self):
        subtotal = sum(item.total_price for item in self.items.all())
        self.total_price = max(Decimal('0.00'), subtotal - Decimal(self.discount or 0))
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
        self.save()

class CartItem(BaseModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.CharField(max_length=20)
    product = GenericForeignKey('content_type', 'object_id')
    name = models.CharField(max_length=255)
    color = models.CharField(max_length=50, blank=True, null=True)
    model = models.CharField(max_length=255, blank=True, null=True)
    ram = models.CharField(max_length=50, blank=True, null=True)
    storage = models.CharField(max_length=50, blank=True, null=True)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    is_preorder = models.BooleanField(default=False)

    @property
    def total_price(self):
        return self.quantity * self.unit_price

    def __str__(self):
        return f"{self.quantity} x {self.product.model_name} in {self.cart.user.username}'s cart"
