from django.db import models
from django.utils import timezone
from django.utils.timezone import now
from django.conf import settings
import math


# Create your models here.
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Device_Brand(BaseModel):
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
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    icon_class = models.CharField(max_length=100, default="", help_text="e.g. fa-solid fa-mobile")

    def __str__(self):
        return self.name


# this is the model for color
class Color(BaseModel):
    name = models.CharField(max_length=50, unique=True, db_index=True)
    hex_code = models.CharField(max_length=7, default="#FFFFFF")

    def __str__(self):
        return self.name


# this is the model for device
class Device(BaseModel):
    device_ref = models.CharField(max_length=20, unique=True, primary_key=True)
    brand = models.ForeignKey(Device_Brand, on_delete=models.CASCADE, related_name="devices")
    is_featured = models.BooleanField(default=False, help_text="Is this device featured?")
    
    model_name = models.CharField(max_length=150)
    made_by = models.CharField(
        max_length=100,
        help_text="e.g., International version, Chinese version, Indian version, etc.",
    )
    available = models.BooleanField(
        default=True, help_text="Is the device available for sale?"
    )
    device_type = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="devices"
    )
    profit_margin = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    colors = models.ManyToManyField(Color, related_name="devices")
    announced_date = models.DateField(null=True, blank=True)
    release_date = models.DateField(null=True, blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["brand"]),
            models.Index(fields=["model_name"]),
            models.Index(fields=["available"]),
        ]

    def save(self, *args, **kwargs):
        if not self.device_ref:
            now = timezone.now()
            # Get the latest order number and increment
            last_device = Device.objects.order_by("-id").first()
            order_number = 1 if not last_device else last_device.id + 1

            # Format: etlYY0001 (YY = last 2 digits of year, 0001 = incrementing ID)
            self.device_ref = f"etl{now.year % 100:02d}{order_number:04d}"  # etl250007
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.brand} {self.model_name}"


# this is the model for device variant
class DeviceVariant(BaseModel):
    device = models.ForeignKey(
        Device, on_delete=models.CASCADE, related_name="variants"
    )
    ram = models.CharField(max_length=50)  # e.g., 8GB
    storage = models.CharField(max_length=50)  # e.g., 256GB, 1TB
    price = models.DecimalField(max_digits=10, decimal_places=2)

    @property
    def final_price_bdt(self):
        delivery_cost = self.device.device_type.delivery_cost
        profit_margin = self.device.profit_margin

        # Base price + delivery cost + profit
        return self.price + delivery_cost + profit_margin

    def __str__(self):
        return (
            f"{self.device.model_name} - {self.ram}+{self.storage} - {self.price} BDT"
        )


# this is the model for device image
class DeviceImage(models.Model):
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name="images")
    image_url = models.ImageField(upload_to="devices/")

    def __str__(self):
        return f"{self.device.model_name} Image"


# this is the model for networkInfo
class NetworkInfo(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="network_info"
    )

    technology = models.CharField(max_length=100)
    speed = models.CharField(max_length=100)

    bands_2g = models.CharField(max_length=200,blank=True,null=True, help_text="e.g., GSM 850 / 900 / 1800 / 1900 - SIM 1 & SIM 2")
    bands_3g_india = models.CharField(max_length=200,blank=True,null=True)
    bands_3g_global = models.CharField(max_length=200,blank=True,null=True)
    bands_4g_india = models.TextField(max_length=200,blank=True,null=True)
    bands_4g_global = models.TextField(max_length=200,blank=True,null=True)
    bands_5g_india = models.TextField(max_length=200,blank=True,null=True)
    bands_5g_global = models.TextField(max_length=200,blank=True,null=True)

    def __str__(self):
        return f"Network info for {self.device}"


