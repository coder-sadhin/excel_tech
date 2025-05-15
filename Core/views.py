from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Core.models import Brand, Category, Color
from products.models import Device, Features, Sound, Memory, Battery, Connectivity, MainCamera, SelfieCamera
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse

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
            'sound_info', 'connectivity_info', 'features_info', 'batteries'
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
        
<<<<<<< HEAD
        # Add color stock information
        color_stocks = []
        for variant in variants:
            # Get color stocks for this variant
            variant_color_stocks = variant.color_stocks.all()
            for color_stock in variant_color_stocks:
                color_stocks.append({
                    'variant': variant,
                    'color': color_stock.color,
                    'stock': color_stock.stock,
                    'is_available': color_stock.stock > 0
                })
        context['color_stocks'] = color_stocks

        # Use try/except for single related objects, wrap in list if template requires it
        try:
            main_camera = device.main_camera_info
            context['main_cameras'] = [main_camera] # Wrap in list
        except MainCamera.DoesNotExist:
            context['main_cameras'] = []

        try:
            selfie_camera = device.selfie_camera_info
            context['selfie_cameras'] = [selfie_camera] # Wrap in list
        except SelfieCamera.DoesNotExist:
            context['selfie_cameras'] = []

        # Keep try/except for other potentially single relationships
=======
        context['main_cameras'] = [device.main_camera_info] if device.main_camera_info else []
        context['selfie_cameras'] = [device.selfie_camera_info] if device.selfie_camera_info else []
        
        # Fix: For one-to-one relationships, check if they exist
>>>>>>> akkas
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
<<<<<<< HEAD

        # Apply same pattern for batteries, assuming it's single based on prior errors
        try:
            battery = device.batteries
            context['batteries'] = [battery] # Wrap in list
        except Battery.DoesNotExist:
            context['batteries'] = []

=======
            
        context['batteries'] = [device.batteries] if hasattr(device, 'batteries') else []
        
>>>>>>> akkas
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
    

class AccessoriseDetailView(DetailView):
    model = Accessorise
    template_name = 'product/details_page_for_acc.html'
    context_object_name = 'accessorise'
    slug_field = 'device_ref'
    slug_url_kwarg = 'device_ref'

    def get_queryset(self):
        return Accessorise.objects.select_related(
            'device_type', 'features'
        ).prefetch_related(
            'images', 'colors'
        )
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        accessorise = self.get_object()

        # Add all related data to context
        context['images'] = accessorise.images.all()
        context['colors'] = accessorise.colors.all()
        
        # Welcome message
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."

        # Extra context
        context['site_title'] = "Mobile Device Shop"

        return context



class CartView(TemplateView):
    template_name = 'cart/cart.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get cart from session or initialize empty cart
        cart = self.request.session.get('cart', {})
        cart_items = []
        total = 0

        # Process cart items
        for device_ref, item_data in cart.items():
            try:
                device = Device.objects.prefetch_related('variants').get(device_ref=device_ref)
            except Device.DoesNotExist:
                # Handle case where device_ref in cart is invalid (e.g., remove it)
                messages.error(self.request, f"Device with ref {device_ref} not found. Removed from cart.")
                del cart[device_ref]
                self.request.session['cart'] = cart
                self.request.session.modified = True
                continue # Skip to next item

            quantity = item_data.get('quantity', 1)
            variant_id = item_data.get('variant_id')
            color_id = item_data.get('color_id') # Assuming you might use this later

            # Get variant and use its price
            variant = None
            item_total = 0
            try:
                if variant_id:
                    # Use filter().first() to avoid DoesNotExist if variant removed after adding to cart
                    variant = device.variants.filter(id=variant_id).first()
                    if variant:
                        item_total = variant.price * quantity
                    else:
                         messages.warning(self.request, f"Selected variant for {device.name} no longer available. Please re-select.")
                         # Optionally remove/reset item in cart here
                else:
                    # Fallback to first variant if none specified in cart
                    variant = device.variants.order_by('price').first()
                    if variant:
                        item_total = variant.price * quantity
                    else:
                        # Handle case where device has NO variants at all
                        messages.error(self.request, f"Device {device.name} has no available variants.")
                        # Optionally remove/reset item in cart here

            except Exception as e: # Catch potential errors during variant lookup/price calculation
                 messages.error(self.request, f"Error processing item {device.name}: {e}")
                 # Optionally remove/reset item in cart here

            total += item_total

            cart_items.append({
                'device': device,
                'variant': variant, # Will be None if not found or error occurred
                'quantity': quantity,
                'color_id': color_id,
                'item_total': item_total
            })

        context['cart_items'] = cart_items
        context['subtotal'] = total
        context['total'] = total  # Will be updated if you add shipping, discounts, etc.

        return context


