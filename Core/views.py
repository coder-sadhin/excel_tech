from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise, AccessoryColorStock
from Core.models import Brand, Category
from products.models import  ColorStock, Device, DeviceVariant, Features, MainCamera, SelfieCamera, Sound, Connectivity
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse
from decimal import Decimal, InvalidOperation
from django.db.models import Prefetch
from django.contrib.contenttypes.models import ContentType
from typing import Optional
from django.db import models  # Add this import
from django.db.models import Exists, OuterRef, F, DecimalField, Min, Max
from django.db.models import Q  # Import Q for complex queries
from django.db.models.functions import Coalesce
from decimal import Decimal, Decimal
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger

class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."
        
        # Optimized device query with ALL related data prefetched
        device = Device.objects.filter(available=True).select_related(
            'device_type',  # Optimize device_type access
            'display_info',  # Prefetch display information
            'platform_info',  # Prefetch platform information
            'main_camera_info',  # Prefetch main camera information
            'batteries',  # Prefetch battery information
            'connectivity_info',  # Prefetch connectivity information
            'features_info',  # Prefetch features information
            'body_info'  # Prefetch body information
        ).prefetch_related(
            'variants',  # Prefetch variants
            'variants__color_stocks',  # Prefetch color stocks (contains images)
            'variants__memory',  # Prefetch memory information
        ).order_by('-created_at')  # Order by newest first
        
        # Optimized accessory query with proper prefetch for images
        accessorise = Accessorise.objects.filter(available=True).select_related(
            'device_type'  # Optimize device_type access
        ).prefetch_related(
            'color_stocks',  # Prefetch color stocks (contains images)
            "features"
        ).order_by('-created_at')  # Order by newest first

        # Combine and sort items (already ordered, so this is more efficient)
        combined_items = sorted(
            chain(device, accessorise),
            key=attrgetter('created_at'),
            reverse=True
        )

        # Optimized featured products query with ALL related data
        featured_devices = Device.objects.filter(
            is_featured=True, 
            available=True
        ).select_related(
            'device_type',
            'display_info',
            'platform_info', 
            'main_camera_info',
            'batteries',
            'connectivity_info',
            'features_info',
            'body_info'
        ).prefetch_related(
            'variants',
            'variants__color_stocks',
            'variants__memory'
        )[:8]  # Increased to 8 to match template slice

        # Add context variables
        context['site_title'] = "Mobile Device Shop"
        context['featured_devices'] = featured_devices  # Changed from 'featured_products' to 'featured_devices'
        context['categories'] = Category.objects.all()
        context['brands'] = Brand.objects.all()
        context['devices'] = combined_items
        context['discount_message'] = "Up to 30% off on select devices!"

        # Add banner data if context processor is not used
        try:
            from .models import BannerSlide, SideProduct, SpecialOffer, BannerSettings
            context['banner_slides'] = BannerSlide.objects.filter(is_active=True).order_by('order')
            context['side_products'] = SideProduct.objects.filter(is_active=True).order_by('order')[:2]
            context['special_offer'] = SpecialOffer.objects.filter(is_active=True).first()
            context['banner_settings'] = BannerSettings.objects.first()
        except ImportError:
            # Banner models don't exist yet
            pass

        return context

class OfferingView(TemplateView):
    template_name = 'offers.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context