# this is the model for bodyInfo
class BodyInfo(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="body_info"
    )

    dimensions = models.CharField(
        max_length=100, help_text="e.g., 161 x 73 x 8.0 mm or 8.3 mm"
    )
    weight = models.CharField(
        max_length=100, help_text="e.g., 177.5 g or 180 g (6.28 oz)"
    )
    build = models.TextField(
        help_text="e.g., Glass front (Gorilla Glass 7i), silicone polymer back (eco leather)"
    )

    sim_options = models.TextField(
        help_text="e.g., Nano-SIM + eSIM or Nano-SIM + Nano-SIM",
        max_length=200,blank=True,null=True
    )
    ip_rating = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        help_text="e.g., IP68/IP69 dust tight and water resistant",
    )
    drop_resistance = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="e.g., Drop resistant up to 1.2m",
    )
    military_grade_cert = models.CharField(
        max_length=100, blank=True, null=True, help_text="e.g., MIL-STD-810H compliant"
    )
    disclaimer = models.TextField(
        blank=True,
        null=True,
        help_text="e.g., does not guarantee ruggedness or use in extreme conditions",
    )

    def __str__(self):
        return f"Body Info for {self.device.model_name}"


# this is the model for displayInfo
class Display(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="display_info"
    )
    display_type = models.CharField(
        max_length=100, help_text="e.g., LTPO P-OLED, 120Hz, HDR10+, etc."
    )
    size = models.CharField(max_length=50, help_text="e.g., 6.67 inches")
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
        max_length=100,
        null=True,
        blank=True,
        help_text="e.g., Corning Gorilla Glass 7i",
    )

    def __str__(self):
        return f"{self.device.model_name} Display"


# this is the model for platformInfo
class Platform(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="platform_info"
    )
    os = models.CharField(
        max_length=100,
        help_text="Operating system version (e.g., Android 15, and update policy info).",
    )

    chipset_version_1 = models.CharField(
        max_length=100,
        blank=True,null=True,
        help_text="Chipset for version 1 (e.g., Mediatek Dimensity 7300).",
    )
    chipset_version_2 = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        help_text="Chipset for version 2 (if applicable).",
    )
    cpu_version_1 = models.CharField(
        max_length=200,
        help_text="CPU configuration for version 1 (e.g., Octa-core with frequencies and cores).",
    )
    cpu_version_2 = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        help_text="CPU configuration for version 2 (if applicable).",
    )
    gpu = models.CharField(
        max_length=100, help_text="GPU details (e.g., Mali-G615 MC2)."
    )

    def __str__(self):
        return f"{self.device.model_name} Platform Info"


# this is the model for memoryInfo
class Memory(BaseModel):
    # for accessing memory info, we need to link it with device variant
    # like device = Device.objects.get(id=1)
    # device_variant = device.variants.first()
    # memory_info = device_variant.memory

    device_variant = models.OneToOneField(
        "DeviceVariant",
        on_delete=models.CASCADE,
        related_name="memory",
        help_text="Links to a specific device variant (e.g., 8GB 256GB)",
    )
    card_slot = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Supported memory card slot (e.g., microSDXC) / expandable up to 1TB / no card slot",
    )
    internal_storage_type = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Storage type used, e.g., UFS 2.2",
    )

    def __str__(self):
        device = (
            self.device_variant.device
        )  # Get the related device from the device_variant
        return f"{device.model_name} - Memory Info"


# this is the model for cameraInfo
class MainCamera(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="main_camera_info",
        help_text="Links to the specific device this camera belongs to.",
    )
    camera_count = models.CharField(
        max_length=50, help_text="Number of cameras (e.g., Dual)"
    )
    camera_specs = models.TextField(
        help_text="Detailed specifications of the camera(s), including MP, aperture, sensor size, PDAF, OIS, etc."
    )
    features = models.TextField(help_text="Features like LED flash, HDR, panorama.")
    video_specs = models.TextField(
        help_text="Video capabilities, e.g., 4K@30fps, 1080p@30/60/120/240fps, gyro-EIS."
    )

    def __str__(self):
        return f"{self.device.model_name} - Main Camera"


class SelfieCamera(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="selfie_camera_info",
        help_text="Links to the specific device this selfie camera belongs to.",
    )
    camera_count = models.CharField(
        max_length=50, help_text="Number of selfie cameras (e.g., Single)"
    )
    camera_specs = models.TextField(
        help_text="Detailed specifications of the selfie camera, including MP, aperture, sensor size, etc."
    )
    features = models.TextField(help_text="Features like HDR.")
    video_specs = models.TextField(
        help_text="Video capabilities, e.g., 4K@30fps, 1080p@30fps, gyro-EIS."
    )

    def __str__(self):
        return f"{self.device.model_name} - Selfie Camera"


