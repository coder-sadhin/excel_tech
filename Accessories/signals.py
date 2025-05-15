from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Accessorise

# @receiver(pre_save, sender=Accessorise)
# def accessorise_pre_save(sender, instance, **kwargs):
#     if not instance.device_ref:
#         now = timezone.now()
#         last_device = Accessorise.objects.order_by("-created_at").first()
#         try:
#             last_number = int(last_device.device_ref[-6:]) if last_device and last_device.device_ref else 0
#         except (ValueError, AttributeError):
#             last_number = 0
#         order_number = last_number + 1
#         instance.device_ref = f"etl-a-{now.year % 100:02d}{order_number:06d}"