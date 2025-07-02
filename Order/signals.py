from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType
from .models import Order, OrderItem
from products.models import Device
from Accessories.models import Accessorise
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

@receiver(pre_save, sender=Order)
def store_previous_status(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_instance = Order.objects.get(pk=instance.pk)
            instance._old_status = old_instance.order_status
        except Order.DoesNotExist:
            instance._old_status = None
    else:
        instance._old_status = None

def update_deduct_stock(instance):
    for order_item in instance.items.all():
        try:
            quantity = order_item.quantity
            color = order_item.color
            content_type = order_item.content_type
            object_id = order_item.object_id
            if content_type == ContentType.objects.get_for_model(Device):
                # Handle Device stock
                device = Device.objects.get(device_ref=object_id)
                
                variant = device.variants.get(ram=order_item.variant.ram, storage=order_item.variant.storage)
                color_stock = variant.color_stocks.filter(color__name__iexact=color).first()
                if not color_stock:
                    print(f"Error: Color stock for Device {device.device_ref}, color {color} not found.")
                    continue
                if color_stock.stock < quantity:
                    print(f"Error: Insufficient stock for Device {device.device_ref}, color {color}. Available: {color_stock.stock}, Required: {quantity}")
                    continue
                color_stock.stock -= quantity
                color_stock.save()
                print(f"Decreased stock for Device {device.device_ref}, color {color} by {quantity}. New stock: {color_stock.stock}")

            elif content_type == ContentType.objects.get_for_model(Accessorise):
                # Handle Accessorise stock
                accessory = Accessorise.objects.get(device_ref=object_id)
                color_stock = accessory.color_stocks.filter(color__name__iexact=color).first()
                if not color_stock:
                    print(f"Error: Color stock for Accessory {accessory.device_ref}, color {color} not found.")
                    continue
                if color_stock.stock < quantity:
                    print(f"Error: Insufficient stock for Accessory {accessory.device_ref}, color {color}. Available: {color_stock.stock}, Required: {quantity}")
                    continue
                color_stock.stock -= quantity
                color_stock.save()
                print(f"Decreased stock for Accessory {accessory.device_ref}, color {color} by {quantity}. New stock: {color_stock.stock}")

            else:
                print(f"Error: Unknown content type {content_type} for OrderItem {order_item.id}")
                continue

        except ObjectDoesNotExist as e:
            print(f"Error processing OrderItem {order_item.id}: {str(e)}")
            continue



@receiver(post_save, sender=Order)
def update_stock_on_order_confirm(sender, instance, **kwargs):
    def run_after_commit():
        previous_status = getattr(instance, '_old_status', None)
        current_status = instance.order_status
        if current_status == 'delivered' and previous_status == None:
            update_deduct_stock(instance)
        elif current_status == 'confirmed' and previous_status != 'confirmed':
            update_deduct_stock(instance)
        elif current_status == 'cancelled' and previous_status != 'cancelled':
            for order_item in instance.items.all():
                try:
                    quantity = order_item.quantity
                    color = order_item.color
                    content_type = order_item.content_type
                    object_id = order_item.object_id

                    if content_type == ContentType.objects.get_for_model(Device):
                        # Handle Device stock
                        device = Device.objects.get(device_ref=object_id)
                        variant = device.variants.get(ram=order_item.variant.ram, storage=order_item.variant.storage)
                        color_stock = variant.color_stocks.filter(color__name__iexact=color).first()
                        if not color_stock:
                            print(f"Error: Color stock for Device {device.device_ref}, color {color} not found.")
                            continue
                        color_stock.stock += quantity
                        color_stock.save()
                        print(f"Increased stock for Device {device.device_ref}, color {color} by {quantity}. New stock: {color_stock.stock}")

                    elif content_type == ContentType.objects.get_for_model(Accessorise):
                        # Handle Accessorise stock
                        accessory = Accessorise.objects.get(device_ref=object_id)
                        color_stock = accessory.color_stocks.filter(color__name__iexact=color).first()
                        if not color_stock:
                            print(f"Error: Color stock for Accessory {accessory.device_ref}, color {color} not found.")
                            continue
                        color_stock.stock += quantity
                        color_stock.save()
                        print(f"Increased stock for Accessory {accessory.device_ref}, color {color} by {quantity}. New stock: {color_stock.stock}")

                    else:
                        print(f"Error: Unknown content type {content_type} for OrderItem {order_item.id}")
                        continue

                except ObjectDoesNotExist as e:
                    print(f"Error processing OrderItem {order_item.id} for cancellation: {str(e)}")
                    continue
    # Run after DB commit to ensure related items exist
    transaction.on_commit(run_after_commit)
    
# @receiver(post_save, sender=OrderItem)
# def update_order_item(sender, instance, created, **kwargs):
#     previous_status = getattr(instance.order, '_old_status', None)
#     current_status = instance.order.order_status
#     if current_status == 'delivered' and previous_status == None:
#         update_deduct_stock(instance.order)