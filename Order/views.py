from django.shortcuts import render

from Coupon.models import Coupon

# Create your views here.


def apply_coupon_to_order(order, coupon_code):
    try:
        coupon = Coupon.objects.get(code=coupon_code)
    except Coupon.DoesNotExist:
        return False, "Invalid coupon code"

    if not coupon.is_valid():
        return False, "Coupon expired or inactive"

    if order.total_price < coupon.minimum_order_amount:
        return False, f"Minimum order amount must be {coupon.minimum_order_amount}"

    if coupon.discount_amount:
        discount = coupon.discount_amount
    elif coupon.discount_percentage:
        discount = (order.total_price * coupon.discount_percentage) / 100
    else:
        discount = 0

    order.coupon = coupon
    order.discount_amount = discount
    order.final_price = order.total_price - discount
    order.save()

    return True, "Coupon applied successfully"