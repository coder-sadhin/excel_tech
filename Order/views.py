from django.shortcuts import get_object_or_404, render
from django.views import View
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect
from django.db.models import Prefetch
from django.core.exceptions import ValidationError
from decimal import Decimal
from django.conf import settings
from Accessories.models import Accessorise
from Cart.models import Cart, CartItem
from Core.models import Coupon
from Wallet.models import Wallet
from .models import Order, OrderItem
from products.models import Device, DeviceVariant
from django.core.paginator import Paginator
from django.db.models.signals import pre_save, post_save
from django.http import HttpResponse
from django.template.loader import render_to_string
from weasyprint import HTML
from weasyprint.text.fonts import FontConfiguration




import logging

logger = logging.getLogger(__name__)

from .utils.qr_generator import generate_order_qr


# Create your views here.
def safe_float(value):
    try:
        return float(value) if value else 0.0
    except ValueError:
        return 0.0

class CheckoutView(View):
    template_name = 'order/checkout.html'

    def get(self, request, *args, **kwargs):
        logger.info("CheckoutView GET request initiated by user: %s", request.user.username if request.user.is_authenticated else "Anonymous")
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            logger.warning("Unauthenticated user attempted to access checkout.")
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            logger.warning("Cart not found for user: %s", request.user.username)
            return redirect('cart')

        cart_items = []
        subtotal = Decimal('0.00')
        advance_payment = Decimal('0.00')
        cod_charge = Decimal('0.00')
        any_preorder = False
        all_preorder = True
        device_count = 0
        accessory_count = 0

        for item in cart.items.all():
            try:
                if item.content_type.model == 'device':
                    product = Device.objects.prefetch_related('variants').get(device_ref=item.object_id)
                    variant = product.variants.get(ram=item.ram, storage=item.storage)
                    stock = variant.color_stocks.filter(name=item.color).first().stock if variant.color_stocks.filter(name=item.color).exists() else 0
                    stock_image = variant.color_stocks.filter(name=item.color).first().image_url if variant.color_stocks.filter(name=item.color).exists() else None
                    device_count += item.quantity
                else:
                    product = Accessorise.objects.prefetch_related('color_stocks').get(device_ref=item.object_id)
                    stock = product.color_stocks.filter(name=item.color).first().stock if product.color_stocks.filter(name=item.color).exists() else 0
                    stock_image = product.color_stocks.filter(name=item.color).first().image_url if product.color_stocks.filter(name=item.color).exists() else None
                    accessory_count += item.quantity
                item_total = item.total_price
                subtotal += item_total
                any_preorder = any_preorder or item.is_preorder
                all_preorder = all_preorder and item.is_preorder
                cart_items.append({
                    'id': item.id,
                    'product': product,
                    'variant': variant if item.content_type.model == 'device' else None,
                    'color': item.color,
                    'quantity': item.quantity,
                    'unit_price': item.unit_price,
                    'item_total': item_total,
                    'is_preorder': item.is_preorder,
                    'stock': stock,
                    'stock_image': stock_image,
                })
            except (Device.DoesNotExist, Accessorise.DoesNotExist, DeviceVariant.DoesNotExist):
                messages.error(request, f"Invalid item {item.name} in cart. Removed.")
                item.delete()
                continue

        # Calculate advance payment: 2000 BDT per device, 100 BDT per accessory
        advance_payment = (device_count * Decimal('2000.00')) + (accessory_count * Decimal('100.00'))
        # print(f"86_Advance payment calculated: {advance_payment}")

        # Calculate COD charge: 1% of total
        # cod_charge = (cart.total_price - cart.delivery_charge) * Decimal('0.01') if not any_preorder else Decimal('0.00')
        cod_charge = (cart.total_price - cart.delivery_charge) * Decimal('0.01')
        final_amount = cart.total_price
        final_amount_with_cod = cart.total_price + cod_charge

        cart.update_total()
        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        # Filter delivery types: exclude preorder unless any_preorder
        delivery_types = [
            (value, label) for value, label in Order.Delivery_type_CHOICES
            if (value != 'incash' or request.user.is_superuser) and (value != 'preorder' or any_preorder)
        ]
        # Safety: ensure 'incash' never appears for non-superusers
        if not request.user.is_superuser:
            delivery_types = [(value, label) for value, label in delivery_types if value != 'incash']

        # Filter payment methods: exclude combined if wallet_balance is 0
        payment_methods = [
            (value, label) for value, label in Order.PAYMENT_METHOD_CHOICES
            if value != 'combined' or wallet_balance > 0
        ]

        context = {
            'cart_items': cart_items,
            'subtotal': subtotal,
            'discount': cart.discount,
            'cart': cart,
            'total': cart.total_price,
            'cod_charge': cod_charge,
            'final_amount': final_amount,
            'final_amount_with_cod': final_amount_with_cod,
            'advance_payment': advance_payment,
            'device_count': device_count,
            'accessory_count': accessory_count,
            'delivery_types': delivery_types,
            'payment_methods': payment_methods,
            'mobile_banks': Order.MOBILE_BANK_CHOICES,
            'any_preorder': any_preorder,
            'all_preorder': all_preorder,
            'wallet_balance': wallet_balance
        }
        logger.info("Cart retrieved successfully for user: %s", request.user.username)
        return self.render_to_response(context)
    
        
        # Remaining code unchanged

    def post(self, request, *args, **kwargs):
        logger.info("CheckoutView POST request initiated by user: %s", request.user.username if request.user.is_authenticated else "Anonymous")
        
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)
            logger.warning("Unauthenticated user attempted to access checkout.")
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            logger.warning("Cart not found for user: %s", self.request.user.username)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)
            return redirect('cart')

        # Validate form data
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        full_address = request.POST.get('full_address')
        notes = request.POST.get('notes')
        delivery_type = request.POST.get('delivery_type')
        payment_method = request.POST.get('payment_method')
        given_amount = request.POST.get('pay_amount')
        payment_amount = Decimal(float(given_amount) if given_amount and given_amount.replace('.', '', 1).isdigit() else 0.0)
        pay_from_wallet = request.POST.get('pay_from_wallet', '0.00')
        combined_payment_type = request.POST.get('combined_payment_type')
        mobile_bank = request.POST.get('mobile_bank')
        mobile_account_number = request.POST.get('mobile_account_number')
        reference_id = request.POST.get('reference_id')
        bank_name = request.POST.get('bank_name')
        account_holder_name = request.POST.get('account_holder_name')
        bank_account_number = request.POST.get('bank_account_number')
        receipt_image = request.FILES.get('receipt_image')

        if not all([full_name, email, phone, full_address, delivery_type]):
            messages.error(request, "All required fields must be filled.")
            logger.warning("Validation failed: Missing required fields for user: %s", self.request.user.username)
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'All required fields must be filled.'}, status=400)
            return redirect('checkout')

        # Validate delivery type
        if delivery_type == 'incash' and not request.user.is_superuser:
            messages.error(request, "In-store pickup is only available for superusers.")
            logger.warning("Validation failed: In-store pickup not allowed for non-superuser: %s", self.request.user.username)
            return redirect('checkout')

        # Validate payment details
        if delivery_type not in ['cod', 'incash'] and payment_method not in [method[0] for method in Order.PAYMENT_METHOD_CHOICES]:
            messages.error(request, "Invalid payment method.")
            logger.warning("Validation failed: Invalid payment_method: %s for user: %s", payment_method, self.request.user.username)
            return redirect('checkout')

        if payment_method in ['mobile_banking', 'cod'] and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required for mobile banking or COD payment.")
            logger.warning("Validation failed: Missing mobile banking details for payment_method: %s for user: %s", payment_method, self.request.user.username)
            return redirect('checkout')

        if payment_method == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required.")
            logger.warning("Validation failed: Missing bank transfer details or receipt image for payment_method: %s for user: %s", payment_method, self.request.user.username)
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type not in ['mobile_banking', 'bank_transfer']:
            messages.error(request, "Combined payment type is required.")
            logger.warning("Validation failed: Combined payment type not selected for payment_method: %s for user: %s", payment_method, self.request.user.username)
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'mobile_banking' and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required for combined payment.")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required for combined payment.")
            logger.warning("Validation failed: Missing bank transfer details or receipt image for payment_method: %s for user: %s", payment_method, self.request.user.username)
            return redirect('checkout')

        # Calculate advance payment and COD charge
        device_count = sum(item.quantity for item in cart.items.all() if item.content_type.model == 'device')
        accessory_count = sum(item.quantity for item in cart.items.all() if item.content_type.model == 'accessorise')
        advance_payment = (device_count * Decimal('2000.00')) + (accessory_count * Decimal('100.00'))
        # cod_charge = (cart.total_price - cart.delivery_charge) * Decimal('0.01') if delivery_type == 'cod' else Decimal('0.00')
        cod_charge = (
            (cart.total_price - cart.delivery_charge) * Decimal('0.01')
            if delivery_type in ['cod', 'preorder']
            else Decimal('0.00')
        )
        final_amount = cart.total_price - cart.discount
        final_amount_with_cod = cart.total_price + cod_charge

        # Check wallet balance for wallet or combined payment
        wallet_amount = Decimal('0.00')
        # if payment_method in ['wallet', 'combined'] and delivery_type not in ['incash', 'cod']:
        #     try:
        #         wallet = Wallet.objects.get(user=self.request.user)
        #         if payment_method == 'wallet' and wallet.balance < final_amount:
        #             messages.error(request, "Insufficient wallet balance. Please select combined payment or add funds.")
        #             print(f"Validation failed: Insufficient wallet balance {wallet.balance} for total {final_amount}")
        #             return redirect('checkout')
        #         wallet_amount = min(wallet.balance, final_amount)
        #         wallet.withdraw(wallet_amount,request.user)
        #     except Wallet.DoesNotExist:
        #         messages.error(request, "Wallet not found. Please select another payment method or create a wallet.")
        #         print("Validation failed: Wallet not found")
        #         return redirect('checkout')
        if payment_method in ['wallet', 'combined'] and delivery_type != 'incash':
            try:
                wallet = Wallet.objects.get(user=self.request.user)
                
                # Determine the amount the wallet needs to cover
                if delivery_type in ['cod', 'preorder']:
                    required_amount = advance_payment  # ← key change
                else:
                    required_amount = final_amount

                # If paying fully by wallet, ensure balance covers required amount
                if payment_method == 'wallet' and wallet.balance < required_amount:
                    messages.error(request, "Insufficient wallet balance. Please select combined payment or add funds.")
                    logger.warning("Validation failed: Insufficient wallet balance %s for required amount %s (delivery: %s) for user: %s", wallet.balance, required_amount, delivery_type, self.request.user.username)
                    return redirect('checkout')

                # Use as much wallet balance as needed (up to required_amount)
                wallet_amount = min(wallet.balance, required_amount)
                wallet.withdraw(wallet_amount, request.user)

            except Wallet.DoesNotExist:
                messages.error(request, "Wallet not found. Please select another payment method or create a wallet.")
                print("Validation failed: Wallet not found")
                return redirect('checkout')

        # Set payment logic
        is_preorder = any(item.is_preorder for item in cart.items.all())
        wallet_amount_calculation = wallet_amount if (payment_method == 'wallet' or payment_method == 'combined') else Decimal('0.00')
        if delivery_type == 'cod':
            payment_later = True
            payment_status = 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            amount_due= Decimal(final_amount_with_cod - amount_paid)
        elif delivery_type == 'incash':
            payment_later = False
            payment_status = 'verified'
            payment_method = "cash"
            amount_paid=final_amount
            amount_due=Decimal('0.00')
            combined_payment_type = None
            mobile_bank = None
            mobile_account_number = None
            reference_id = None
            bank_name = None
            account_holder_name = None
            bank_account_number = None
            receipt_image = None
        elif is_preorder:
            payment_later = False
            payment_status = 'verified' if payment_method in ['wallet', 'combined'] and wallet_amount == final_amount else 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            amount_due=final_amount_with_cod - amount_paid
        else:
            payment_later = False
            payment_status = 'verified' if payment_method == 'wallet' and wallet_amount == final_amount else 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            amount_due=final_amount - amount_paid

        # this is for safety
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
            
            order_status = 'delivered' if delivery_type == 'incash' else 'pending',
            full_name=full_name,
            email=email,
            phone=phone,
            full_address=full_address,
            notes=notes,


            pay_form_wallet=wallet_amount if (payment_method == 'wallet' or payment_method == 'combined') else Decimal('0.00'),
            amount_paid=amount_paid,
            pay_form_mobile_bank=payment_amount if (payment_method == 'mobile_banking' or combined_payment_type == 'mobile_banking') else Decimal('0.00'),
            pay_form_bank_transfer=payment_amount if (payment_method == 'bank_transfer' or combined_payment_type == 'bank_transfer') else Decimal('0.00'),
            amount_due=amount_due,
            total_price=cart.total_price - cart.delivery_charge,
            total_cost=cart.total_cost,
            delivery_charge=cart.delivery_charge,
            coupon=cart.coupon,
            discount_amount=cart.discount,
            cod_charge=cod_charge,
            # final_price=final_amount_with_cod if delivery_type == 'cod' else final_amount
            final_price=final_amount_with_cod if delivery_type in ['cod', 'preorder'] else final_amount
        )

        # Create OrderItems
        for item in cart.items.all():
            brand = item.product.brand if item.content_type.model == 'device' else (item.product.features.brand if hasattr(item.product, 'features') and item.product.features else None)
            OrderItem.objects.create(
                order=order,
                content_type=item.content_type,
                object_id=item.object_id,
                product=item.product,
                variant=item.variant,
                product_name=item.name,
                model_name=item.model,
                brand=brand,
                quantity=item.quantity,
                color=item.color,
                unit_price=item.unit_price,
                original_price=item.original_price,
                cost_price=item.unit_price,
                total_price=item.total_price,
                total_cost=item.total_original_price
            )

        # Clear cart
        cart.clear_cart()
        post_save.send(sender=Order, instance=order, created=True, update_fields=None, raw=False)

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





