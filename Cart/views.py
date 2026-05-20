from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.db.models import Q
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Cart.models import CartItem, Cart
from Core.models import Coupon
from products.models import Device, DeviceVariant
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse
from decimal import Decimal
from django.db.models import Prefetch
from django.contrib.contenttypes.models import ContentType
import logging
logger = logging.getLogger(__name__)
from django.template.loader import render_to_string
from django.contrib.auth.mixins import LoginRequiredMixin
# Create your views here.

class AddToCartView(View):
    def post(self, request, *args, **kwargs):
        
        device_ref = request.POST.get('device_ref')
        variant_id = request.POST.get('variant_id')
        color = request.POST.get('color')
        a_model = request.POST.get('a_model')
        quantity_str = request.POST.get('quantity', '1')
        buy_now = request.POST.get('buy_now') == 'true'
        pre_order = request.POST.get('pre_order') == 'true'
        force_add = request.POST.get('force_add') == 'true'

        if not request.user.is_authenticated:
            return JsonResponse({
                "status": "error",
                "message": "login_required"
            })
        

        if not device_ref or not color:
            messages.error(request, "Device reference or color missing.")
            print("Validation failed: Missing device_ref or color")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        try:
            quantity = int(quantity_str)
            if quantity < 1:
                quantity = 1
        except ValueError:
            messages.error(request, "Invalid quantity specified.")
            print(f"Validation failed: Invalid quantity {quantity_str}")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        # Check if it's a Device or Accessorise
        product = None
        variant = None
        content_type = None
        is_device = False
        if Device.objects.filter(device_ref=device_ref).exists():
            is_device = True
            try:
                product = Device.objects.prefetch_related(
                    Prefetch('variants', queryset=DeviceVariant.objects.prefetch_related('color_stocks'))
                ).get(device_ref=device_ref)
                content_type = ContentType.objects.get_for_model(Device)
            except Device.DoesNotExist:
                messages.error(request, "Device not found.")
                print(f"Device not found: device_ref={device_ref}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
        else:
            try:
                product = Accessorise.objects.prefetch_related('color_stocks').get(device_ref=device_ref)
                content_type = ContentType.objects.get_for_model(Accessorise)
            except Accessorise.DoesNotExist:
                messages.error(request, "Accessory not found.")
                print(f"Accessory not found: device_ref={device_ref}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))

        if is_device:
            if not variant_id:
                messages.error(request, "Variant ID missing for device.")
                print("Validation failed: Missing variant_id")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            try:
                variant = product.variants.get(id=variant_id)
            except DeviceVariant.DoesNotExist:
                messages.error(request, "Selected variant not found.")
                print(f"Variant not found: variant_id={variant_id}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            color_stock = variant.color_stocks.filter(name=color).first()
            if not color_stock:
                messages.error(request, f"Color {color} not available for this device.")
                print(f"Color not available: color={color}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            is_preorder = color_stock.stock <= 0
            stock = color_stock.stock
            unit_price = Decimal(variant.final_price_bdt)
            original_price = Decimal(variant.price)
            name = f"{product.brand} {product.model_name}"
            ram = variant.ram
            variant = variant
            storage = variant.storage
            model = product.model_name
        else:
            color_stock = product.color_stocks.filter(name=color).first()
            if not color_stock:
                messages.error(request, f"Color {color} not available for this accessory.")
                print(f"Color not available: color={color}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            is_preorder = color_stock.stock <= 0
            stock = color_stock.stock
            unit_price = Decimal(color_stock.final_p_bdt)
            original_price = Decimal(color_stock.price)
            # unit_price = Decimal(product.final_price_bdt)
            # original_price = Decimal(product.price)
            name = product.name
            variant = variant
            ram = None
            storage = None
            model = a_model if a_model else "N/A"

        if not is_preorder and stock < quantity:
            messages.error(request, f"Only {stock} items available for {color}.")
            print(f"Stock check failed: stock={stock}, requested={quantity}")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        cart, created = Cart.objects.get_or_create(user=request.user)

        cart_item = cart.items.filter(
            content_type=content_type,
            object_id=product.device_ref,
            color=color,
        ).first()

        # Check for mixing preorder and regular items
        if cart_item:
            # Exclude the current item if updating
            opposite_items_qs = cart.items.exclude(id=cart_item.id).filter(is_preorder=not is_preorder)
        else:
            opposite_items_qs = cart.items.filter(is_preorder=not is_preorder)


        if opposite_items_qs.exists():
            if force_add:
                # User clicked "Yes, Clear & Add"
                cart.items.all().delete() 
            else:
                html = render_to_string('partials/cart_conflict_modal.html', {
                    'is_preorder': is_preorder,
                    'item_name': name,
                    'color': color,
                    'original_post_data': request.POST.dict() # Very important for the 'Yes' button
                }, request=request)

                # 2. Send it back as JSON
                return JsonResponse({
                    'status': 'conflict',
                    'modal_html': html
                })


        if cart_item:
            new_quantity = cart_item.quantity + quantity
            if not is_preorder and stock < new_quantity:
                messages.error(request, f"Cannot add {new_quantity} items. Only {stock} available.")
                print(f"Stock check failed for existing item: stock={stock}, new_quantity={new_quantity}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            cart_item.quantity = new_quantity
            cart_item.is_preorder = is_preorder
            cart_item.save()
            messages.info(request, f"Updated quantity for {name} ({color}).")
            print(f"Updated cart item: id={cart_item.id}, new_quantity={new_quantity}, is_preorder={is_preorder}")
        else:
            try:
                cart_item = CartItem.objects.create(
                    cart=cart,
                    content_type=content_type,
                    object_id=product.pk,
                    product=product,
                    variant = variant,
                    name=name,
                    color=color,
                    model=model,
                    ram=ram,
                    storage=storage,
                    unit_price=unit_price,
                    original_price=original_price,
                    quantity=quantity,
                    is_preorder=is_preorder
                )
                messages.success(request, f"{name} ({color}) added to cart!")
                print(f"Created cart item: id={cart_item.id}, quantity={quantity}, is_preorder={is_preorder}")
            except Exception as e:
                messages.error(request, f"Failed to add item to cart: {str(e)}")
                print(f"Error creating cart item: {str(e)}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))

        cart.update_total()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            cart_count = sum(item.quantity for item in cart.items.all())
            return JsonResponse({
                'status': 'success',
                'message': 'Item added/updated in cart',
                'cart_count': cart_count,
                'is_preorder': is_preorder
            })
        
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'redirect_url': '/cart/' if (buy_now or pre_order) else None
            })

        if buy_now or pre_order:
            return redirect('cart')
        return redirect(request.META.get('HTTP_REFERER', 'home'))

class CartView(LoginRequiredMixin, View):
    template_name = 'cart/cart.html'
    login_url = 'login'

    def get_context_data(self, **kwargs):
        context = {}
        cart_items = []
        subtotal = Decimal('0.00')
        delivery_charge = Decimal('0.00')
        any_preorder = False
        all_preorder = True

        if not self.request.user.is_authenticated:
            messages.error(self.request, "Please log in to view your cart.")
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['delivery_charge'] = 0
            context['total'] = 0
            context['any_preorder'] = False
            context['all_preorder'] = False
            context['delivery_option'] = 'inside_dhaka'
            context['is_superuser'] = False
            return context

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['delivery_charge'] = 0
            context['total'] = 0
            context['any_preorder'] = False
            context['all_preorder'] = False
            context['delivery_option'] = 'inside_dhaka'
            context['is_superuser'] = self.request.user.is_superuser
            return context

        # Get delivery option from session
        delivery_option = self.request.session.get('delivery_option', 'inside_dhaka')
        logger.info(f"User: {self.request.user.username}, Delivery option: {delivery_option}, Is superuser: {self.request.user.is_superuser}")

        # Calculate delivery charge
        if delivery_option == 'free_delivery' and self.request.user.is_superuser:
            delivery_charge = Decimal('0.00')
            logger.info("Free delivery selected for superuser")
        else:
            delivery_charge = Decimal('0.00')
            for item in cart.items.all():
                try:
                    if item.content_type.model == 'device':
                        product = Device.objects.prefetch_related('variants').get(device_ref=item.object_id)
                        variant = product.variants.get(ram=item.ram, storage=item.storage)
                        stock = variant.color_stocks.filter(name=item.color).first().stock if variant.color_stocks.filter(name=item.color).exists() else 0
                        stock_image = variant.color_stocks.filter(name=item.color).first().image_url if variant.color_stocks.filter(name=item.color).exists() else None
                        delivery_in_dhaka = product.delivery_in_dhaka or Decimal('0.00')
                        delivery_out_dhaka = product.delivery_out_dhaka or Decimal('0.00')
                    else:
                        product = Accessorise.objects.prefetch_related('color_stocks').get(device_ref=item.object_id)
                        stock = product.color_stocks.filter(name=item.color).first().stock if product.color_stocks.filter(name=item.color).exists() else 0
                        stock_image = product.color_stocks.filter(name=item.color).first().image_url if product.color_stocks.filter(name=item.color).exists() else None
                        delivery_in_dhaka = product.delivery_in_dhaka or Decimal('0.00')
                        delivery_out_dhaka = product.delivery_out_dhaka or Decimal('0.00')

                    item_total = item.total_price
                    subtotal += item_total
                    any_preorder = any_preorder or item.is_preorder
                    all_preorder = all_preorder and item.is_preorder

                    # Calculate maximum delivery charge among items
                    item_delivery_charge = (delivery_in_dhaka if delivery_option == 'inside_dhaka' else delivery_out_dhaka) 
                    if item_delivery_charge > delivery_charge:
                        delivery_charge = item_delivery_charge
                    logger.info(f"Item {item.id} delivery potential: {item_delivery_charge}")

                    cart_items.append({
                        'id': item.id,
                        'product': product,
                        'variant': variant if item.content_type.model == 'device' else None,
                        'color': item.color,
                        'quantity': item.quantity,
                        'unit_price': item.unit_price,
                        'item_total': item_total,
                        'item_model': item.model,
                        'is_preorder': item.is_preorder,
                        'stock': stock,
                        'stock_image': stock_image,
                    })
                except (Device.DoesNotExist, Accessorise.DoesNotExist, DeviceVariant.DoesNotExist) as e:
                    logger.error(f"Error processing item {item.id}: {str(e)}")
                    messages.error(self.request, f"Invalid item {item.name} in cart. Removed.")
                    item.delete()
                    continue

        # Calculate total
        total = subtotal + delivery_charge - (cart.discount or Decimal('0.00'))
        logger.info(f"Subtotal: {subtotal}, Delivery Charge: {delivery_charge}, Discount: {cart.discount}, Total: {total}")

        # Update cart total (assuming update_total doesn't override delivery_charge)
        cart.delivery_charge = delivery_charge  # If Cart model has delivery_charge field
        cart.update_total()

        context['cart_items'] = cart_items
        context['subtotal'] = subtotal
        context['discount'] = cart.discount or Decimal('0.00')
        context['delivery_charge'] = delivery_charge
        context['total'] = total
        context['any_preorder'] = any_preorder
        context['all_preorder'] = all_preorder
        context['delivery_option'] = delivery_option
        context['is_superuser'] = self.request.user.is_superuser
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            action = request.POST.get('action')
            item_id = request.POST.get('item_id')
            quantity = request.POST.get('quantity')
            delivery_option = request.POST.get('delivery_option')

            if not self.request.user.is_authenticated:
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)

            try:
                cart = Cart.objects.get(user=self.request.user)
            except Cart.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)

            if action == 'update_quantity':
                try:
                    item = cart.items.get(id=item_id)
                    quantity = int(quantity)
                    if quantity < 1:
                        return JsonResponse({'status': 'error', 'message': 'Quantity cannot be less than 1.'}, status=400)
                    
                    if item.content_type.model == 'device':
                        variant = DeviceVariant.objects.get(id=item.variant.pk)
                        color_stock = variant.color_stocks.filter(name=item.color).first()
                        stock = color_stock.stock if color_stock else 0
                    else:
                        product = Accessorise.objects.get(device_ref=item.object_id)
                        color_stock = product.color_stocks.filter(name=item.color).first()
                        stock = color_stock.stock if color_stock else 0

                    if not item.is_preorder and stock > 0 and quantity > stock:
                        return JsonResponse({'status': 'error', 'message': f'Only {stock} items available for {item.color}.'}, status=400)

                    item.quantity = quantity
                    item.save()

                    # Recalculate delivery charge
                    delivery_charge = Decimal('0.00')
                    delivery_option = self.request.session.get('delivery_option', 'inside_dhaka')
                    if delivery_option == 'free_delivery' and self.request.user.is_superuser:
                        delivery_charge = Decimal('0.00')
                        logger.info("Free delivery applied for superuser after quantity update")
                    else:
                        for cart_item in cart.items.all():
                            if cart_item.content_type.model == 'device':
                                product = Device.objects.get(device_ref=cart_item.object_id)
                            else:
                                product = Accessorise.objects.get(device_ref=cart_item.object_id)
                            delivery_cost = (product.delivery_in_dhaka if delivery_option == 'inside_dhaka' else product.delivery_out_dhaka) or Decimal('0.00')
                            if delivery_cost > delivery_charge:
                                delivery_charge = delivery_cost
                            logger.info(f"Recalculated item {cart_item.id} delivery potential: {delivery_cost}")

                    subtotal = sum(item.total_price for item in cart.items.all())
                    total = subtotal + delivery_charge - (cart.discount or Decimal('0.00'))

                    cart.delivery_charge = delivery_charge  # If Cart model has delivery_charge field
                    cart.update_total()

                    return JsonResponse({
                        'status': 'success',
                        'message': 'Quantity updated.',
                        'cart_count': sum(item.quantity for item in cart.items.all()),
                        'item_total': str(item.total_price),
                        'subtotal': str(subtotal),
                        'delivery_charge': str(delivery_charge),
                        'discount': str(cart.discount or Decimal('0.00')),
                        'total': str(total)
                    })
                except CartItem.DoesNotExist:
                    return JsonResponse({'status': 'error', 'message': 'Item not found.'}, status=404)
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Invalid quantity.'}, status=400)

            elif action == 'update_delivery_option':
                valid_options = ['inside_dhaka', 'outside_dhaka']
                if self.request.user.is_superuser:
                    valid_options.append('free_delivery')
                if delivery_option not in valid_options:
                    return JsonResponse({'status': 'error', 'message': 'Invalid delivery option.'}, status=400)

                self.request.session['delivery_option'] = delivery_option
                logger.info(f"Updated delivery option to: {delivery_option}")

                delivery_charge = Decimal('0.00')
                if delivery_option == 'free_delivery' and self.request.user.is_superuser:
                    logger.info("Free delivery applied for superuser")
                else:
                    for cart_item in cart.items.all():
                        if cart_item.content_type.model == 'device':
                            product = Device.objects.get(device_ref=cart_item.object_id)
                        else:
                            product = Accessorise.objects.get(device_ref=cart_item.object_id)
                        delivery_cost = (product.delivery_in_dhaka if delivery_option == 'inside_dhaka' else product.delivery_out_dhaka) or Decimal('0.00')
                        if delivery_cost > delivery_charge:
                            delivery_charge = delivery_cost
                        logger.info(f"Delivery item {cart_item.id} potential: {delivery_cost}")

                subtotal = sum(item.total_price for item in cart.items.all())
                total = subtotal + delivery_charge - (cart.discount or Decimal('0.00'))

                cart.delivery_charge = delivery_charge  # If Cart model has delivery_charge field
                cart.delivery_location = delivery_option  # If Cart model has delivery_location field
                cart.update_total()

                return JsonResponse({
                    'status': 'success',
                    'message': 'Delivery option updated.',
                    'subtotal': str(subtotal),
                    'delivery_charge': str(delivery_charge),
                    'discount': str(cart.discount or Decimal('0.00')),
                    'total': str(total)
                })

        return redirect('cart')

class ApplyCouponView(View):
    def post(self, request, *args, **kwargs):
        if not self.request.user.is_authenticated:
            return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)

        coupon_code = request.POST.get('coupon_code')
        if not coupon_code:
            return JsonResponse({'status': 'error', 'message': 'Coupon code is required.'}, status=400)

        try:
            cart = Cart.objects.get(user=self.request.user)
            coupon = Coupon.objects.get(code=coupon_code)
            cart.add_coupon(coupon)
            return JsonResponse({
                'status': 'success',
                'message': f'Coupon {coupon_code} applied successfully.',
                'cart_count': sum(item.quantity for item in cart.items.all()),
                'discount': str(cart.discount),
                'total': str(cart.total_price)
            })
        except Cart.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)
        except Coupon.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Invalid coupon code.'}, status=400)
        except ValidationError as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

        return redirect('cart')

class RemoveFromCartView(View):
    def post(self, request, *args, **kwargs):
        item_id = request.POST.get('item_id')

        print(f"RemoveFromCart: item_id={item_id}")

        if not item_id:
            messages.error(request, "Cart item identifier missing.")
            print("Validation failed: Missing item_id")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart item ID missing.'}, status=400)
            return redirect('cart')

        if not self.request.user.is_authenticated:
            messages.error(request, "Please log in to modify your cart.")
            print("User not authenticated")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)
            return redirect('login')

        try:
            cart = Cart.objects.get(user=self.request.user)
        except Cart.DoesNotExist:
            messages.error(request, "Cart not found.")
            print(f"Cart not found for user {self.request.user.username}")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)
            return redirect('cart')

        try:
            item = cart.items.get(id=item_id)
            item_name = item.name
            item.delete()
            messages.success(request, f"{item_name} removed from cart!")
            print(f"Removed item: id={item_id}, name={item_name}")

            if cart.items.count() == 0:
                cart.delete()
                print(f"Cart deleted for user {self.request.user.username} as it is empty")
                cart = None
        except CartItem.DoesNotExist:
            messages.warning(request, "Item was not found in cart.")
            print(f"Item not found: item_id={item_id}")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Item not found.'}, status=404)
            return redirect('cart')

        if cart:
            # Recalculate delivery charge based on remaining items
            delivery_charge = Decimal('0.00')
            delivery_option = request.session.get('delivery_option', 'inside_dhaka')
            if not (delivery_option == 'free_delivery' and request.user.is_superuser):
                for cart_item in cart.items.all():
                    if cart_item.content_type.model == 'device':
                        product = Device.objects.get(device_ref=cart_item.object_id)
                    else:
                        product = Accessorise.objects.get(device_ref=cart_item.object_id)
                    delivery_cost = (product.delivery_in_dhaka if delivery_option == 'inside_dhaka' else product.delivery_out_dhaka) or Decimal('0.00')
                    if delivery_cost > delivery_charge:
                        delivery_charge = delivery_cost
            
            cart.delivery_charge = delivery_charge
            cart.update_total()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            cart_count = cart.items.count() if cart else 0
            total = cart.total_price if cart else '0.00'
            discount = cart.discount if cart else '0.00'
            subtotal = sum(item.total_price for item in cart.items.all()) if cart else '0.00'
            return JsonResponse({
                'status': 'success',
                'message': 'Item removed from cart.',
                'cart_count': cart_count,
                'total': str(total),
                'delivery_charge': str(delivery_charge) if cart else '0.00',
                'subtotal': str(subtotal),
                'discount': str(discount)
            })

        return redirect('cart')

