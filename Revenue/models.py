from django.db import models
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from django.contrib.contenttypes.fields import GenericForeignKey
from django.db import transaction

class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

# Create your models here.
class Revenue(BaseModel):
    year = models.PositiveIntegerField()
    month = models.PositiveIntegerField()
    total_sell = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    original_total = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total_discount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    total_profit = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    def __str__(self):
        return f"{self.total_profit}"
    
class SequentialNum(BaseModel):
    year = models.IntegerField()
    month = models.IntegerField()
    current_number = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("year", "month")

    def __str__(self):
        return f"SequentialNumber for {self.year}-{self.month:02d}: {self.current_number}"
    
class RevenueRecord(BaseModel):
    # Link to any model (Shipment or Currency or Service)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE, null=True, blank=True)
    object_id = models.CharField(max_length=20)
    content_object = GenericForeignKey('content_type', 'object_id')
    product_name = models.CharField(max_length=100, blank=True, null=True)
    product_type = models.CharField(max_length=255, null=True, blank=True)
    reference_number = models.CharField(max_length=255, null=True, blank=True)
    origina_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    selling_price = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    quantity = models.PositiveIntegerField(default=1, blank=True, null=True)
    cuppon_discount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    profit = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    def generate_tracking_number(self):
        now = timezone.now()
        year = now.year
        short_year = year % 100  # Get last two digits of the year
        month = now.month
        with transaction.atomic():
            sequential_number, created = SequentialNum.objects.select_for_update().get_or_create(
                year=year,
                month=month,
                defaults={"current_number": 0}
            )
            sequential_number.current_number += 1
            sequential_number.save()
            padded_number = f"{sequential_number.current_number:03d}"
            prefix = 'EXT-T'
            return f"{prefix}-{short_year}{month:02d}{padded_number}"

    def save(self, *args, **kwargs):
        if not self.reference_number:
            self.reference_number = self.generate_tracking_number()
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product_name} -Profit - BDT{self.profit}"