class CheckoutView2(View):
    template_name = 'order/checkout.html'

    def get(self, request, *args, **kwargs):
        logger.info("CheckoutView GET request initiated by user: %s", request.user.username if request.user.is_authenticated else "Anonymous")
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            logger.warning("Unauthenticated user attempted to access checkout.")
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            logger.warning("Cart not found for user: %s", request.user.username)
            return redirect('cart')

        cart_items = []
        subtotal = Decimal('0.00')
        advance_payment = Decimal('0.00')
        cod_charge = Decimal('0.00')
        any_preorder = False
        all_preorder = True
        device_count = 0
        accessory_count = 0

        for item in cart.items.all():
            try:
                if item.content_type.model == 'device':
                    product = Device.objects.prefetch_related('variants').get(device_ref=item.object_id)
                    variant = product.variants.get(ram=item.ram, storage=item.storage)
                    stock = variant.color_stocks.filter(name=item.color).first().stock if variant.color_stocks.filter(name=item.color).exists() else 0
                    stock_image = variant.color_stocks.filter(name=item.color).first().image_url if variant.color_stocks.filter(name=item.color).exists() else None
                    device_count += item.quantity
                else:
                    product = Accessorise.objects.prefetch_related('color_stocks').get(device_ref=item.object_id)
                    stock = product.color_stocks.filter(name=item.color).first().stock if product.color_stocks.filter(name=item.color).exists() else 0
                    stock_image = product.color_stocks.filter(name=item.color).first().image_url if product.color_stocks.filter(name=item.color).exists() else None
                    accessory_count += item.quantity
                item_total = item.total_price
                subtotal += item_total
                any_preorder = any_preorder or item.is_preorder
                all_preorder = all_preorder and item.is_preorder
                cart_items.append({
                    'id': item.id,
                    'product': product,
                    'variant': variant if item.content_type.model == 'device' else None,
                    'color': item.color,
                    'quantity': item.quantity,
                    'unit_price': item.unit_price,
                    'item_total': item_total,
                    'is_preorder': item.is_preorder,
                    'stock': stock,
                    'stock_image': stock_image,
                })
            except (Device.DoesNotExist, Accessorise.DoesNotExist, DeviceVariant.DoesNotExist):
                messages.error(request, f"Invalid item {item.name} in cart. Removed.")
                item.delete()
                continue

        # Calculate advance payment: 2000 BDT per device, 100 BDT per accessory
        advance_payment = (device_count * Decimal('2000.00')) + (accessory_count * Decimal('100.00'))

        # Calculate COD charge: 1% only if COD is selected (we'll decide in POST, but show default here)
        cod_charge = (cart.total_price - cart.delivery_charge) * Decimal('0.01')

        final_amount = cart.total_price - cart.discount
        final_amount_with_cod = cart.total_price + cod_charge   # kept for backward compatibility

        cart.update_total()

        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        # Filter delivery types
        delivery_types = [
            (value, label) for value, label in Order.Delivery_type_CHOICES
            if (value != 'incash' or request.user.is_superuser) and (value != 'preorder' or any_preorder)
        ]
        if not request.user.is_superuser:
            delivery_types = [(value, label) for value, label in delivery_types if value != 'incash']

        # Filter payment methods
        payment_methods = [
            (value, label) for value, label in Order.PAYMENT_METHOD_CHOICES
            if value != 'combined' or wallet_balance > 0
        ]

        context = {
            'cart_items': cart_items,
            'subtotal': subtotal,
            'discount': cart.discount,
            'cart': cart,
            'total': cart.total_price,
            'cod_charge': cod_charge,
            'final_amount': final_amount,
            'final_amount_with_cod': final_amount_with_cod,
            'advance_payment': advance_payment,
            'device_count': device_count,
            'accessory_count': accessory_count,
            'delivery_types': delivery_types,
            'payment_methods': payment_methods,
            'mobile_banks': Order.MOBILE_BANK_CHOICES,
            'any_preorder': any_preorder,
            'all_preorder': all_preorder,
            'wallet_balance': wallet_balance
        }
        logger.info("Cart retrieved successfully for user: %s", request.user.username)
        return self.render_to_response(context)

    def post(self, request, *args, **kwargs):
        logger.info("CheckoutView POST request initiated by user: %s", request.user.username if request.user.is_authenticated else "Anonymous")
        
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to proceed to checkout.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)
            return redirect('login')

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Your cart is empty.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)
            return redirect('cart')

        # Validate form data (your original validation kept unchanged)
        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        full_address = request.POST.get('full_address')
        notes = request.POST.get('notes')
        delivery_type = request.POST.get('delivery_type')
        payment_method = request.POST.get('payment_method')
        given_amount = request.POST.get('pay_amount')
        payment_amount = Decimal(float(given_amount) if given_amount and given_amount.replace('.', '', 1).isdigit() else 0.0)
        combined_payment_type = request.POST.get('combined_payment_type')
        mobile_bank = request.POST.get('mobile_bank')
        mobile_account_number = request.POST.get('mobile_account_number')
        reference_id = request.POST.get('reference_id')
        bank_name = request.POST.get('bank_name')
        account_holder_name = request.POST.get('account_holder_name')
        bank_account_number = request.POST.get('bank_account_number')
        receipt_image = request.FILES.get('receipt_image')

        if not all([full_name, email, phone, full_address, delivery_type]):
            messages.error(request, "All required fields must be filled.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'All required fields must be filled.'}, status=400)
            return redirect('checkout')

        if delivery_type == 'incash' and not request.user.is_superuser:
            messages.error(request, "In-store pickup is only available for superusers.")
            return redirect('checkout')

        # ... (your payment validation blocks kept unchanged) ...
        if delivery_type not in ['cod', 'incash'] and payment_method not in [method[0] for method in Order.PAYMENT_METHOD_CHOICES]:
            messages.error(request, "Invalid payment method.")
            return redirect('checkout')

        if payment_method in ['mobile_banking', 'cod'] and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required for mobile banking or COD payment.")
            return redirect('checkout')

        if payment_method == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required.")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type not in ['mobile_banking', 'bank_transfer']:
            messages.error(request, "Combined payment type is required.")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'mobile_banking' and not all([mobile_bank, mobile_account_number, reference_id]):
            messages.error(request, "Mobile banking details are required for combined payment.")
            return redirect('checkout')

        if payment_method == 'combined' and combined_payment_type == 'bank_transfer' and not all([bank_name, account_holder_name, bank_account_number, receipt_image]):
            messages.error(request, "Bank transfer details and receipt image are required for combined payment.")
            return redirect('checkout')

        # ====================== FIXED LOGIC STARTS HERE ======================

        # Calculate counts and advance
        device_count = sum(item.quantity for item in cart.items.all() if item.content_type.model == 'device')
        accessory_count = sum(item.quantity for item in cart.items.all() if item.content_type.model == 'accessorise')
        advance_payment = (device_count * Decimal('2000.00')) + (accessory_count * Decimal('100.00'))

        # COD charge: 1% only when delivery_type is 'cod'
        cod_charge = (
            (cart.total_price - cart.delivery_charge) * Decimal('0.01')
            if delivery_type == 'cod'
            else Decimal('0.00')
        )

        final_amount = cart.total_price - cart.discount
        final_amount_with_cod = cart.total_price + cod_charge   # kept your variable

        # === Wallet Logic - Fixed to use correct required amount ===
        wallet_amount = Decimal('0.00')
        if payment_method in ['wallet', 'combined'] and delivery_type != 'incash':
            try:
                wallet = Wallet.objects.get(user=self.request.user)
                
                # FIXED: Use advance + cod_charge for COD/Preorder
                if delivery_type in ['cod', 'preorder']:
                    required_amount = advance_payment + cod_charge
                else:
                    required_amount = final_amount

                if payment_method == 'wallet' and wallet.balance < required_amount:
                    messages.error(request, "Insufficient wallet balance. Please select combined payment or add funds.")
                    logger.warning("Insufficient wallet balance %s for required amount %s", wallet.balance, required_amount)
                    return redirect('checkout')

                wallet_amount = min(wallet.balance, required_amount)
                wallet.withdraw(wallet_amount, request.user)

            except Wallet.DoesNotExist:
                messages.error(request, "Wallet not found. Please select another payment method or create a wallet.")
                return redirect('checkout')

        # === Payment Logic - Fixed ===
        is_preorder = any(item.is_preorder for item in cart.items.all())
        wallet_amount_calculation = wallet_amount if (payment_method in ['wallet', 'combined']) else Decimal('0.00')

        if delivery_type == 'cod':
            payment_later = True
            payment_status = 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            # FIXED: amount_due calculation now considers advance + cod_charge
            amount_due = (cart.total_price - cart.discount + cod_charge) - amount_paid

        elif delivery_type == 'incash':
            payment_later = False
            payment_status = 'verified'
            payment_method = "cash"
            amount_paid = final_amount
            amount_due = Decimal('0.00')
            combined_payment_type = None
            mobile_bank = mobile_account_number = reference_id = None
            bank_name = account_holder_name = bank_account_number = receipt_image = None

        elif is_preorder:
            payment_later = False
            payment_status = 'verified' if payment_method in ['wallet', 'combined'] and wallet_amount >= advance_payment else 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            amount_due = final_amount_with_cod - amount_paid
        else:
            payment_later = False
            payment_status = 'verified' if payment_method == 'wallet' and wallet_amount >= final_amount else 'pending'
            amount_paid = payment_amount + wallet_amount_calculation
            amount_due = final_amount - amount_paid

        # ====================== ORDER CREATION ======================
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
            order_status='delivered' if delivery_type == 'incash' else 'pending',

            full_name=full_name,
            email=email,
            phone=phone,
            full_address=full_address,
            notes=notes,

            pay_form_wallet=wallet_amount if (payment_method in ['wallet', 'combined']) else Decimal('0.00'),
            amount_paid=amount_paid,
            pay_form_mobile_bank=payment_amount if (payment_method == 'mobile_banking' or combined_payment_type == 'mobile_banking') else Decimal('0.00'),
            pay_form_bank_transfer=payment_amount if (payment_method == 'bank_transfer' or combined_payment_type == 'bank_transfer') else Decimal('0.00'),
            amount_due=amount_due,

            total_price=cart.total_price - cart.delivery_charge,
            total_cost=cart.total_cost,
            delivery_charge=cart.delivery_charge,
            coupon=cart.coupon,
            discount_amount=cart.discount,
            cod_charge=cod_charge,
            advance_payment=advance_payment,          # Added for clarity (recommended)
            final_price=final_amount_with_cod if delivery_type in ['cod', 'preorder'] else final_amount
        )

        # Create OrderItems (unchanged)
        for item in cart.items.all():
            brand = item.product.brand if item.content_type.model == 'device' else (item.product.features.brand if hasattr(item.product, 'features') and item.product.features else None)
            OrderItem.objects.create(
                order=order,
                content_type=item.content_type,
                object_id=item.object_id,
                product=item.product,
                variant=item.variant,
                product_name=item.name,
                model_name=item.model,
                brand=brand,
                quantity=item.quantity,
                color=item.color,
                unit_price=item.unit_price,
                original_price=item.original_price,
                cost_price=item.unit_price,
                total_price=item.total_price,
                total_cost=item.total_original_price
            )

        # Clear cart
        cart.clear_cart()
        post_save.send(sender=Order, instance=order, created=True, update_fields=None, raw=False)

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
        logger.info("OrderView GET request initiated for order_ref: %s by user: %s", 
                    order_ref, request.user.username if request.user.is_authenticated else "Anonymous")

        if not request.user.is_authenticated:
            messages.error(request, "Please log in to view your order.")
            logger.warning("OrderView: GET request for order_ref=%s, user not authenticated", order_ref)
            return redirect('login')

        # Get the order
        order = get_object_or_404(Order, order_ref=order_ref, user=request.user)
        logger.info("Order retrieved successfully for order_ref: %s", order_ref)

        order_items = order.items.select_related('variant').all()

        # Wallet balance
        try:
            wallet = Wallet.objects.get(user=request.user)
            wallet_balance = wallet.balance
        except Wallet.DoesNotExist:
            wallet_balance = Decimal('0.00')

        context = {
            'order': order,
            'order_items': order_items,
            'wallet_balance': wallet_balance,
        }

        return render(request, self.template_name, context)