class SearchProductsView(View):
    """
    Class-based view for handling product search functionality.
    Returns JSON response with search results for both devices and accessories.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Handle GET request for product search.
        
        Query Parameters:
            q (str): Search query string
            
        Returns:
            JsonResponse: JSON response containing search results
        """
        query = request.GET.get('q', '').strip()
        
        # Return empty results for queries shorter than 2 characters
        if len(query) < 2:
            return JsonResponse({'results': []})
        
        # Search devices with optimized queries
        devices = self._search_devices(query)
        
        # Search accessories with optimized queries
        accessories = self._search_accessories(query)
        
        # Process and combine results
        results = []
        results.extend(self._process_device_results(devices))
        results.extend(self._process_accessory_results(accessories))
        
        return JsonResponse({'results': results})
    
    def _search_devices(self, query):
        """
        Search for devices based on query.
        
        Args:
            query (str): Search query string
            
        Returns:
            QuerySet: Filtered device queryset
        """
        return Device.objects.filter(
            available=True
        ).filter(
            models.Q(brand__icontains=query) |
            models.Q(model_name__icontains=query) |
            models.Q(device_type__name__icontains=query)
        ).select_related('device_type').prefetch_related(
            'variants__color_stocks'
        )[:10]
    
    def _search_accessories(self, query):
        """
        Search for accessories based on query.
        
        Args:
            query (str): Search query string
            
        Returns:
            QuerySet: Filtered accessory queryset
        """
        return Accessorise.objects.filter(
            available=True
        ).filter(
            models.Q(name__icontains=query) |
            models.Q(device_type__name__icontains=query)
        ).select_related('device_type').prefetch_related(
            'color_stocks'
        )[:10]
    
    def _process_device_results(self, devices):
        """
        Process device queryset into JSON-serializable format.
        
        Args:
            devices (QuerySet): Device queryset
            
        Returns:
            list: List of device dictionaries
        """
        results = []
        
        for device in devices:
            # Get first available image
            image_url = self._get_device_image(device)
            
            # Get price from first variant
            price = self._get_device_price(device)
            
            results.append({
                'id': device.device_ref,
                'name': f"{device.brand} {device.model_name}",
                'type': 'device',
                'image': image_url,
                'price': str(price) if price else 'N/A',
                'url': reverse('product_detail', kwargs={'device_ref': device.device_ref})
            })
        
        return results
    
    def _process_accessory_results(self, accessories):
        """
        Process accessory queryset into JSON-serializable format.
        
        Args:
            accessories (QuerySet): Accessory queryset
            
        Returns:
            list: List of accessory dictionaries
        """
        results = []
        
        for accessory in accessories:
            # Get first available image
            image_url = self._get_accessory_image(accessory)
            
            results.append({
                'id': accessory.device_ref,
                'name': accessory.name,
                'type': 'accessory',
                'image': image_url,
                'price': str(accessory.price) if accessory.price else 'N/A',
                'url': reverse('accessory_detail', kwargs={'device_ref': accessory.device_ref})
            })
        
        return results
    
    def _get_device_image(self, device):
        """
        Get the first available image URL for a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            str or None: Image URL or None if no image found
        """
        if device.variants.exists():
            for variant in device.variants.all():
                if variant.color_stocks.exists():
                    color_stock = variant.color_stocks.first()
                    if color_stock.image_url:
                        return color_stock.image_url
        return None
    
    def _get_accessory_image(self, accessory):
        """
        Get the first available image URL for an accessory.
        
        Args:
            accessory (Accessorise): Accessory instance
            
        Returns:
            str or None: Image URL or None if no image found
        """
        if accessory.color_stocks.exists():
            color_stock = accessory.color_stocks.first()
            if color_stock.image_url:
                return color_stock.image_url
        return None
    
    def _get_device_price(self, device):
        """
        Get the price from the first variant of a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            Decimal or None: Price or None if no variant found
        """
        if device.variants.exists():
            return device.variants.first().price
        return None
    

