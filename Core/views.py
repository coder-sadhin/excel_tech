from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from products.models import Category, Device, Device_Brand
from django.contrib import messages

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."

        # Add other context variables
        context['site_title'] = "Mobile Device Shop"
        context['featured_products'] = Device.objects.filter(is_featured=True)[:6]
        context['categories'] = Category.objects.all()
        context['brands'] = Device_Brand.objects.all()
        context['devices'] = Device.objects.filter(available=True).prefetch_related('variants', 'images')
        context['discount_message'] = "Up to 30% off on select devices!"

        print("25",context['devices'])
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

    # def get_queryset(self):
    #     return Device.objects.select_related(
    #         'brand', 'device_type', 'description', 'platform_info',
    #         'display_info', 'network_info', 'body_info', 'expert_rating'
    #     ).prefetch_related(
    #         'variants', 'colors', 'images', 'main_camera_info', 'selfie_camera_info',
    #         'sound_info', 'connectivity_info', 'features_info', 'batteries'
    #     )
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


class ProductDetailView(DetailView):
    model = Device
    template_name = 'product/details_page.html'
    context_object_name = 'device'
    slug_field = 'device_ref'
    slug_url_kwarg = 'device_ref'

    def get_queryset(self):
        return Device.objects.select_related(
            'device_type',  # This is a ForeignKey
            'platform_info',  # Platform info is linked via OneToOneField
            'display_info',   # Display info is linked via OneToOneField
            'body_info'       # Body info is linked via OneToOneField
        ).prefetch_related(
            'variants',  # Variants are linked via a reverse relation from DeviceVariant
            'colors',    # Colors are linked via a ManyToManyField
            'images',    # Images are linked via a reverse relation from DeviceImage
            'main_camera_info',  # Main camera info is linked via a ForeignKey
            'selfie_camera_info',  # Selfie camera info is linked via a ForeignKey
            'sound_info',         # Sound info is linked via a ForeignKey
            'connectivity_info',  # Connectivity info is linked via a ForeignKey
            'features_info',      # Features info is linked via a ForeignKey
            'batteries'           # Batteries are linked via a reverse relation from Battery
        )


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
            
            # Calculate item total
            item_total = device.price * quantity
            total += item_total
            
            cart_items.append({
                'device': device,
                'quantity': quantity,
                'variant_id': variant_id,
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