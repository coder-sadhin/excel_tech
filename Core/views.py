from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Core.models import Brand, Category, Color, Coupon
from products.models import Cart, CartItem, Device, DeviceVariant, Features, Sound, Memory, Battery, Connectivity, MainCamera, SelfieCamera
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse
from decimal import Decimal
from django.db.models import Prefetch
from django.contrib.contenttypes.models import ContentType

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."
        
        device = Device.objects.filter(available=True).prefetch_related('variants', 'images')
        accessorise = Accessorise.objects.filter(available=True).prefetch_related('images', "features")

        combined_items = sorted(
            chain(device, accessorise),
            key=attrgetter('created_at'),
            reverse=True
        )

        # Add other context variables
        context['site_title'] = "Mobile Device Shop"
        context['featured_products'] = Device.objects.filter(is_featured=True)[:6]
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.all()
        context['devices'] = combined_items
        context['discount_message'] = "Up to 30% off on select devices!"

        # Remove debug print statement
        return context


class OfferingView(TemplateView):
    template_name = 'offers.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


# this is the view for the product detail page
class ProductDetailView(DetailView):
    # Corrected indentation (removed non-breaking space)
    model = Device
    template_name = 'product/details_page.html'
    context_object_name = 'device'
    slug_field = 'device_ref'
    slug_url_kwarg = 'device_ref'

    def get_queryset(self):
        # Ensure indentation uses regular spaces
        return Device.objects.select_related(
            'device_type', 'platform_info', 'display_info', 'body_info'
        ).prefetch_related(
            'variants', 'colors', 'images', 'main_camera_info', 'selfie_camera_info',
            'sound_info', 'connectivity_info', 'features_info', 'batteries','variants__color_stocks'
        )

    def get_context_data(self, **kwargs):
        # Ensure indentation uses regular spaces
        context = super().get_context_data(**kwargs)
        device = self.get_object()

        # Add all related data to context
        variants = device.variants.all().order_by('price')  # First define variants as a variable
        context['variants'] = variants  # Then assign it to context
        context['colors'] = device.colors.all()
        context['images'] = device.images.all()
        
        context['main_cameras'] = [device.main_camera_info] if device.main_camera_info else []
        context['selfie_cameras'] = [device.selfie_camera_info] if device.selfie_camera_info else []
        
        # Fix: For one-to-one relationships, check if they exist
        try:
            context['sound_info'] = device.sound_info
        except Sound.DoesNotExist:
            context['sound_info'] = None

        try:
            context['connectivity_info'] = device.connectivity_info
        except Connectivity.DoesNotExist:
            context['connectivity_info'] = None

        try:
            context['features_info'] = device.features_info
        except Features.DoesNotExist:
            context['features_info'] = None
            
        context['batteries'] = [device.batteries] if hasattr(device, 'batteries') else []
        
        # Welcome message
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."

        # Extra context
        context['site_title'] = "Mobile Device Shop"

        # Related products (e.g., same brand or category)
        context['related_devices'] = Device.objects.filter(
            brand=device.brand
        ).exclude(device_ref=device.device_ref)[:4]

        return context


class CartView(TemplateView):
    template_name = 'cart/cart.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        cart_items = []
        subtotal = 0
        discount = 0

        if not self.request.user.is_authenticated:
            messages.error(self.request, "Please log in to view your cart.")
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['total'] = 0
            return context

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('product', 'variant'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['total'] = 0
            return context

        for item in cart.items.all():
            device = item.product
            variant = item.variant
            color = item.color

            if not device or not variant:
                messages.error(self.request, f"Invalid item {item.name} in cart. Removed.")
                item.delete()
                continue

            color_stock = variant.color_stocks.filter(color__iexact=color).first()
            is_preorder = item.is_preorder or (not color_stock or color_stock.stock <= 0)
            item_total = item.total_price
            subtotal += item_total

            cart_items.append({
                'id': item.id,
                'device': device,
                'variant': variant,
                'color': color,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'item_total': item_total,
                'is_preorder': is_preorder,
                'stock': color_stock.stock if color_stock else 0
            })

        cart.update_total()
        discount = cart.discount  # Get discount from Cart model
        context['cart_items'] = cart_items
        context['subtotal'] = subtotal
        context['discount'] = discount
        context['total'] = cart.total_price

        return context

    def post(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            action = request.POST.get('action')
            item_id = request.POST.get('item_id')

            if not request.user.is_authenticated:
                return JsonResponse({'status': 'error', 'message': 'Please log in.'}, status=401)

            try:
                cart = Cart.objects.get(user=request.user)
            except Cart.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'Cart not found.'}, status=404)

            if action == 'remove':
                try:
                    item = cart.items.get(id=item_id)
                    item.delete()
                    cart.update_total()
                    return JsonResponse({
                        'status': 'success',
                        'message': 'Item removed from cart.',
                        'cart_count': cart.items.count(),
                        'total': str(cart.total_price),
                        'discount': str(cart.discount)
                    })
                except CartItem.DoesNotExist:
                    return JsonResponse({'status': 'error', 'message': 'Item not found.'}, status=404)

            elif action == 'update_quantity':
                try:
                    item = cart.items.get(id=item_id)
                    quantity = int(request.POST.get('quantity', 1))
                    if quantity < 1:
                        quantity = 1

                    color_stock = item.variant.color_stocks.filter(color__iexact=item.color).first()
                    if not item.is_preorder and color_stock and color_stock.stock > 0 and quantity > color_stock.stock:
                        return JsonResponse({
                            'status': 'error',
                            'message': f'Only {color_stock.stock} items available for {item.color}.'
                        }, status=400)

                    item.quantity = quantity
                    item.save()
                    cart.update_total()
                    return JsonResponse({
                        'status': 'success',
                        'message': 'Quantity updated.',
                        'cart_count': cart.items.count(),
                        'item_total': str(item.total_price),
                        'total': str(cart.total_price),
                        'discount': str(cart.discount)
                    })
                except CartItem.DoesNotExist:
                    return JsonResponse({'status': 'error', 'message': 'Item not found.'}, status=404)
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Invalid quantity.'}, status=400)

        return redirect('cart')


