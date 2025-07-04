from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Core.models import Brand, Category
from .models import  Device, Features, MainCamera, SelfieCamera, Sound, Connectivity
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse
from decimal import Decimal
from django.db.models import Prefetch
from django.contrib.contenttypes.models import ContentType
from typing import Optional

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
            'variants', 'main_camera_info', 'selfie_camera_info',
            'sound_info', 'connectivity_info', 'features_info', 'batteries',
            'variants__color_stocks'
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        device = self.get_object()

        # Add variants to context
        variants = device.variants.all().order_by('price')
        context['variants'] = variants

        # Set default color from the first variant's color_stocks
        default_color: Optional[str] = 'Unknown'
        if variants.exists():
            first_variant = variants.first()
            color_stock = first_variant.color_stocks.first()
            if color_stock and color_stock.name:
                default_color = color_stock.name
        context['default_color'] = default_color

        # One-to-one relationships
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

        # Related products
        context['related_devices'] = Device.objects.filter(
            brand=device.brand
        ).exclude(device_ref=device.device_ref)[:4]

        return context
    
