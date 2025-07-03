from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from django.db.models import Sum
from .models import Revenue, RevenueRecord

@receiver([post_save, post_delete], sender=RevenueRecord)
def update_revenue(sender, instance, **kwargs):
    created_at = instance.created_at if instance.created_at else timezone.now()
    year = created_at.year
    month = created_at.month

    # Aggregate totals from RevenueRecord for the given year and month
    aggregates = RevenueRecord.objects.filter(
        created_at__year=year,
        created_at__month=month
    ).aggregate(
        total_sell=Sum('selling_price'),
        original_total=Sum('origina_price'),
        total_discount=Sum('cuppon_discount'),
        total_profit=Sum('profit')
    )

    # Update or create Revenue record
    Revenue.objects.update_or_create(
        year=year,
        month=month,
        defaults={
            'total_sell': aggregates['total_sell'] or 0,
            'original_total': aggregates['original_total'] or 0,
            'total_discount': aggregates['total_discount'] or 0,
            'total_profit': aggregates['total_profit'] or 0,
        }
    )