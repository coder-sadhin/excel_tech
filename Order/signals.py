from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver
from django.contrib.contenttypes.models import ContentType

from Revenue.models import RevenueRecord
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

def update_induct_stock(instance):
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

def create_revenue_record(instance):
    items = instance.items.all()
    item_count = items.count()
    coupon_discount = instance.coupon or 0  # Total coupon discount from Order
    has_device = any(item.content_type == ContentType.objects.get_for_model(Device) for item in items)

    # Calculate coupon discount per item
    if coupon_discount and item_count > 1 and has_device:
        # Apply full coupon discount to Device item only
        device_discount = coupon_discount
        non_device_discount = 0
    elif coupon_discount and item_count > 1:
        # Split coupon discount equally among all items
        device_discount = coupon_discount / item_count
        non_device_discount = coupon_discount / item_count
    else:
        # Apply full coupon discount to single item (or no discount if no items)
        device_discount = coupon_discount
        non_device_discount = coupon_discount

    for order_item in items:
        try:
            content_type = order_item.content_type
            object_id = order_item.object_id
            origina_price = order_item.original_price or 0  # Adjust based on your model
            selling_price = order_item.unit_price or 0  # Adjust based on your model
            quantity = order_item.quantity
            product_name = None
            product_type = None
            item_discount = 0

            if content_type == ContentType.objects.get_for_model(Device):
                # Handle Device revenue record
                device = Device.objects.get(device_ref=object_id)
                variant = device.variants.get(ram=order_item.variant.ram, storage=order_item.variant.storage)
                product_name = f"{device.brand} {device.model_name} ({variant.ram}/{variant.storage})"
                product_type = device.device_type.name
                item_discount = device_discount if coupon_discount else 0

            elif content_type == ContentType.objects.get_for_model(Accessorise):
                # Handle Accessorise revenue record
                accessory = Accessorise.objects.get(device_ref=object_id)
                product_name = f"{accessory.name}"
                product_type = accessory.device_type.name
                item_discount = non_device_discount if coupon_discount else 0

            else:
                print(f"Error: Unknown content type {content_type} for OrderItem {order_item.id}")
                continue

            # Calculate profit
            profit = (selling_price - item_discount) - origina_price

            # Create RevenueRecord
            RevenueRecord.objects.create(
                content_type=content_type,
                object_id=object_id,
                product_name=product_name,
                product_type=product_type,
                quantity=quantity,
                origina_price=origina_price,
                selling_price=selling_price,
                cuppon_discount=item_discount,
                profit=profit
            )
            print(f"Created RevenueRecord for {product_name} with discount {item_discount}")

        except ObjectDoesNotExist as e:
            print(f"Error processing OrderItem {order_item.id}: {str(e)}")
            continue

@receiver(post_save, sender=Order)
def update_stock_on_order_confirm(sender, instance, **kwargs):
    previous_status = getattr(instance, '_old_status', None)
    current_status = instance.order_status
    if current_status == 'delivered' and previous_status == None:
        update_deduct_stock(instance)
        create_revenue_record(instance)
    elif current_status == 'delivered' and previous_status != 'delivered':
        create_revenue_record(instance)
    elif current_status == 'confirmed' and previous_status != 'confirmed':
        update_deduct_stock(instance)
    elif current_status == 'cancelled' and previous_status != 'cancelled':
        update_induct_stock(instance)