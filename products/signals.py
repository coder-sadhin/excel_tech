from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Device
import logging

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=Device)
def device_pre_save(sender, instance, **kwargs):
    if not instance.device_ref:
        now = timezone.now()
        last_device = Device.objects.order_by("-created_at").first()
        order_number = 1 if not last_device else int(last_device.device_ref[-4:]) + 1
        instance.device_ref = f"etl{now.year % 100:02d}{order_number:06d}"

    instance.brand = instance.brand.upper()