class AddToCartView(View):
    def post(self, request, *args, **kwargs):
        device_ref = request.POST.get('device_ref')
        variant_id = request.POST.get('variant_id')
        color = request.POST.get('color')
        quantity_str = request.POST.get('quantity', '1')
        buy_now = request.POST.get('buy_now') == 'true'

        print(f"AddToCart: device_ref={device_ref}, variant_id={variant_id}, color={color}, quantity_str={quantity_str}, buy_now={buy_now}")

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
            color_stock = variant.color_stocks.filter(color__name__iexact=color).first()
            if not color_stock:
                messages.error(request, f"Color {color} not available for this device.")
                print(f"Color not available: color={color}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            is_preorder = color_stock.stock <= 0
            stock = color_stock.stock
            unit_price = Decimal(variant.final_price_bdt)
            name = f"{product.brand} {product.model_name}"
            ram = variant.ram
            storage = variant.storage
            model = product.model_name
        else:
            color_stock = product.color_stocks.filter(color__name__iexact=color).first()
            if not color_stock:
                messages.error(request, f"Color {color} not available for this accessory.")
                print(f"Color not available: color={color}")
                return redirect(request.META.get('HTTP_REFERER', 'home'))
            is_preorder = color_stock.stock <= 0
            stock = color_stock.stock
            unit_price = Decimal(product.final_price_bdt)
            name = product.name
            ram = None
            storage = None
            model = product.model if product.model else "N/A"

        print(f"AddToCart: product={name}, color={color}, stock={stock}, is_preorder={is_preorder}")

        if not is_preorder and stock < quantity:
            messages.error(request, f"Only {stock} items available for {color}.")
            print(f"Stock check failed: stock={stock}, requested={quantity}")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        if not request.user.is_authenticated:
            messages.error(request, "Please log in to add items to cart.")
            print("User not authenticated")
            return redirect('login')

        cart, created = Cart.objects.get_or_create(user=request.user)

        cart_item = cart.items.filter(
            content_type=content_type,
            object_id=product.device_ref,
            color=color,
            ram=ram,
            storage=storage
        ).first()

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
                    object_id=product.device_ref,
                    product=product,
                    name=name,
                    color=color,
                    model=model,
                    ram=ram,
                    storage=storage,
                    unit_price=unit_price,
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

        if buy_now:
            return redirect('checkout')
        return redirect(request.META.get('HTTP_REFERER', 'home'))

class CartView(View):
    template_name = 'cart/cart.html'

    def get_context_data(self, **kwargs):
        context = {}
        cart_items = []
        subtotal = Decimal('0.00')
        any_preorder = False
        all_preorder = True

        if not self.request.user.is_authenticated:
            messages.error(self.request, "Please log in to view your cart.")
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['total'] = 0
            context['any_preorder'] = False
            context['all_preorder'] = False
            return context

        try:
            cart = Cart.objects.prefetch_related(
                Prefetch('items', queryset=CartItem.objects.select_related('content_type'))
            ).get(user=self.request.user)
        except Cart.DoesNotExist:
            context['cart_items'] = []
            context['subtotal'] = 0
            context['discount'] = 0
            context['total'] = 0
            context['any_preorder'] = False
            context['all_preorder'] = False
            return context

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
                messages.error(self.request, f"Invalid item {item.name} in cart. Removed.")
                item.delete()
                continue

        cart.update_total()
        context['cart_items'] = cart_items
        context['subtotal'] = subtotal
        context['discount'] = cart.discount
        context['total'] = cart.total_price
        context['any_preorder'] = any_preorder
        context['all_preorder'] = all_preorder
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            action = request.POST.get('action')
            item_id = request.POST.get('item_id')
            quantity = request.POST.get('quantity')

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
                        variant = DeviceVariant.objects.get(id=item.variant.id)
                        color_stock = variant.color_stocks.filter(color__name__iexact=item.color).first()
                        stock = color_stock.stock if color_stock else 0
                    else:
                        product = Accessorise.objects.get(device_ref=item.object_id)
                        color_stock = product.color_stocks.filter(color__name__iexact=item.color).first()
                        stock = color_stock.stock if color_stock else 0

                    if not item.is_preorder and stock > 0 and quantity > stock:
                        return JsonResponse({'status': 'error', 'message': f'Only {stock} items available for {item.color}.'}, status=400)

                    print(f"Updating item {item_id} to quantity {quantity}")
                    item.quantity = quantity
                    item.save()
                    cart.update_total()
                    return JsonResponse({
                        'status': 'success',
                        'message': 'Quantity updated.',
                        'cart_count': sum(item.quantity for item in cart.items.all()),
                        'item_total': str(item.total_price),
                        'total': str(cart.total_price),
                        'discount': str(cart.discount)
                    })
                except CartItem.DoesNotExist:
                    return JsonResponse({'status': 'error', 'message': 'Item not found.'}, status=404)
                except ValueError:
                    return JsonResponse({'status': 'error', 'message': 'Invalid quantity.'}, status=400)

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
            cart.update_total()

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            cart_count = cart.items.count() if cart else 0
            total = cart.total_price if cart else '0.00'
            discount = cart.discount if cart else '0.00'
            return JsonResponse({
                'status': 'success',
                'message': 'Item removed from cart.',
                'cart_count': cart_count,
                'total': str(total),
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