class CustomerOrdersView(View):
    template_name = 'order/customer_orders.html'

    def get(self, request, *args, **kwargs):
        logger.info("CustomerOrdersView GET request initiated by user: %s", request.user.username if request.user.is_authenticated else "Anonymous")
        
        if not request.user.is_authenticated:
            messages.error(request, "Please log in to view your orders.")
            logger.warning("CustomerOrdersView: GET request, user=%s, error: Please log in to view your orders.", request.user.username)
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
        logger.info("CustomerOrdersView rendered successfully for user: %s, orders_count: %s", request.user.username, page_obj.paginator.count)
        return render(request, self.template_name, context)




def download_invoice_pdf(request, order_ref):
    order = get_object_or_404(Order, order_ref=order_ref)

    # Security: Only allow the owner or admin to download
    if not request.user.is_staff and order.user != request.user:
        return HttpResponse("Not authorized", status=403)

    # Generate local QR code
    qr_bytes = generate_order_qr(order.order_ref, getattr(settings, "SITE_DOMAIN", "exceltech.com.bd"))

    context = {
        "order": order,
        "order_items": list(order.items.all()),
        "site_domain": getattr(settings, "SITE_DOMAIN", "exceltech.com.bd"),
        "qr_code": qr_bytes,
    }

    # Render the HTML template
    html_string = render_to_string('order/order_invoice.html', context)

    # Generate PDF
    font_config = FontConfiguration()
    html = HTML(string=html_string)
    pdf_bytes = html.write_pdf(font_config=font_config)

    # Create response for download
    response = HttpResponse(pdf_bytes, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{order.order_ref}.pdf"'
    
    return response



class OrderConfirmationView(View):
    template_name = 'order/confirmation.html'

    def get(self, request, order_ref, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect('login')

        order = get_object_or_404(Order, order_ref=order_ref, user=request.user)
        order_items = order.items.select_related('variant').all()

        return render(request, self.template_name, {
            'order_ref': order_ref,
            'order': order,
            'order_items': order_items,
        })