# this is the model for soundInfo
class Sound(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="sound_info",
        help_text="Links to the specific device this sound info belongs to.",
    )
    loudspeaker = models.CharField(
        max_length=100,
        help_text="Details about the loudspeaker, e.g., 'Yes, with stereo speakers'",
    )
    headphone_jack = models.CharField(
        max_length=100,
        help_text="Details about the headphone jack, e.g., 'No', '3.5mm jack'.",
    )

    def __str__(self):
        return f"{self.device.model_name} - Sound Info"


# this is the model for connectivityInfo
class Connectivity(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="connectivity_info",
        help_text="Links to the specific device this connectivity info belongs to.",
    )
    wlan = models.CharField(
        max_length=255,
        blank=True,null=True,
        help_text="Details about WLAN, e.g., 'Wi-Fi 802.11 a/b/g/n/ac/6, dual-band'",
    )
    bluetooth = models.CharField(
        blank=True,null=True,
        max_length=100, help_text="Details about Bluetooth, e.g., '5.4, A2DP, LE'"
    )
    gps = models.CharField(
        blank=True,null=True,
        max_length=100, help_text="Details about GPS, e.g., 'GPS, GLONASS, GALILEO'"
    )
    nfc = models.CharField(
        blank=True,null=True,
        max_length=50, help_text="NFC support, e.g., 'Yes (market/region dependent)'"
    )
    fm_radio = models.CharField(
        blank=True,null=True,
        max_length=50, help_text="FM Radio availability, e.g., 'No'"
    )
    usb = models.CharField(
        max_length=100,
        help_text="USB type and functionality, e.g., 'USB Type-C 2.0, OTG'",
    )
    infrared_port = models.BooleanField(
        default=False, help_text="Whether the device has an infrared port"
    )

    def __str__(self):
        return f" {self.device.model_name} - Connectivity Info"


# this is the model for featuresInfo
class Features(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="features_info",
        help_text="Links to the specific device this feature info belongs to.",
    )
    fingerprints = models.CharField(
        max_length=100,
        help_text="Fingerprint sensor type and location (e.g., 'Under display, optical')/no fingerprint sensor",
    )
    face_id = models.CharField(
        max_length=100, help_text="Face ID support (e.g., 'Yes, Face unlock')"
    )
    sensors = models.CharField(
        max_length=255,
        blank=True,null=True,
        help_text="List of sensors available in the device (e.g.,  accelerometer, gyro, proximity, compass')",
    )
    smart_connect = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Details about Smart Connect or Ready For support (e.g., 'Smart Connect (Ready For) support')",
    )

    def __str__(self):
        return f"{self.device.model_name} - Features & Sensors"


# this is the model for batteryInfo
class Battery(BaseModel):
    device = models.ForeignKey(
        "Device",
        on_delete=models.CASCADE,
        related_name="batteries",
        help_text="Links to the specific device this battery info belongs to.",
    )
    type = models.CharField(
        max_length=100,
        blank=True,null=True,
        help_text="The type of the battery, e.g., 'Non-removable Li-Po'.",
    )
    capacity = models.CharField(
        max_length=100,
        help_text="The battery capacity, e.g., '5200 mAh' or '5500 mAh'.",
    )
    charging = models.CharField(
        max_length=100, help_text="The charging specification, e.g., '68W wired'."
    )

    def __str__(self):
        return f"{self.device.brand} {self.device.model_name} - Battery Info"


