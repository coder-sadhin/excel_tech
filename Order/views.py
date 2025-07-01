from django.shortcuts import get_object_or_404, render
from django.views import View
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect
from django.db.models import Prefetch
from django.core.exceptions import ValidationError
from decimal import Decimal
from Accessories.models import Accessorise
from Core.models import Coupon
from Wallet.models import Wallet
from .models import Order, OrderItem
from products.models import Cart, CartItem, Device, DeviceVariant
from django.core.paginator import Paginator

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


class CheckoutView(View):
    template_name = 'order/checkout.html'

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            return redirect('cart')

        cart_items = []
        subtotal = Decimal('0.00')
        any_preorder = False
        all_preorder = True
        for item in cart.items.all():
            try:
                if item.content_type.model == 'device':
                    product = Device.objects.prefetch_related('variants').get(device_ref=item.object_id)
                    variant = product.variants.get(ram=item.ram, storage=item.storage)
                    stock = variant.color_stocks.filter(color__name__iexact=item.color).first().stock if variant.color_stocks.filter(color__name__iexact=item.color).exists() else 0
                else:
                    product = Accessorise.objects.prefetch_related('color_stocks').get(device_ref=item.object_id)
                    stock = product.color_stocks.filter(color__name__iexact=item.color).first().stock if product.color_stocks.filter(color__name__iexact=item.color).exists() else 0
                item_total = item.total_price
                subtotal += item_total
                any_preorder = any_preorder or item.is_preorder
                all_preorder = all_preorder and item.is_preorder
                print(f"Processing item: {item.name}, {item.product.name}")
                cart_items.append({
                    'id': item.id,
                    'product': product,
                    'variant': variant if item.content_type.model == 'device' else None,
                    'color': item.color,
                    'quantity': item.quantity,
                    'unit_price': item.unit_price,
                    'item_total': item_total,
                    'is_preorder': item.is_preorder,
                    'stock': stock
                })
            except (Device.DoesNotExist, Accessorise.DoesNotExist, DeviceVariant.DoesNotExist):
                messages.error(request, f"Invalid item {item.name} in cart. Removed.")
                item.delete()
                continue

        cart.update_total()
        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        context = {
            'cart_items': cart_items,
            'subtotal': subtotal,
            'discount': cart.discount,
            'total': cart.total_price,
            'delivery_types': Order.Delivery_type_CHOICES,
            'payment_methods': Order.PAYMENT_METHOD_CHOICES,
            'mobile_banks': Order.MOBILE_BANK_CHOICES,
            'any_preorder': any_preorder,
            'all_preorder': all_preorder,
            'wallet_balance': wallet_balance
        }
        return self.render_to_response(context)

    def post(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            print("User not authenticated for checkout")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            print("Cart not found for user", self.request.user.username)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)
            return redirect('cart')

        # Validate form data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        full_address = request.POST.get('full_address')
        city = request.POST.get('city')
        postal_code = request.POST.get('postal_code')
        notes = request.POST.get('notes')
        delivery_type = request.POST.get('delivery_type')
        payment_method = request.POST.get('payment_method')
        combined_payment_type = request.POST.get('combined_payment_type')
        mobile_bank = request.POST.get('mobile_bank')
        mobile_account_number = request.POST.get('mobile_account_number')
        reference_id = request.POST.get('reference_id')
        bank_name = request.POST.get('bank_name')
        account_holder_name = request.POST.get('account_holder_name')
        bank_account_number = request.POST.get('bank_account_number')
        receipt_image = request.FILES.get('receipt_image')

        print(f"Checkout POST: full_name={full_name}, delivery_type={delivery_type}, payment_method={payment_method}, combined_payment_type={combined_payment_type}, receipt_image={receipt_image}")

        if not all([full_name, email, phone, full_address, city, postal_code, delivery_type]):
            messages.error(request, "All required fields must be filled.")
            print("Validation failed: Missing required fields")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'All required fields must be filled.'}, status=400)
            return redirect('checkout')

        # Validate payment details
        if delivery_type != 'cod' and payment_method not in [method[0] for method in Order.PAYMENT_METHOD_CHOICES]:
            messages.error(request, "Invalid payment method.")
            print("Validation failed: Invalid payment_method")
            return redirect('checkout')

        if payment_method == 'mobile_banking' and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required.")
            print("Validation failed: Missing mobile banking details")
            return redirect('checkout')

        if payment_method == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required.")
            print("Validation failed: Missing bank transfer details or receipt image")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type not in ['mobile_banking', 'bank_transfer']:
            messages.error(request, "Combined payment type is required.")
            print("Validation failed: Missing combined_payment_type")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'mobile_banking' and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required for combined payment.")
            print("Validation failed: Missing mobile banking details for combined payment")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required for combined payment.")
            print("Validation failed: Missing bank transfer details or receipt image for combined payment")
            return redirect('checkout')

        # Check wallet balance for wallet or combined payment
        wallet_amount = Decimal('0.00')
        if payment_method in ['wallet', 'combined']:
            try:
                wallet = Wallet.objects.get(user=self.request.user)
                if payment_method == 'wallet' and wallet.balance < cart.total_price:
                    messages.error(request, "Insufficient wallet balance. Please select combined payment or add funds.")
                    print(f"Validation failed: Insufficient wallet balance {wallet.balance} for total {cart.total_price}")
                    return redirect('checkout')
                wallet_amount = min(wallet.balance, cart.total_price)
                wallet.deduct(wallet_amount)
                print(f"Deducted {wallet_amount} from wallet, new balance: {wallet.balance}")
            except Wallet.DoesNotExist:
                messages.error(request, "Wallet not found. Please select another payment method or create a wallet.")
                print("Validation failed: Wallet not found")
                return redirect('checkout')

        # Set payment logic
        is_preorder = any(item.is_preorder for item in cart.items.all())
        if delivery_type == 'cod':
            payment_later = True
            payment_status = 'pending'
            payment_method = None
        elif is_preorder:
            payment_later = False
            payment_status = 'verified' if payment_method in ['wallet', 'combined'] and wallet_amount == cart.total_price else 'pending'
        else:
            payment_later = False
            payment_status = 'verified' if payment_method == 'wallet' and wallet_amount == cart.total_price else 'pending'

        # Create Order
        order = Order.objects.create(
            user=self.request.user,
            cart=cart,
            delivery_type=delivery_type,
            payment_method=payment_method,
            mobile_bank=mobile_bank,
            mobile_account_number=mobile_account_number,
            reference_id=reference_id,
            bank_name=bank_name,
            account_holder_name=account_holder_name,
            bank_account_number=bank_account_number,
            receipt_image=receipt_image,
            payment_later=payment_later,
            payment_status=payment_status,
            order_status='pending',
            full_name=full_name,
            email=email,
            phone=phone,
            full_address=full_address,
            city=city,
            postal_code=postal_code,
            notes=notes,
            coupon=cart.coupon,
            discount_amount=cart.discount,
            amount_paid=wallet_amount,
            amount_due=cart.total_price - wallet_amount,
            total_price=cart.total_price,
            final_price=cart.total_price - cart.discount
        )

        # Create OrderItems
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                content_type=item.content_type,
                object_id=item.object_id,
                product=item.product,
                product_name=item.name,
                model_name=item.model,
                brand=item.product.brand if hasattr(item.product, 'brand') else None,
                quantity=item.quantity,
                color=item.color,
                unit_price=item.unit_price,
                original_price=item.unit_price,
                cost_price=item.unit_price,
                total_price=item.total_price,
                total_cost=item.unit_price * item.quantity
            )

        # Clear cart
        cart.clear_cart()
        print(f"Cart cleared for user {self.request.user.username}, order created: {order.order_ref}")

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Order placed successfully.',
                'cart_count': 0,
                'order_ref': order.order_ref
            })

        messages.success(request, f"Order #{order.order_ref} placed successfully!")
        return redirect('order_confirmation', order_ref=order.order_ref)

    def render_to_response(self, context, **response_kwargs):
        return render(self.request, self.template_name, context, **response_kwargs)
    

class OrderView(View):
    template_name = 'order/order_detail.html'

    def get(self, request, order_ref, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to view your order.")
            return redirect('login')

        order = get_object_or_404(Order, order_ref=order_ref, user=request.user)
        order_items = order.items.all()

        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        context = {
            'order': order,
            'order_items': order_items,
            'wallet_balance': wallet_balance
        }
        print(f"OrderView: order_ref={order_ref}, user={request.user.username}")
        return render(request, self.template_name, context)

class CustomerOrdersView(View):
    template_name = 'order/customer_orders.html'

    def get(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to view your orders.")
            return redirect('login')

        orders = Order.objects.filter(user=request.user).order_by('-created_at')
        paginator = Paginator(orders, 10)  # Show 10 orders per page
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)

        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        context = {
            'page_obj': page_obj,
            'wallet_balance': wallet_balance
        }
        print(f"CustomerOrdersView: user={request.user.username}, orders_count={orders.count()}")
        return render(request, self.template_name, context)