class UpdateCartView(View):
    def post(self, request, *args, **kwargs):
        # Use the cart_item_key passed from the form/AJAX request
        cart_item_key = request.POST.get('cart_item_key')
        quantity_str = request.POST.get('quantity', '1')

        if not cart_item_key:
            messages.error(request, "Cart item identifier missing.")
            # Handle response for AJAX or regular request
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart item key missing.'}, status=400)
            return redirect('cart')

        try:
            quantity = int(quantity_str)
            if quantity < 0: # Allow 0 for removal via update
                quantity = 0
        except ValueError:
            messages.error(request, "Invalid quantity.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Invalid quantity.'}, status=400)
            return redirect('cart')

        # Get cart from session
        cart = request.session.get('cart', {})

        # Update quantity or remove if quantity is 0
        if cart_item_key in cart:
            if quantity > 0:
                cart[cart_item_key]['quantity'] = quantity
                messages.success(request, "Cart updated successfully!")
            else:
                # Remove item if quantity is set to 0
                del cart[cart_item_key]
                messages.success(request, "Item removed from cart.")

            request.session['cart'] = cart
            request.session.modified = True
        else:
             messages.error(request, "Item not found in cart.")
             if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Item not found in cart.'}, status=404)
             return redirect('cart')


        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            cart_count = sum(item.get('quantity', 0) for item in cart.values())
            # You might need to recalculate totals here if doing live updates
            return JsonResponse({
                'status': 'success',
                'message': 'Cart updated',
                'cart_count': cart_count
                # Include updated totals if needed
            })

        # Redirect to cart page for regular requests
        return redirect('cart')


class ClearCartView(View):
    def post(self, request, *args, **kwargs):
        # Clear the cart
        if 'cart' in request.session:
            del request.session['cart']
            request.session.modified = True
            messages.success(request, "Cart cleared successfully!")
        else:
            messages.info(request, "Cart was already empty.")

        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Cart cleared',
                'cart_count': 0
            })

        # Redirect to cart page for regular requests
        return redirect('cart')
    