class AddToCartView(View):
    def post(self, request, *args, **kwargs):
        device_ref = request.POST.get('device_ref')
        quantity_str = request.POST.get('quantity', '1')
        variant_id = request.POST.get('variant_id')
        color_id = request.POST.get('color_id') # Store color if needed

        # Basic validation
        if not device_ref:
             messages.error(request, "Device reference missing.")
             return redirect(request.META.get('HTTP_REFERER', 'home')) # Redirect back

        try:
            quantity = int(quantity_str)
            if quantity < 1:
                quantity = 1 # Ensure quantity is at least 1
        except ValueError:
            messages.error(request, "Invalid quantity specified.")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        # Check if device exists
        try:
            device = Device.objects.prefetch_related('variants').get(device_ref=device_ref)
        except Device.DoesNotExist:
            messages.error(request, "Device not found.")
            return redirect(request.META.get('HTTP_REFERER', 'home'))

        # Check if selected variant exists for this device (if provided)
        selected_variant = None
        if variant_id:
            try:
                selected_variant = device.variants.get(id=variant_id)
            except device.variants.model.DoesNotExist:
                 messages.error(request, "Selected variant not found for this device.")
                 return redirect(request.META.get('HTTP_REFERER', 'home'))
        else:
            # If no variant ID provided, maybe default to first or require selection?
            # For now, let's assume variant_id is required if device has variants
            if device.variants.exists():
                 messages.error(request, "Please select a device variant.")
                 return redirect(request.META.get('HTTP_REFERER', 'home'))
            # If device has no variants, variant_id can be None

        # Get or initialize the cart
        cart = request.session.get('cart', {})

        # Use a unique key for cart item, e.g., device_ref + variant_id
        # This prevents overwriting if adding the same device with a different variant
        cart_item_key = f"{device_ref}"
        if selected_variant:
            cart_item_key += f"_{selected_variant.id}"

        # Add or update item in cart
        if cart_item_key in cart:
            # Item already exists, update quantity (or replace, depending on desired logic)
            cart[cart_item_key]['quantity'] += quantity
            messages.info(request, f"Updated quantity for {device.name} in cart.")
        else:
            # Add new item
            cart[cart_item_key] = {
                'quantity': quantity,
                'variant_id': variant_id, # Store the actual variant ID used
                'color_id': color_id,
                'device_ref': device_ref # Store device_ref for easier lookup in CartView
            }
            messages.success(request, f"{device.name} added to cart successfully!")

        # Save cart to session
        request.session['cart'] = cart
        request.session.modified = True

        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            # Calculate total count for the badge/indicator
            cart_count = sum(item.get('quantity', 0) for item in cart.values())
            return JsonResponse({
                'status': 'success',
                'message': 'Item added/updated in cart',
                'cart_count': cart_count
            })

        # Redirect to cart page for regular requests (or back to product page)
        # return redirect('cart')
        return redirect(request.META.get('HTTP_REFERER', 'home')) # Redirect back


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


class RemoveFromCartView(View):
    def post(self, request, *args, **kwargs):
        # Use the cart_item_key passed from the form/AJAX request
        cart_item_key = request.POST.get('cart_item_key')

        if not cart_item_key:
            messages.error(request, "Cart item identifier missing.")
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                return JsonResponse({'status': 'error', 'message': 'Cart item key missing.'}, status=400)
            return redirect('cart')

        # Get cart from session
        cart = request.session.get('cart', {})

        # Remove item if it exists
        if cart_item_key in cart:
            del cart[cart_item_key]
            request.session['cart'] = cart
            request.session.modified = True
            messages.success(request, "Item removed from cart!")
        else:
            messages.warning(request, "Item was not found in cart.")


        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            cart_count = sum(item.get('quantity', 0) for item in cart.values())
            return JsonResponse({
                'status': 'success',
                'message': 'Item removed from cart',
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