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
    model = Device
    template_name = 'product/details_page.html'
    context_object_name = 'device'
    slug_field = 'device_ref'
    slug_url_kwarg = 'device_ref'

    def get_queryset(self):
        return Device.objects.select_related(
            'device_type', 'platform_info', 'display_info', 'body_info'
        ).prefetch_related(
            'variants', 'colors', 'images', 'main_camera_info', 'selfie_camera_info',
            'sound_info', 'connectivity_info', 'features_info', 'batteries'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        device = self.get_object()

        # Add all related data to context
        context['variants'] = device.variants.all().order_by('price')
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
        context['accessory'] = accessorise
        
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
            device = get_object_or_404(Device, device_ref=device_ref)
            quantity = item_data.get('quantity', 1)
            variant_id = item_data.get('variant_id')
            color_id = item_data.get('color_id')
            
            # Fix: Get variant and use its price instead of device.price
            variant = None
            if variant_id:
                variant = get_object_or_404(device.variants, id=variant_id)
                item_total = variant.price * quantity
            else:
                # Fallback to first variant if none specified
                variant = device.variants.first()
                item_total = variant.price * quantity if variant else 0
                
            total += item_total
            
            cart_items.append({
                'device': device,
                'variant': variant,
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
        quantity = int(request.POST.get('quantity', 1))
        variant_id = request.POST.get('variant_id')
        color_id = request.POST.get('color_id')
        
        # Get or initialize the cart
        cart = request.session.get('cart', {})
        
        # Add or update item in cart
        cart[device_ref] = {
            'quantity': quantity,
            'variant_id': variant_id,
            'color_id': color_id
        }
        
        # Save cart to session
        request.session['cart'] = cart
        request.session.modified = True
        
        messages.success(request, "Item added to cart successfully!")
        
        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Item added to cart',
                'cart_count': sum(item['quantity'] for item in cart.values())
            })
        
        # Redirect to cart page for regular requests
        return redirect('cart')


class UpdateCartView(View):
    def post(self, request, *args, **kwargs):
        device_ref = request.POST.get('device_ref')
        quantity = int(request.POST.get('quantity', 1))
        
        # Get cart from session
        cart = request.session.get('cart', {})
        
        # Update quantity if item exists
        if device_ref in cart:
            cart[device_ref]['quantity'] = quantity
            request.session['cart'] = cart
            request.session.modified = True
            
            messages.success(request, "Cart updated successfully!")
        
        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Cart updated',
                'cart_count': sum(item['quantity'] for item in cart.values())
            })
        
        # Redirect to cart page for regular requests
        return redirect('cart')


class RemoveFromCartView(View):
    def post(self, request, *args, **kwargs):
        device_ref = request.POST.get('device_ref')
        
        # Get cart from session
        cart = request.session.get('cart', {})
        
        # Remove item if it exists
        if device_ref in cart:
            del cart[device_ref]
            request.session['cart'] = cart
            request.session.modified = True
            
            messages.success(request, "Item removed from cart!")
        
        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Item removed from cart',
                'cart_count': sum(item['quantity'] for item in cart.values())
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
        
        # Return JSON response for AJAX requests
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'status': 'success',
                'message': 'Cart cleared'
            })
        
        # Redirect to cart page for regular requests
        return redirect('cart')