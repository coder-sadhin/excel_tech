from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.utils import timezone
from .models import WalletTransaction
import logging

logger = logging.getLogger(__name__)


@receiver(pre_save, sender=WalletTransaction)
def wallet_transaction_pre_save(sender, instance, **kwargs):
    """Generate a custom transaction_id before saving."""
    if not instance.transaction_id:
        from django.db import transaction
        logger.debug(f"Generating transaction_id for WalletTransaction")
        try:
            with transaction.atomic():
                now = timezone.now()
                # Lock the table to avoid race conditions
                last_trans = WalletTransaction.objects.select_for_update().order_by("-created_at").first()
                order_number = 1 if not last_trans else int(last_trans.transaction_id[-6:]) + 1
                instance.transaction_id = f"ETL-T-{now.year % 100:02d}{order_number:06d}"
                logger.debug(f"Generated transaction_id: {instance.transaction_id}")
        except Exception as e:
            logger.error(f"Failed to generate transaction_id: {str(e)}")
            raise