# this is the model for device expert review
class ExpertRating(BaseModel):
    device = models.OneToOneField(
        "Device", on_delete=models.CASCADE, related_name="expert_rating"
    )
    overall_rating = models.DecimalField(max_digits=3, decimal_places=1)  # e.g., 7.8

    design = models.PositiveSmallIntegerField()  # out of 10
    display = models.PositiveSmallIntegerField()
    performance = models.PositiveSmallIntegerField()
    camera = models.PositiveSmallIntegerField()
    connectivity = models.PositiveSmallIntegerField()
    features = models.PositiveSmallIntegerField()
    battery = models.PositiveSmallIntegerField()
    usability = models.PositiveSmallIntegerField()

    @property
    def calculated_overall_rating(self):
        total = (
            self.design
            + self.display
            + self.performance
            + self.camera
            + self.connectivity
            + self.features
            + self.battery
            + self.usability
        )
        return round(total / 8.0, 1)

    def __str__(self):
        return f"Expert Rating for {self.device.model_name} - {self.overall_rating}/10"


# this is the model for description
class DeviceDescription(BaseModel):
    device = models.OneToOneField(
        "Device",
        on_delete=models.CASCADE,
        related_name="description",
        help_text="The device this description is for.",
    )
    short_description = models.TextField(
        help_text="Intro summary of the device features and capabilities."
    )
    features = models.JSONField(
        blank=True,null=True,
        help_text="A list of product features (JSON format, e.g., ['Feature 1', 'Feature 2'])"
    )
    starting_price_bdt = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Current price in Bangladeshi Taka."
    )
    image = models.ImageField(
        upload_to="product_descriptions/",
        blank=True,
        null=True,
        help_text="Upload one representative image for the device description.",
    )

    def __str__(self):
        return f"Description for {self.device.model_name}"


class Cart(BaseModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    def __str__(self):
        return f"Cart of {self.user.username}"

class CartItem(BaseModel):
    cart = models.ForeignKey(Cart, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey('Device', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    color = models.CharField(max_length=50, blank=True, null=True)
    size = models.CharField(max_length=20, blank=True, null=True)

    def total_price(self):
        price = int(self.variants.price)
        total_price = price * self.quantity
        return total_price
    
    def __str__(self):
        return f"{self.quantity} x {self.product.model_name} in {self.cart.user.username}'s cart"
    
STATUS_CHOICES = [
    ('pending', 'Pending'), 
    ('processing', 'Processing'),
    ('confirmed', 'Confirmed'),
    ('packed', 'Packed'),
    ('logistics', 'In Logistics'),
    ('waiting', 'Waiting for Delivery'),
    ('shipped', 'Shipped'), 
    ('delivered', 'Delivered'),
    ('cancelled', 'Cancelled'),
    ('completed', 'Completed')
]
class Order(BaseModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cart = models.ForeignKey('Cart', on_delete=models.CASCADE)
    order_ref = models.CharField(max_length=20, unique=True, primary_key=True)

    # Add payment fields
    recipient_name = models.CharField(max_length=255)
    phone_number = models.CharField(max_length=20)
    email = models.EmailField()
    city = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    shipping_address = models.TextField()

    order_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    order_date = models.DateTimeField(default=timezone.now)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)

    def save(self, *args, **kwargs):
        if not self.order_ref:
            now = timezone.now()
            order_number = Order.objects.filter(order_date__year=now.year).count() + 1
            self.order_ref = f"{now.year % 100:02d}{now.month:02d}{now.day:02d}{self.user.username}{order_number:02d}"
        # Recalculate total_amount based on related OrderItems
        self.total_amount = sum(item.total_price() for item in self.order_items.all())
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order {self.order_ref} by {self.user.username}"

class OrderItem(BaseModel):
    order = models.ForeignKey(Order, related_name="order_items", on_delete=models.CASCADE)
    product = models.ForeignKey('Device', on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    color = models.CharField(max_length=50, blank=True, null=True)
    size = models.CharField(max_length=20, blank=True, null=True)

    # def total_price(self):
    #     # Return Decimal without converting to int to preserve cents
    #     return self.quantity * self.product.price
    
    # def save(self, *args, **kwargs):
    #     # Save the OrderItem first
    #     super().save(*args, **kwargs)
    #     # Update the total amount of the related order
    #     if self.order:
    #         self.order.total_amount = sum(item.total_price() for item in self.order.order_items.all())
    #         self.order.save()
    def __str__(self):
        return f"{self.quantity} x {self.product.model_name} in Order {self.order.order_ref}"