class AllProductsView(View):
    template_name = 'product/all_products.html'

    def get(self, request, *args, **kwargs):
        # Base querysets with prefetch for efficiency
        devices = Device.objects.filter(available=True).prefetch_related(
            Prefetch('variants', queryset=DeviceVariant.objects.prefetch_related('color_stocks'))
        )
        accessories = Accessorise.objects.filter(available=True).prefetch_related('color_stocks')

        # Parse filters from GET params
        brand_filter = request.GET.get('brand', '').strip()
        model_filter = request.GET.get('model', '').strip()
        category_filter = request.GET.get('category', '').strip()
        color_filter = request.GET.get('color', '').strip()
        min_price_str = request.GET.get('min_price', '').strip()
        max_price_str = request.GET.get('max_price', '').strip()

        # Apply category filter
        selected_category = None
        if category_filter:
            try:
                selected_category = int(category_filter)
                devices = devices.filter(device_type_id=selected_category)
                accessories = accessories.filter(device_type_id=selected_category)
            except (ValueError, TypeError):
                pass  # Invalid or empty input

        # Apply brand filter
        if brand_filter:
            devices = devices.filter(brand__icontains=brand_filter)
            accessories = accessories.filter(brand__icontains=brand_filter)

        # Apply model filter
        if model_filter:
            devices = devices.filter(model_name__icontains=model_filter)
            accessories = accessories.filter(Q(model__icontains=model_filter) | Q(name__icontains=model_filter))

        # Apply color filter
        if color_filter:
            devices = devices.filter(
                variants__color_stocks__name__icontains=color_filter,
                variants__color_stocks__stock__gt=0
            ).distinct()
            accessories = accessories.filter(
                color_stocks__name__icontains=color_filter,
                color_stocks__stock__gt=0
            ).distinct()

        # Price range filter
        min_price = Decimal('0')
        max_price = Decimal('999999999')

        if min_price_str or max_price_str:
            try:
                if min_price_str:
                    min_price = Decimal(min_price_str)
                if max_price_str:
                    max_price = Decimal(max_price_str)
            except (ValueError, InvalidOperation):
                min_price = Decimal('0')
                max_price = Decimal('999999999')

            # For devices: final price is variant.price + device.profit_margin
            device_subquery = DeviceVariant.objects.filter(
                device=OuterRef('pk'),  # Make sure DeviceVariant has a ForeignKey named 'device'
                price__gte=min_price - OuterRef('profit_margin'),
                price__lte=max_price - OuterRef('profit_margin')
            )

            devices = devices.filter(Exists(device_subquery))

            # For accessories: final price is price + profit_margin
            accessories = accessories.annotate(
                final_price=Coalesce(
                    F('price') + F('profit_margin'),
                    Decimal('0'),
                    output_field=DecimalField()
                )
            ).filter(
                final_price__gte=min_price,
                final_price__lte=max_price
            )

        # Build unified product list
        product_list = []

        for device in devices:
            variants = device.variants.all()
            if not variants:
                continue
            min_final_price = min(v.final_price_bdt for v in variants)
            colors = set(cs.name for v in variants for cs in v.color_stocks.all() if cs.stock > 0)
            first_image = next((cs.image_url for v in variants for cs in v.color_stocks.all() if cs.image_url), None)
            product_list.append({
                'type': 'device',
                'brand': device.brand,
                'name': device.model_name,
                'min_price': min_final_price,
                'colors': colors,
                'description': device.description,
                'is_featured': device.is_featured,
                'image_url': first_image.url if first_image and hasattr(first_image, 'url') else '',
                'detail_url': '',
                'created_at': device.created_at,
            })
                # 'detail_url': reverse('device-detail', args=[device.device_ref]),

        for acc in accessories:
            colors = set(cs.name for cs in acc.color_stocks.all() if cs.stock > 0)
            first_image = next((cs.image_url for cs in acc.color_stocks.all() if cs.image_url), None)
            product_list.append({
                'type': 'accessory',
                'brand': acc.brand,
                'name': acc.name,
                'min_price': acc.final_price_bdt,
                'colors': colors,
                'description': acc.description,
                'is_featured': acc.is_featured,
                'image_url': first_image.url if first_image and hasattr(first_image, 'url') else '',
                'detail_url': '',
                'created_at': acc.created_at,
            })
                # 'detail_url': reverse('accessory-detail', args=[acc.device_ref]),

        # Sort by created_at descending
        product_list.sort(key=lambda p: p['created_at'], reverse=True)

        # Pagination (example: 20 per page)
        page = request.GET.get('page', 1)
        paginator = Paginator(product_list, 20)
        try:
            products_page = paginator.page(page)
        except PageNotAnInteger:
            products_page = paginator.page(1)
        except EmptyPage:
            products_page = paginator.page(paginator.num_pages)

        # Prepare filter options
        categories = Category.objects.all()

        # Brands: filter and distinct before union
        device_brands = Device.objects.filter(brand__isnull=False).values_list('brand', flat=True).distinct()
        accessory_brands = Accessorise.objects.filter(brand__isnull=False).values_list('brand', flat=True).distinct()
        brands_union = device_brands.union(accessory_brands)
        brands = sorted(list(brands_union))

        # Colors: same approach
        color_stock_names = ColorStock.objects.values_list('name', flat=True).distinct()
        accessory_color_stock_names = AccessoryColorStock.objects.values_list('name', flat=True).distinct()
        colors_union = color_stock_names.union(accessory_color_stock_names)
        colors = sorted(list(colors_union))

        # Overall min/max for price slider
        device_min = DeviceVariant.objects.annotate(
            final=F('price') + F('device__profit_margin')
        ).aggregate(min_p=Min('final'))['min_p'] or Decimal('0')
        device_max = DeviceVariant.objects.annotate(
            final=F('price') + F('device__profit_margin')
        ).aggregate(max_p=Max('final'))['max_p'] or Decimal('0')
        acc_min = Accessorise.objects.annotate(
            final=F('price') + F('profit_margin')
        ).aggregate(min_p=Min('final'))['min_p'] or Decimal('0')
        acc_max = Accessorise.objects.annotate(
            final=F('price') + F('profit_margin')
        ).aggregate(max_p=Max('final'))['max_p'] or Decimal('0')
        overall_min_price = min(device_min, acc_min)
        overall_max_price = max(device_max, acc_max)

        context = {
            'products': products_page,
            'categories': categories,
            'brands': brands,
            'colors': colors,
            'overall_min_price': overall_min_price,
            'overall_max_price': overall_max_price,
            'selected_category': selected_category,
            'current_filters': {
                'brand': brand_filter,
                'model': model_filter,
                'color': color_filter,
                'min_price': min_price_str,
                'max_price': max_price_str,
            }
        }

        return render(request, self.template_name, context)