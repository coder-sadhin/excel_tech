from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Device

@receiver(pre_save, sender=Device)
def generate_device_ref(sender, instance, **kwargs):
    if not instance.device_ref:
        now = timezone.now()
        year_prefix = f"etl{now.year % 100:02d}"
        
        last_device = Device.objects.filter(device_ref__startswith=year_prefix).order_by('-device_ref').first()
        
        if last_device:
            last_number = int(last_device.device_ref[-4:])
            order_number = last_number + 1
        else:
            order_number = 1

        instance.device_ref = f"{year_prefix}{order_number:04d}"
