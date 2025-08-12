from django.core.management.base import BaseCommand
from django.conf import settings
import requests

from Order.models import Order

class Command(BaseCommand):
    help = "Check and update order status from Steadfast API"

    def handle(self, *args, **kwargs):
        api_base = settings.STEADFAST_API['api_url']
        api_key = settings.STEADFAST_API['api_key']
        secret_key = settings.STEADFAST_API['secret_key']

        # Only check orders that are not delivered or cancelled
        orders = Order.objects.exclude(order_status__in=['Delivered', 'Cancelled']) \
                              .exclude(consignment_id__isnull=True)

        for order in orders:
            try:
                endpoint = f"{api_base}status_by_cid/{order.consignment_id}"
                headers = {
                    "Api-Key": api_key,
                    "Secret-Key": secret_key,
                    "Content-Type": "application/json"
                }
                response = requests.get(endpoint, headers=headers)

                if response.status_code == 200:
                    data = response.json()
                    new_status = data.get("status")

                    if new_status and new_status != order.order_status:
                        order.order_status = new_status
                        order.save(update_fields=["order_status"])
                        self.stdout.write(self.style.SUCCESS(
                            f"Order {order.order_ref} updated to {new_status}"
                        ))
                else:
                    self.stdout.write(self.style.WARNING(
                        f"Failed to check order {order.order_ref}: {response.status_code}"
                    ))

            except Exception as e:
                self.stdout.write(self.style.ERROR(
                    f"Error checking order {order.order_ref}: {e}"
                ))
