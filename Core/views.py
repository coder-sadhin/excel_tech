from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Core.models import Brand, Category
from products.models import  Device, Features, MainCamera, SelfieCamera, Sound, Connectivity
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
        context['default_color'] = device.colors.first() if device.colors.exists() else None
        context['images'] = device.images.all()
        
        # Fix: For one-to-one relationships, check if they exist
        try:
            context['main_cameras'] = device.main_camera_info
        except MainCamera.DoesNotExist:
            context['main_cameras'] = None

        try:
            context['selfie_cameras'] = device.selfie_camera_info
        except SelfieCamera.DoesNotExist:
            context['selfie_cameras'] = None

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
