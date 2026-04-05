from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.core.serializers.json import DjangoJSONEncoder  # Add this import
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin 
from Accessories.models import Accessorise, AccessoryColorStock
from django.conf import settings  # Add this import
import os  # Add this import
import random  # Add this import
from datetime import datetime, timedelta  # Add this import
from Outlets.models import OutletModalImage  # Add this import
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
from django.db.models import Exists, OuterRef, F, DecimalField, Min, Max, Sum, Case, When, IntegerField
from django.db.models import Q  # Import Q for complex queries
from django.db.models.functions import Coalesce
from decimal import Decimal, Decimal
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
# Add Banner model imports
from Banner.models import BannerCarousel, BannerImage, BannerFeature, BannerStatistic
from django.templatetags.static import static
import logging
logger = logging.getLogger(__name__)

# add api for developing process


class HomeView(TemplateView):
    template_name = 'home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Default OG image
        context['og_image_url'] = self.request.build_absolute_uri(static('images/og.jpg'))
        
        if self.request.user.is_authenticated:
            context['welcome_message'] = f"Welcome, {self.request.user.first_name} ({self.request.user.email})!"
        else:
            context['welcome_message'] = "Welcome to our site! Please log in or register."
        
        
        # Add screen protector specific query
              
        screen_protectors = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Screen Protector',
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        # Add Mobile Cover specific query
        # Get mobile covers and print data for debugging
        mobile_covers = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Mobile Cover',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]


        camera_lenses = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Camera Lens',
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        
        power_banks = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Power Bank',
             
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        laptops = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Laptop',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:8]
        
        fitness_wearables = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Fitness & Wearables',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        gaming_mania = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Gaming Mania',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        sound_surround = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='Sound Surround',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        Back_Pack = Accessorise.objects.filter(
            available=True,
            device_type__name__iexact='BackPack',
            
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).annotate(
            total_stock=Sum('color_stocks__stock'),
            stock_priority=Case(
                When(total_stock__gte=10, then=1),  # High stock (10+)
                When(total_stock__gte=5, then=2),   # Medium stock (5-9)
                When(total_stock__gte=1, then=3),   # Low stock (1-4)
                default=4,  # Out of stock (shouldn't appear due to filter)
                output_field=IntegerField()
            )
        ).distinct().order_by('stock_priority', '-total_stock', '-created_at')[:4]
        
        

       # Optimized device query with ALL related data prefetched - Only in stock items
            # Query devices with stock and related data
        devices = Device.objects.filter(
                available=True,
                variants__color_stocks__stock__gt=0  # Changed from stock_quantity to stock
            ).select_related(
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
            ).distinct().order_by('-created_at')  # Order by newest first, distinct to avoid duplicates
        def _get_device_stock_status(self, device):
            """
            Get stock status for a device.
            
            Args:
                device (Device): Device instance
                
            Returns:
                str: Stock status
            """
            try:
                if hasattr(device, 'variants') and device.variants.exists():
                    total_stock = 0
                    for variant in device.variants.all():
                        if hasattr(variant, 'color_stocks'):
                            for color_stock in variant.color_stocks.all():
                                total_stock += getattr(color_stock, 'stock', 0)  # Changed from stock_quantity to stock
                    
                    if total_stock > 10:
                        return 'in_stock'
                    elif total_stock > 0:
                        return 'low_stock'
                    else:
                        return 'out_of_stock'
            except Exception:
                pass
            return 'unknown'
        
        def _get_accessory_stock_status(self, accessory):
            """
            Get stock status for an accessory.
            
            Args:
                accessory (Accessorise): Accessory instance
                
            Returns:
                str: Stock status
            """
            try:
                if hasattr(accessory, 'color_stocks') and accessory.color_stocks.exists():
                    total_stock = sum(
                        getattr(color_stock, 'stock', 0)  # Changed from stock_quantity to stock
                        for color_stock in accessory.color_stocks.all()
                    )
                    
                    if total_stock > 10:
                        return 'in_stock'
                    elif total_stock > 0:
                        return 'low_stock'
                    else:
                        return 'out_of_stock'
            except Exception:
                pass
            return 'unknown'
        

        # Query accessories
        accessories = Accessorise.objects.filter(
            available=True
        ).select_related(
            'device_type'
        ).prefetch_related(
            'color_stocks',
            'features'
        ).order_by('-created_at')

        # Combine and sort items
        combined_items = sorted(
            chain(devices, accessories),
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
        ).annotate(
            total_stock=Sum('variants__color_stocks__stock')
        ).order_by('-updated_at')[:4]  # Increased to 8 to match template slice

        # Used the same stock status functions for featured devices
        used_devices = Device.objects.filter(
            device_type__name__iexact="Used Phone",   # 👈 key filter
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
        ).annotate(
            total_stock=Coalesce(Sum('variants__color_stocks__stock'), 0)
        ).order_by('-total_stock')[:4]


        # Add Banner data with optimized queries
        try:
            # Get active banner carousels with all related data
            banner_carousels = BannerCarousel.objects.filter(
                is_active=True
            ).prefetch_related(
                Prefetch('images', queryset=BannerImage.objects.order_by('order')),
                Prefetch('features', queryset=BannerFeature.objects.filter(is_active=True).order_by('order')),
                Prefetch('statistics', queryset=BannerStatistic.objects.filter(is_active=True).order_by('order'))
            ).order_by('-created_at')

            # Get primary banner (first active banner)
            primary_banner = banner_carousels.first()
            
            # Get banner images for carousel
            banner_images = []
            if primary_banner:
                banner_images = primary_banner.images.all()
            
            # Get banner features for secondary display
            banner_features = []
            if primary_banner:
                banner_features = primary_banner.features.all()[:2]  # Limit to 2 for secondary images
            
            # Get banner statistics if needed
            banner_statistics = []
            if primary_banner:
                banner_statistics = primary_banner.statistics.all()

            context.update({
                'banner_carousels': banner_carousels,
                'primary_banner': primary_banner,
                'banner_images': banner_images,
                'banner_features': banner_features,
                'banner_statistics': banner_statistics,
            })
            
        except Exception as e:
            # Fallback to empty data if Banner models have issues
            context.update({
                'banner_carousels': [],
                'primary_banner': None,
                'banner_images': [],
                'banner_features': [],
                'banner_statistics': [],
            })

        # Add context variables
        context['site_title'] = "Mobile Device Shop"
        context['featured_devices'] = featured_devices  # Changed from 'featured_products' to 'featured_devices'
        context['used_devices'] = used_devices  # Added used devices context
        context['categories'] = Category.objects.all().order_by('order', 'name')
        context['brands'] = Brand.objects.all()
        context['devices'] = combined_items
        context['screen_protectors'] = screen_protectors 
        context['mobile_covers'] = mobile_covers
        context['camera_lenses'] = camera_lenses
        context['power_banks'] = power_banks
        context['laptops'] = laptops
        context['fitness_wearables'] = fitness_wearables
        context['gaming_mania'] = gaming_mania
        context['sound_surround'] = sound_surround
        context['Back_Pack'] = Back_Pack
        






        context['discount_message'] = "Up to 30% off on select devices!"
        
        # Add outlet modal context
        context['outlet_modal'] = OutletModalImage.get_active_modal()

        # Add legacy banner data if context processor is not used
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


class SearchProductsView2(View):
    """
    Class-based view for handling product search functionality.
    Returns JSON response with search results for both devices and accessories.
    Enhanced with better model name search and product display.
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
        
        try:
            # Search devices with optimized queries
            devices = self._search_devices(query)
            
            # Search accessories with optimized queries
            accessories = self._search_accessories(query)
            
            # Process and combine results
            results = []
            results.extend(self._process_device_results(devices))
            results.extend(self._process_accessory_results(accessories))
            
            # Sort results by relevance (exact matches first, then partial matches)
            results = self._sort_results_by_relevance(results, query)
            
            return JsonResponse({
                'results': results,
                'total_count': len(results),
                'query': query
            })
            
        except Exception as e:
            # Log the error and return empty results
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Search error: {str(e)}")
            return JsonResponse({'results': [], 'error': 'Search temporarily unavailable'})
    
    def _search_devices(self, query):
        """
        Search for devices based on query with enhanced model name matching.
        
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
            models.Q(device_type__name__icontains=query) |
            models.Q(tags__icontains=query) | 
            # Enhanced search: search in combined brand + model name
            models.Q(brand__icontains=query.split()[0] if query.split() else query) &
            models.Q(model_name__icontains=' '.join(query.split()[1:]) if len(query.split()) > 1 else query)
        ).select_related('device_type').prefetch_related(
            'variants__color_stocks'
        ).distinct()[:15]  # Increased limit for better results
    
    def _search_accessories(self, query):
        queryset = Accessorise.objects.filter(available=True)

        if query:
            queryset = queryset.filter(
                Q(name__icontains=query) |
                Q(model__icontains=query) |
                Q(brand__icontains=query) |
                Q(tags__icontains=query) |
                Q(device_type__name__icontains=query) # Assuming Category model has a 'name' field
            )

        return queryset.select_related('device_type').prefetch_related(
            'color_stocks'
        ).distinct()[:15]
        # return Accessorise.objects.filter(
        #     available=True
        # ).filter(
        #     models.Q(name__icontains=query) |
        #     models.Q(brand__icontains=query) |
        #     models.Q(device_type__name__icontains=query) |
        #     models.Q(tags__icontains=query) | 
        #     # Enhanced search for accessories
        #     models.Q(model__icontains=query) if hasattr(Accessorise, 'model') else models.Q(name__icontains=query)
        # ).select_related('device_type').prefetch_related(
        #     'color_stocks'
        # ).distinct()[:15]
    
    def _process_device_results(self, devices):
        """
        Process device queryset into JSON-serializable format with enhanced data.
        
        Args:
            devices (QuerySet): Device queryset
            
        Returns:
            list: List of device dictionaries
        """
        results = []
        
        for device in devices:
            try:
                # Get first available image
                image_url = self._get_device_image(device)
                
                # Get price from first variant
                #price = self._get_device_price(device)
                price = self._get_device_price(device)
                
                # Get stock status
                stock_status = self._get_device_stock_status(device)
                
                # Generate URL safely
                try:
                    detail_url = reverse('product_detail', kwargs={'device_ref': device.device_ref})
                except:
                    detail_url = f"/products/device/{device.device_ref}/"
                
                # Handle price formatting more robustly
                price_str = 'N/A'
                price_formatted = 'Price on request'
                
                if price is not None:
                    try:
                        # Convert to float for formatting
                        price_float = float(price)
                        if price_float > 0:
                            price_str = str(price_float)
                            price_formatted = f"৳{price_float:,.0f}"
                    except (ValueError, TypeError):
                        pass
                
                results.append({
                    'id': device.device_ref,
                    'name': f"{device.brand} {device.model_name}",
                    'brand': device.brand,
                    'model': device.model_name,
                    'type': 'device',
                    'category': getattr(device.device_type, 'name', 'Unknown'),
                    'image': image_url,
                    'price_formatted': price_formatted,
                    'stock_status': stock_status,
                    'url': detail_url,
                    'description': getattr(device, 'description', '')[:100] + '...' if getattr(device, 'description', '') else ''
                })
            except Exception as e:
                # Log the error for debugging
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error processing device {getattr(device, 'device_ref', 'unknown')}: {str(e)}")
                continue
        
        return results
    
    def _process_accessory_results(self, accessories):
        
        results = []
        
        for accessory in accessories:
            try:
                # Get first available image
                image_url = self._get_accessory_image(accessory)
                
                # Get price from color stocks with improved handling
                price = None
                if hasattr(accessory, 'color_stocks') and accessory.color_stocks.exists():
                    # Get the first color stock to determine price
                    first_color_stock = accessory.color_stocks.first()
                    if first_color_stock:
                        # Use the final_p_bdt property which calculates: price + profit_margin - discount
                        price = getattr(first_color_stock, 'final_p_bdt', None)
                        
                        # Fallback to base price if final_p_bdt is not available
                        if price is None:
                            base_price = getattr(first_color_stock, 'price', 0)
                            profit_margin = getattr(first_color_stock, 'profit_margin', 0)
                            discount = getattr(accessory, 'discount', 0)
                            try:
                                from decimal import Decimal
                                price = Decimal(str(base_price)) + Decimal(str(profit_margin)) - Decimal(str(discount))
                                price = max(price, Decimal('0'))  # Ensure price is not negative
                            except:
                                price = base_price
                
                # Get stock status
                stock_status = self._get_accessory_stock_status(accessory)
                
                # Generate URL safely
                try:
                    detail_url = reverse('accessory_detail', kwargs={'device_ref': accessory.device_ref})
                except:
                    detail_url = f"/accessory/{accessory.device_ref}/"
                
                # Handle price formatting more robustly
                price_str = 'N/A'
                price_formatted = 'Price on request'
                
                if price is not None:
                    try:
                        # Convert to float for formatting
                        price_float = float(price)
                        if price_float > 0:
                            price_str = str(price_float)
                            price_formatted = f"৳{price_float:,.0f}"
                    except (ValueError, TypeError):
                        pass
                
                results.append({
                    'id': accessory.device_ref,
                    'name': accessory.name,
                    'brand': getattr(accessory, 'brand', 'Unknown'),
                    'model': getattr(accessory, 'model', ''),
                    'type': 'accessory',
                    'category': getattr(accessory.device_type, 'name', 'Unknown'),
                    'image': image_url,
                    'price': price_str,
                    'price_formatted': price_formatted,
                    'stock_status': stock_status,
                    'url': detail_url,
                    'description': getattr(accessory, 'description', '')[:100] + '...' if getattr(accessory, 'description', '') else ''
                })
            except Exception as e:
                # Log the error for debugging
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error processing accessory {getattr(accessory, 'device_ref', 'unknown')}: {str(e)}")
                continue
        
        return results
    
    def _get_device_image(self, device):
        """
        Get the first available image URL for a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            str or None: Image URL or None if no image found
        """
        try:
            if hasattr(device, 'variants') and device.variants.exists():
                for variant in device.variants.all():
                    if hasattr(variant, 'color_stocks') and variant.color_stocks.exists():
                        color_stock = variant.color_stocks.first()
                        if color_stock and color_stock.image_url:
                            return color_stock.image_url.url if hasattr(color_stock.image_url, 'url') else str(color_stock.image_url)
        except Exception:
            pass
        return '/static/images/no-image.png'  # Default placeholder image
    
    def _get_accessory_image(self, accessory):
        """
        Get the first available image URL for an accessory.
        
        Args:
            accessory (Accessorise): Accessory instance
            
        Returns:
            str or None: Image URL or None if no image found
        """
        try:
            if hasattr(accessory, 'color_stocks') and accessory.color_stocks.exists():
                color_stock = accessory.color_stocks.first()
                if color_stock and color_stock.image_url:
                    return color_stock.image_url.url if hasattr(color_stock.image_url, 'url') else str(color_stock.image_url)
        except Exception:
            pass
        return '/static/images/no-image.png'  # Default placeholder image
    def _get_device_price(self, device):
        """
        Get the price from the first variant of a device with improved error handling.
        
        Args:
            device (Device): Device instance
            
        Returns:
            Decimal or None: Price or None if no variant found
        """
        try:
            # First, try to get variants using prefetch_related data
            variants = None
            if hasattr(device, 'variants'):
                if hasattr(device.variants, 'all'):
                    variants = device.variants.all()
                else:
                    # If variants is already a queryset/list
                    variants = device.variants
            
            # If no variants found through prefetch, try direct query
            if not variants or (hasattr(variants, 'exists') and not variants.exists()):
                from products.models import DeviceVariant
                variants = DeviceVariant.objects.filter(device=device)
            
            # Get the first variant
            variant = None
            if hasattr(variants, 'first'):
                variant = variants.first()
            elif variants and len(variants) > 0:
                variant = variants[0]
            
            if variant:
                # Try multiple price sources in order of preference
                price_sources = [
                    ('final_price_bdt', 'Final price with margin'),
                    ('price', 'Base price')
                ]
                
                for price_attr, description in price_sources:
                    try:
                        if hasattr(variant, price_attr):
                            price_value = getattr(variant, price_attr)
                            
                            # Handle both property and direct attribute access
                            if callable(price_value):
                                price_value = price_value()
                            
                            # Validate price value
                            if price_value is not None:
                                # Convert to Decimal for consistent handling
                                from decimal import Decimal, InvalidOperation
                                try:
                                    price_decimal = Decimal(str(price_value))
                                    if price_decimal > 0:
                                        return price_decimal
                                except (InvalidOperation, ValueError, TypeError):
                                    continue
                                    
                    except (AttributeError, TypeError, ValueError) as e:
                        import logging
                        logger = logging.getLogger(__name__)
                        logger.warning(f"Error accessing {price_attr} for variant {getattr(variant, 'id', 'unknown')}: {str(e)}")
                        continue
                
                # If we reach here, no valid price was found
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"No valid price found for any source in variant {getattr(variant, 'id', 'unknown')} of device {getattr(device, 'device_ref', 'unknown')}")
            else:
                # No variants found
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"No variants found for device {getattr(device, 'device_ref', 'unknown')}")
                
        except Exception as e:
            # Log any unexpected errors
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Unexpected error getting device price for {getattr(device, 'device_ref', 'unknown')}: {str(e)}")
        
        return None
    
    def _get_device_stock_status(self, device):
        """
        Get stock status for a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            str: Stock status
        """
        try:
            if hasattr(device, 'variants') and device.variants.exists():
                total_stock = 0
                for variant in device.variants.all():
                    if hasattr(variant, 'color_stocks'):
                        for color_stock in variant.color_stocks.all():
                            total_stock += getattr(color_stock, 'stock_quantity', 0)
                
                if total_stock > 10:
                    return 'in_stock'
                elif total_stock > 0:
                    return 'low_stock'
                else:
                    return 'out_of_stock'
        except Exception:
            pass
        return 'unknown'
    
    def _get_accessory_stock_status(self, accessory):
        """
        Get stock status for an accessory.
        
        Args:
            accessory (Accessorise): Accessory instance
            
        Returns:
            str: Stock status
        """
        try:
            if hasattr(accessory, 'color_stocks') and accessory.color_stocks.exists():
                total_stock = sum(
                    getattr(color_stock, 'stock', 0) 
                    for color_stock in accessory.color_stocks.all()
                )
                
                if total_stock > 10:
                    return 'in_stock'
                elif total_stock > 0:
                    return 'low_stock'
                else:
                    return 'out_of_stock'
        except Exception:
            pass
        return 'unknown'
    
    def _sort_results_by_relevance(self, results, query):
        """
        Sort search results by relevance to the query.
        
        Args:
            results (list): List of search results
            query (str): Search query
            
        Returns:
            list: Sorted results
        """
        query_lower = query.lower()
        
        def relevance_score(item):
            score = 0
            name_lower = item['name'].lower()
            brand_lower = item.get('brand', '').lower()
            model_lower = item.get('model', '').lower()
            
            # Exact match gets highest score
            if query_lower == name_lower:
                score += 100
            elif query_lower == brand_lower or query_lower == model_lower:
                score += 90
            
            # Starts with query gets high score
            if name_lower.startswith(query_lower):
                score += 80
            elif brand_lower.startswith(query_lower) or model_lower.startswith(query_lower):
                score += 70
            
            # Contains query gets medium score
            if query_lower in name_lower:
                score += 50
            elif query_lower in brand_lower or query_lower in model_lower:
                score += 40
            
            # Prefer devices over accessories
            if item['type'] == 'device':
                score += 10
            
            # Prefer in-stock items
            if item.get('stock_status') == 'in_stock':
                score += 5
            
            return score
        
        return sorted(results, key=relevance_score, reverse=True)

class SearchProductsView(View):
    """
    Handles product search for both Devices and Accessories.
    Supports case-insensitive searching across multiple fields.
    """

    def get(self, request, *args, **kwargs):
        # 1. Get and clean the query
        query = request.GET.get('q', '').strip()
        
        if len(query) < 2:
            return JsonResponse({'results': []})
        
        try:
            # 2. Fetch QuerySets
            devices = self._search_devices(query)
            accessories = self._search_accessories(query)
            
            # 3. Process into dictionaries
            results = []
            results.extend(self._process_device_results(devices))
            results.extend(self._process_accessory_results(accessories))
            
            # 4. Sort by relevance (Exact match > Start with > Contains)
            sorted_results = self._sort_results_by_relevance(results, query)
            
            return JsonResponse({
                'results': sorted_results,
                'total_count': len(sorted_results),
                'query': query
            })
            
        except Exception as e:
            logger.error(f"Search error: {str(e)}", exc_info=True)
            return JsonResponse({
                'results': [], 
                'error': 'Search temporarily unavailable'
            })

    def _search_devices(self, query):
        """Search logic for Device model."""
        # Split query for smarter brand + model matching
        words = query.split()
        first_word = words[0] if words else query
        remaining_words = ' '.join(words[1:]) if len(words) > 1 else query

        return Device.objects.filter(
            Q(available=True) & (
                Q(brand__icontains=query) |
                Q(model_name__icontains=query) |
                Q(device_type__name__icontains=query) |
                Q(tags__icontains=query) |
                # Complex match: e.g. "Apple iPhone" -> brand=Apple AND model=iPhone
                (Q(brand__icontains=first_word) & Q(model_name__icontains=remaining_words))
            )
        ).select_related('device_type').prefetch_related('variants__color_stocks').distinct()[:15]

    def _search_accessories(self, query):
        """Search logic for Accessorise model."""
        return Accessorise.objects.filter(
            Q(available=True) & (
                Q(name__icontains=query) |
                Q(model__icontains=query) |
                Q(brand__icontains=query) |
                Q(tags__icontains=query) |
                Q(device_type__name__icontains=query)
            )
        ).select_related('device_type').prefetch_related('color_stocks').distinct()[:15]

    def _process_device_results(self, devices):
        processed = []
        for device in devices:
            try:
                price = self._get_device_price(device)
                processed.append({
                    'id': device.device_ref,
                    'name': f"{device.brand or ''} {device.model_name or ''}".strip(),
                    'brand': device.brand or '',
                    'model': device.model_name or '',
                    'type': 'device',
                    'category': getattr(device.device_type, 'name', 'Unknown'),
                    'image': self._get_device_image(device),
                    'price_formatted': f"৳{float(price):,.0f}" if price else "Price on request",
                    'stock_status': self._get_device_stock_status(device),
                    'url': reverse('product_detail', kwargs={'device_ref': device.device_ref}),
                })
            except Exception as e:
                logger.warning(f"Error processing device {device.device_ref}: {e}")
        return processed

    def _process_accessory_results(self, accessories):
        processed = []
        for acc in accessories:
            try:
                # Price calculation logic
                price = None
                stock = acc.color_stocks.first()
                if stock:
                    price = getattr(stock, 'final_p_bdt', None) or getattr(stock, 'price', None)

                processed.append({
                    'id': acc.device_ref,
                    'name': acc.name or 'Unnamed Accessory',
                    'brand': acc.brand or '',
                    'model': acc.model or '',
                    'type': 'accessory',
                    'category': getattr(acc.device_type, 'name', 'Unknown'),
                    'image': self._get_accessory_image(acc),
                    'price_formatted': f"৳{float(price):,.0f}" if price else "Price on request",
                    'stock_status': self._get_accessory_stock_status(acc),
                    'url': reverse('accessory_detail', kwargs={'device_ref': acc.device_ref}),
                })
            except Exception as e:
                logger.warning(f"Error processing accessory {acc.device_ref}: {e}")
        return processed

    def _sort_results_by_relevance(self, results, query):
        """Sorts list based on string matching while handling None types safely."""
        q_low = query.lower()
        
        def get_score(item):
            score = 0
            # Safety: use 'or' to handle None fields
            name = (item.get('name') or '').lower()
            brand = (item.get('brand') or '').lower()
            model = (item.get('model') or '').lower()
            
            if q_low == name: score += 100
            elif q_low in name: score += 50
            
            if q_low == brand or q_low == model: score += 40
            if name.startswith(q_low): score += 20
            
            if item.get('type') == 'device': score += 10
            if item.get('stock_status') == 'in_stock': score += 5
            return score

        return sorted(results, key=get_score, reverse=True)

    # --- Helper methods (Simplified for brevity) ---

    def _get_device_price(self, device):
        variant = device.variants.first()
        if variant:
            return getattr(variant, 'final_price_bdt', None) or getattr(variant, 'price', None)
        return None

    def _get_device_image(self, device):
        try:
            if hasattr(device, 'variants') and device.variants.exists():
                for variant in device.variants.all():
                    if hasattr(variant, 'color_stocks') and variant.color_stocks.exists():
                        color_stock = variant.color_stocks.first()
                        if color_stock and color_stock.image_url:
                            return color_stock.image_url.url if hasattr(color_stock.image_url, 'url') else str(color_stock.image_url)
        except Exception:
            pass
        return 'https://placehold.co/300x300?text=No+Image' 

    def _get_accessory_image(self, acc):
        stock = acc.color_stocks.first()
        if stock and stock.image_url:
            return stock.image_url.url
        return "https://placehold.co/300x300?text=No+Image"

    def _get_device_stock_status(self, device):
        return 'in_stock' # Replace with your actual sum() logic

    def _get_accessory_stock_status(self, acc):
        return 'in_stock' # Replace with your actual sum() logic



class ProductDataRetrievalView(View):
    """
    Comprehensive view for retrieving product data from Device and Accessorise models.
    Demonstrates various data retrieval patterns and methods.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Handle GET request to retrieve and display product data.
        Supports various query parameters for filtering and data selection.
        """
        # Get query parameters
        data_type = request.GET.get('type', 'all')  # 'devices', 'accessories', 'all'
        include_variants = request.GET.get('variants', 'true').lower() == 'true'
        include_colors = request.GET.get('colors', 'true').lower() == 'true'
        include_features = request.GET.get('features', 'false').lower() == 'true'
        format_type = request.GET.get('format', 'json')  # 'json', 'html'
        limit = int(request.GET.get('limit', 50))
        
        # Initialize data containers
        data = {
            'devices': [],
            'accessories': [],
            'summary': {},
            'metadata': {
                'total_devices': 0,
                'total_accessories': 0,
                'available_devices': 0,
                'available_accessories': 0,
                'featured_count': 0
            }
        }
        
        # Retrieve device data
        if data_type in ['devices', 'all']:
            data['devices'] = self._get_device_data(
                include_variants=include_variants,
                include_colors=include_colors,
                include_features=include_features,
                limit=limit
            )
            data['metadata']['total_devices'] = Device.objects.count()
            data['metadata']['available_devices'] = Device.objects.filter(available=True).count()
        
        # Retrieve accessory data
        if data_type in ['accessories', 'all']:
            data['accessories'] = self._get_accessory_data(
                include_colors=include_colors,
                include_features=include_features,
                limit=limit
            )
            data['metadata']['total_accessories'] = Accessorise.objects.count()
            data['metadata']['available_accessories'] = Accessorise.objects.filter(available=True).count()
        
        # Calculate summary statistics
        data['summary'] = self._calculate_summary_statistics()
        data['metadata']['featured_count'] = self._get_featured_count()
        
        # Return response based on format
        if format_type == 'html':
            return render(request, 'product/product_data.html', {'data': data})
        else:
            return JsonResponse(data, cls=DecimalEncoder)
    
    def _get_device_data(self, include_variants=True, include_colors=True, include_features=False, limit=50):
        """
        Retrieve comprehensive device data with optional related information.
        
        Args:
            include_variants (bool): Include variant information
            include_colors (bool): Include color stock information
            include_features (bool): Include detailed features
            limit (int): Maximum number of devices to retrieve
            
        Returns:
            list: List of device data dictionaries
        """
        # Base queryset with optimized prefetching
        queryset = Device.objects.select_related('device_type')
        
        if include_variants:
            queryset = queryset.prefetch_related(
                Prefetch(
                    'variants',
                    queryset=DeviceVariant.objects.select_related('device').prefetch_related(
                        'color_stocks' if include_colors else Prefetch('color_stocks', queryset=ColorStock.objects.none())
                    )
                )
            )
        
        if include_features:
            queryset = queryset.prefetch_related(
                'body_info',
                'display_info',
                'platform_info'
            )
        
        devices = queryset[:limit]
        device_data = []
        
        for device in devices:
            device_info = {
                'device_ref': device.device_ref,
                'brand': device.brand,
                'model_name': device.model_name,
                'made_by': device.made_by,
                'available': device.available,
                'is_featured': device.is_featured,
                'device_type': {
                    'id': device.device_type.id,
                    'name': device.device_type.name
                },
                'profit_margin': float(device.profit_margin),
                'delivery_costs': {
                    'dhaka': float(device.delivery_in_dhaka),
                    'outside_dhaka': float(device.delivery_out_dhaka)
                },
                'description': device.description,
                'created_at': device.created_at.isoformat(),
                'updated_at': device.updated_at.isoformat()
            }
            
            # Add variant information
            if include_variants and hasattr(device, 'variants'):
                device_info['variants'] = self._get_device_variants(device, include_colors)
                device_info['price_range'] = self._calculate_device_price_range(device)
            
            # Add feature information
            if include_features:
                device_info['features'] = self._get_device_features(device)
            
            # Add stock information
            device_info['stock_info'] = self._get_device_stock_info(device)
            
            device_data.append(device_info)
        
        return device_data
    
    def _get_device_variants(self, device, include_colors=True):
        """
        Get variant information for a device.
        
        Args:
            device (Device): Device instance
            include_colors (bool): Include color stock information
            
        Returns:
            list: List of variant dictionaries
        """
        variants = []
        
        for variant in device.variants.all():
            variant_info = {
                'id': variant.id,
                'ram': variant.ram,
                'storage': variant.storage,
                'price': float(variant.price),
                'final_price_bdt': float(variant.final_price_bdt),
                'created_at': variant.created_at.isoformat()
            }
            
            if include_colors:
                variant_info['colors'] = []
                for color_stock in variant.color_stocks.all():
                    color_info = {
                        'id': color_stock.id,
                        'name': color_stock.name,
                        'stock': color_stock.stock,
                        'image_url': color_stock.image_url.url if color_stock.image_url else None,
                        'in_stock': color_stock.stock > 0
                    }
                    variant_info['colors'].append(color_info)
                
                variant_info['total_stock'] = sum(cs.stock for cs in variant.color_stocks.all())
            
            variants.append(variant_info)
        
        return variants
    
    def _get_device_features(self, device):
        """
        Get detailed feature information for a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            dict: Dictionary containing feature information
        """
        features = {}
        
        # Body information
        if hasattr(device, 'body_info'):
            body = device.body_info
            features['body'] = {
                'dimensions': body.dimensions,
                'weight': body.weight,
                'build': body.build,
                'sim_options': body.sim_options,
                'ip_rating': body.ip_rating,
                'drop_resistance': body.drop_resistance,
                'military_grade_cert': body.military_grade_cert,
                'disclaimer': body.disclaimer
            }
        
        # Display information
        if hasattr(device, 'display_info'):
            display = device.display_info
            features['display'] = {
                'type': display.display_type,
                'size': display.size,
                'screen_to_body_ratio': display.screen_to_body_ratio,
                'resolution': display.resolution,
                'aspect_ratio': display.aspect_ratio,
                'pixel_density': display.pixel_density,
                'refresh_rate': display.refresh_rate,
                'protection': display.protection
            }
        
        # Platform information
        if hasattr(device, 'platform_info'):
            platform = device.platform_info
            features['platform'] = {
                'os': platform.os,
                'chipset_v1': platform.chipset_version_1,
                'chipset_v2': platform.chipset_version_2,
                'cpu_v1': platform.cpu_version_1,
                'cpu_v2': platform.cpu_version_2,
                'gpu': platform.gpu
            }
        
        return features
    
    def _get_accessory_data(self, include_colors=True, include_features=False, limit=50):
        """
        Retrieve comprehensive accessory data.
        
        Args:
            include_colors (bool): Include color stock information
            include_features (bool): Include detailed features
            limit (int): Maximum number of accessories to retrieve
            
        Returns:
            list: List of accessory data dictionaries
        """
        # Base queryset with optimized prefetching
        queryset = Accessorise.objects.select_related('device_type')
        
        if include_colors:
            queryset = queryset.prefetch_related('color_stocks')
        
        if include_features:
            queryset = queryset.prefetch_related('features')
        
        accessories = queryset[:limit]
        accessory_data = []
        
        for accessory in accessories:
            accessory_info = {
                'device_ref': accessory.device_ref,
                'name': accessory.name,
                'model': accessory.model,
                'brand': accessory.brand,
                'is_featured': accessory.is_featured,
                'available': accessory.available,
                'device_type': {
                    'id': accessory.device_type.id,
                    'name': accessory.device_type.name
                },
                'price': float(accessory.price),
                'profit_margin': float(accessory.profit_margin),
                'final_price_bdt': float(accessory.final_price_bdt),
                'discount': float(accessory.discount),
                'delivery_costs': {
                    'dhaka': float(accessory.delivery_in_dhaka),
                    'outside_dhaka': float(accessory.delivery_out_dhaka)
                },
                'description': accessory.description,
                'created_at': accessory.created_at.isoformat(),
                'updated_at': accessory.updated_at.isoformat()
            }
            
            # Add color information
            if include_colors:
                accessory_info['colors'] = []
                total_stock = 0
                
                for color_stock in accessory.color_stocks.all():
                    color_info = {
                        'id': color_stock.id,
                        'name': color_stock.name,
                        'stock': color_stock.stock,
                        'image_url': color_stock.image_url.url if color_stock.image_url else None,
                        'in_stock': color_stock.stock > 0
                    }
                    accessory_info['colors'].append(color_info)
                    total_stock += color_stock.stock
                
                accessory_info['total_stock'] = total_stock
            
            # Add feature information
            if include_features and hasattr(accessory, 'features'):
                accessory_info['features'] = self._get_accessory_features(accessory)
            
            accessory_data.append(accessory_info)
        
        return accessory_data
    
    def _get_accessory_features(self, accessory):
        """
        Get detailed feature information for an accessory.
        
        Args:
            accessory (Accessorise): Accessory instance
            
        Returns:
            dict: Dictionary containing feature information
        """
        if not hasattr(accessory, 'features'):
            return {}
        
        features = accessory.features
        return {
            'brand': features.brand,
            'speaker': features.speaker,
            'model': features.model,
            'made_by': features.made_by,
            'weight': features.weight,
            'battery': features.battery,
            'charging_port': features.charging_port,
            'charging': features.Charging,
            'charging_time': features.charging_time,
            'working_time': features.working_time,
            'dimensions': features.dimensions,
            'display': features.display,
            'resolution': features.resolution,
            'os': features.os,
            'processor': features.processor,
            'memory': features.memory,
            'connectivity': features.connectivity,
            'sensors': features.sensors,
            'warranty': features.warranty,
            'other_info': features.other_info
        }
    
    def _calculate_device_price_range(self, device):
        """
        Calculate price range for a device based on its variants.
        
        Args:
            device (Device): Device instance
            
        Returns:
            dict: Price range information
        """
        if not device.variants.exists():
            return {'min_price': None, 'max_price': None, 'variant_count': 0}
        
        prices = [variant.final_price_bdt for variant in device.variants.all()]
        return {
            'min_price': float(min(prices)),
            'max_price': float(max(prices)),
            'variant_count': len(prices),
            'price_difference': float(max(prices) - min(prices)) if len(prices) > 1 else 0
        }
    
    def _get_device_stock_info(self, device):
        """
        Get stock information for a device.
        
        Args:
            device (Device): Device instance
            
        Returns:
            dict: Stock information
        """
        total_stock = 0
        variant_count = 0
        color_count = 0
        
        for variant in device.variants.all():
            variant_count += 1
            for color_stock in variant.color_stocks.all():
                total_stock += color_stock.stock
                color_count += 1
        
        return {
            'total_stock': total_stock,
            'variant_count': variant_count,
            'color_count': color_count,
            'in_stock': total_stock > 0
        }
    
    def _calculate_summary_statistics(self):
        """
        Calculate summary statistics for all products.
        
        Returns:
            dict: Summary statistics
        """
        from django.db.models import Avg, Count, Sum
        
        # Device statistics
        device_stats = Device.objects.aggregate(
            total_devices=Count('device_ref'),
            available_devices=Count('device_ref', filter=Q(available=True)),
            featured_devices=Count('device_ref', filter=Q(is_featured=True)),
            avg_profit_margin=Avg('profit_margin')
        )
        
        # Accessory statistics
        accessory_stats = Accessorise.objects.aggregate(
            total_accessories=Count('device_ref'),
            available_accessories=Count('device_ref', filter=Q(available=True)),
            featured_accessories=Count('device_ref', filter=Q(is_featured=True)),
            avg_price=Avg('price'),
            avg_profit_margin=Avg('profit_margin')
        )
        
        # Stock statistics
        device_stock = ColorStock.objects.aggregate(
            total_device_stock=Sum('stock')
        )
        
        accessory_stock = AccessoryColorStock.objects.aggregate(
            total_accessory_stock=Sum('stock')
        )
        
        # Category statistics
        category_stats = Category.objects.annotate(
            device_count=Count('devices', filter=Q(devices__available=True)),
            accessory_count=Count('accessorise_set', filter=Q(accessorise_set__available=True))
        ).values('id', 'name', 'device_count', 'accessory_count')
        
        return {
            'devices': device_stats,
            'accessories': accessory_stats,
            'stock': {
                'total_device_stock': device_stock['total_device_stock'] or 0,
                'total_accessory_stock': accessory_stock['total_accessory_stock'] or 0
            },
            'categories': list(category_stats)
        }
    
    def _get_featured_count(self):
        """
        Get count of featured products.
        
        Returns:
            dict: Featured product counts
        """
        return {
            'featured_devices': Device.objects.filter(is_featured=True, available=True).count(),
            'featured_accessories': Accessorise.objects.filter(is_featured=True, available=True).count()
        }


class DecimalEncoder(DjangoJSONEncoder):
    """
    Custom JSON encoder to handle Decimal fields.
    """
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)


class ProductAnalyticsView(View):
    """
    View for product analytics and reporting.
    """
    
    def get(self, request, *args, **kwargs):
        """
        Generate product analytics report.
        """
        analytics_data = {
            'inventory_analysis': self._get_inventory_analysis(),
            'price_analysis': self._get_price_analysis(),
            'brand_analysis': self._get_brand_analysis(),
            'category_analysis': self._get_category_analysis(),
            'stock_alerts': self._get_stock_alerts()
        }
        
        return JsonResponse(analytics_data, cls=DecimalEncoder)
    
    def _get_inventory_analysis(self):
        """Get inventory analysis data."""
        from django.db.models import Sum, Count, Avg
        
        # Device inventory
        device_inventory = Device.objects.aggregate(
            total_devices=Count('device_ref'),
            available_devices=Count('device_ref', filter=Q(available=True)),
            total_variants=Count('variants'),
            avg_variants_per_device=Avg('variants__id')
        )
        
        # Accessory inventory
        accessory_inventory = Accessorise.objects.aggregate(
            total_accessories=Count('device_ref'),
            available_accessories=Count('device_ref', filter=Q(available=True))
        )
        
        # Stock levels
        device_stock = ColorStock.objects.aggregate(
            total_stock=Sum('stock'),
            zero_stock_items=Count('id', filter=Q(stock=0)),
            low_stock_items=Count('id', filter=Q(stock__lte=5, stock__gt=0))
        )
        
        accessory_stock = AccessoryColorStock.objects.aggregate(
            total_stock=Sum('stock'),
            zero_stock_items=Count('id', filter=Q(stock=0)),
            low_stock_items=Count('id', filter=Q(stock__lte=5, stock__gt=0))
        )
        
        return {
            'devices': device_inventory,
            'accessories': accessory_inventory,
            'stock': {
                'devices': device_stock,
                'accessories': accessory_stock
            }
        }
    
    def _get_price_analysis(self):
        """Get price analysis data."""
        from django.db.models import Min, Max, Avg
        
        # Device price analysis
        device_prices = DeviceVariant.objects.aggregate(
            min_price=Min('price'),
            max_price=Max('price'),
            avg_price=Avg('price')
        )
        
        # Accessory price analysis
        accessory_prices = Accessorise.objects.aggregate(
            min_price=Min('price'),
            max_price=Max('price'),
            avg_price=Avg('price')
        )
        
        return {
            'devices': device_prices,
            'accessories': accessory_prices
        }
    
    def _get_brand_analysis(self):
        """Get brand analysis data."""
        from django.db.models import Count
        
        # Device brands
        device_brands = Device.objects.values('brand').annotate(
            count=Count('device_ref'),
            available_count=Count('device_ref', filter=Q(available=True))
        ).order_by('-count')
        
        # Accessory brands
        accessory_brands = Accessorise.objects.values('brand').annotate(
            count=Count('device_ref'),
            available_count=Count('device_ref', filter=Q(available=True))
        ).order_by('-count')
        
        return {
            'devices': list(device_brands),
            'accessories': list(accessory_brands)
        }
    
    def _get_category_analysis(self):
        """Get category analysis data."""
        from django.db.models import Count
        
        categories = Category.objects.annotate(
            device_count=Count('devices'),
            accessory_count=Count('accessorise_set'),
            available_device_count=Count('devices', filter=Q(devices__available=True)),
            available_accessory_count=Count('accessorise_set', filter=Q(accessorise_set__available=True))
        ).values(
            'id', 'name', 'device_count', 'accessory_count',
            'available_device_count', 'available_accessory_count'
        )
        
        return list(categories)
    
    def _get_stock_alerts(self):
        """Get stock alert data."""
        # Low stock devices
        low_stock_devices = ColorStock.objects.filter(
            stock__lte=5, stock__gt=0
        ).select_related('variant__device').values(
            'variant__device__device_ref',
            'variant__device__brand',
            'variant__device__model_name',
            'variant__ram',
            'variant__storage',
            'name',
            'stock'
        )
        
        # Out of stock devices
        out_of_stock_devices = ColorStock.objects.filter(
            stock=0
        ).select_related('variant__device').values(
            'variant__device__device_ref',
            'variant__device__brand',
            'variant__device__model_name',
            'variant__ram',
            'variant__storage',
            'name'
        )
        
        # Low stock accessories
        low_stock_accessories = AccessoryColorStock.objects.filter(
            stock__lte=5, stock__gt=0
        ).select_related('accessory').values(
            'accessory__device_ref',
            'accessory__name',
            'accessory__brand',
            'name',
            'stock'
        )
        
        # Out of stock accessories
        out_of_stock_accessories = AccessoryColorStock.objects.filter(
            stock=0
        ).select_related('accessory').values(
            'accessory__device_ref',
            'accessory__name',
            'accessory__brand',
            'name'
        )
        
        return {
            'low_stock': {
                'devices': list(low_stock_devices),
                'accessories': list(low_stock_accessories)
            },
            'out_of_stock': {
                'devices': list(out_of_stock_devices),
                'accessories': list(out_of_stock_accessories)
            }
        }


class AllProductsView(View):
    template_name = 'product/all_products.html'

    def get(self, request, *args, **kwargs):
        # Base querysets with prefetch for efficiency
        devices = Device.objects.filter(available=True).prefetch_related(
            Prefetch('variants', queryset=DeviceVariant.objects.prefetch_related('color_stocks'))
        )
        accessories = Accessorise.objects.filter(available=True).prefetch_related('color_stocks')

        # Parse filters from GET params
        search_query = request.GET.get('search', '').strip()
        brand_filter = request.GET.get('brand', '').strip()
        model_filter = request.GET.get('model', '').strip()
        category_filter = request.GET.get('category', '').strip()
        color_filter = request.GET.get('color', '').strip()
        min_price_str = request.GET.get('min_price', '').strip()
        max_price_str = request.GET.get('max_price', '').strip()

        # Apply search query filter (similar to SearchProductsView logic)
        if search_query:
            # Search devices
            devices = devices.filter(
                Q(model_name__icontains=search_query) |
                Q(brand__icontains=search_query) |
                Q(description__icontains=search_query)
            )
            
            # Search accessories
            accessories = accessories.filter(
                Q(name__icontains=search_query) |
                Q(model__icontains=search_query) |
                Q(brand__icontains=search_query) |
                Q(description__icontains=search_query)
            )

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

            # For devices: final price is variant.price + variant.profit_margin_variant
            device_subquery = DeviceVariant.objects.filter(
                device=OuterRef('pk'),
                price__gte=min_price - F('profit_margin_variant'),
                price__lte=max_price - F('profit_margin_variant')
            )
            devices = devices.filter(Exists(device_subquery))

            # For accessories: final price calculation from AccessoryColorStock
            # Final price = price + profit_margin - discount (from accessory)
            accessory_subquery = AccessoryColorStock.objects.annotate(
                final_price=F('price') - F('accessory__discount')
            ).filter(
                accessory=OuterRef('pk'),
                final_price__gte=min_price,
                final_price__lte=max_price
            )
            accessories = accessories.filter(Exists(accessory_subquery))

        # Build unified product list
        product_list = []

        for device in devices:
            variants = device.variants.all()
            if not variants:
                continue
            
            # Filter out None values before applying min() - FIX FOR TYPEERROR
            valid_prices = [v.final_price_bdt for v in variants if v.final_price_bdt is not None]
            if not valid_prices:
                continue  # Skip if no valid prices
            
            min_final_price = min(valid_prices)
            # colors = set(cs.name for v in variants for cs in v.color_stocks.all() if cs.stock > 0 and cs.name is not None)
            # total_stock = sum(cs.stock for v in variants for cs in v.color_stocks.all() if cs.stock is not None)
            # first_image = next((cs.image_url for v in variants for cs in v.color_stocks.all() if cs.image_url), None)
            
            colors = set()
            total_stock = 0
            first_image = None
            for v in variants:
                for cs in v.color_stocks.all():
                    if cs.stock:
                        total_stock += cs.stock
                        if cs.name:
                            colors.add(cs.name)

                    if not first_image and cs.image_url:
                        first_image = cs.image_url

            
            product_list.append({
                'type': 'device',
                'brand': device.brand or '',
                'name': device.model_name or '',
                'min_price': min_final_price,
                'colors': colors,
                'total_stock': total_stock, 
                'description': device.description or '',
                'is_featured': device.is_featured,
                'image_url': first_image.url if first_image and hasattr(first_image, 'url') else '',
                'detail_url': reverse('product_detail', args=[device.device_ref]),
                'created_at': device.created_at,
            })

        for acc in accessories:
            stocks = acc.color_stocks.all()
            if not stocks:
                continue
            
            # Filter out None values before applying min() - FIX FOR TYPEERROR
            valid_prices = [v.final_p_bdt for v in stocks if v.final_p_bdt is not None]
            if not valid_prices:
                continue  # Skip if no valid prices
            total_stock = sum(cs.stock or 0 for cs in stocks)
            min_final_price = min(valid_prices)
            colors = set(cs.name for cs in acc.color_stocks.all() if cs.stock > 0 and cs.name is not None)
            first_image = next((cs.image_url for cs in acc.color_stocks.all() if cs.image_url), None)
            product_list.append({
                'type': 'accessory',
                'brand': acc.brand or '',
                'name': acc.name or '',
                'min_price': min_final_price,
                'colors': colors,
                'total_stock': total_stock,
                'description': acc.description or '',
                'is_featured': acc.is_featured,
                'image_url': first_image.url if first_image and hasattr(first_image, 'url') else '',
                'detail_url': reverse('accessory_detail', args=[acc.device_ref]),
                'created_at': acc.created_at,
            })

        # Sort by created_at descending - with None handling
        # product_list.sort(key=lambda p: p['created_at'] or datetime.min, reverse=True)
        product_list.sort(
            key=lambda p: (
                -(p.get('total_stock') or 0),     # 库存多的在前
                -(p.get('created_at') or datetime.min).timestamp()
            ),
            reverse=False
        )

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

        # Brands: filter and distinct before union - with None filtering
        device_brands = Device.objects.filter(brand__isnull=False).values_list('brand', flat=True).distinct()
        accessory_brands = Accessorise.objects.filter(brand__isnull=False).values_list('brand', flat=True).distinct()
        brands_union = device_brands.union(accessory_brands)
        brands = sorted([brand for brand in brands_union if brand is not None])

        # Colors: same approach - with None filtering
        color_stock_names = ColorStock.objects.filter(name__isnull=False).values_list('name', flat=True).distinct()
        accessory_color_stock_names = AccessoryColorStock.objects.filter(name__isnull=False).values_list('name', flat=True).distinct()
        colors_union = color_stock_names.union(accessory_color_stock_names)
        colors = sorted([color for color in colors_union if color is not None])

        # Overall min/max for price slider - with None handling
        try:
            device_min = DeviceVariant.objects.annotate(
                final=F('price') + F('profit_margin_variant')
            ).aggregate(min_p=Min('final'))['min_p'] or Decimal('0')
            device_max = DeviceVariant.objects.annotate(
                final=F('price') + F('profit_margin_variant')
            ).aggregate(max_p=Max('final'))['max_p'] or Decimal('0')

            # Correctly calculate min/max for accessories from AccessoryColorStock
            # Note: AccessoryColorStock doesn't have profit_margin, only price
            # The discount comes from the related Accessorise model
            acc_stock_prices = AccessoryColorStock.objects.annotate(
                final_price=F('price') + F('profit_margin') - F('accessory__discount')
            )
            acc_min = acc_stock_prices.aggregate(min_p=Min('final_price'))['min_p'] or Decimal('0')
            acc_max = acc_stock_prices.aggregate(max_p=Max('final_price'))['max_p'] or Decimal('0')

            overall_min_price = min(device_min, acc_min) if device_min and acc_min else (device_min or acc_min or Decimal('0'))
            overall_max_price = max(device_max, acc_max) if device_max and acc_max else (device_max or acc_max or Decimal('999999'))
        except Exception:
            overall_min_price = Decimal('0')
            overall_max_price = Decimal('999999')

        context = {
            'products': products_page,
            'categories': categories,
            'brands': brands,
            'colors': colors,
            'overall_min_price': overall_min_price,
            'overall_max_price': overall_max_price,
            'selected_category': selected_category,
            'search_query': search_query,
            'current_filters': {
                'brand': brand_filter,
                'model': model_filter,
                'color': color_filter,
                'min_price': min_price_str,
                'max_price': max_price_str,
                'search': search_query,
            }
        }

        return render(request, self.template_name, context)
    
    
class AdminLogsView(LoginRequiredMixin, TemplateView):
    template_name = 'admin_logs.html'
    
    def dispatch(self, request, *args, **kwargs):
        # Ensure only staff/admin users can access
        if not request.user.is_staff:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Get log files
        log_files = self.get_log_files()
        selected_log = self.request.GET.get('log', 'django.log')
        log_content = self.read_log_file(selected_log)
        
        context.update({
            'title': 'System Logs',
            'user': self.request.user,
            'log_files': log_files,
            'selected_log': selected_log,
            'log_content': log_content,
            'page_name': 'admin_logs'
        })
        return context
    
    def get_log_files(self):
        """Get list of available log files"""
        log_files = []
        
        # Common log file locations
        log_paths = [
            os.path.join(settings.BASE_DIR, 'logs'),
            '/var/log',
            os.path.join(settings.BASE_DIR, 'django.log'),
        ]
        
        # Add some default log files
        default_logs = ['django.log', 'error.log', 'access.log', 'debug.log']
        
        for log_path in log_paths:
            if os.path.exists(log_path):
                if os.path.isdir(log_path):
                    try:
                        for file in os.listdir(log_path):
                            if file.endswith('.log'):
                                log_files.append(file)
                    except PermissionError:
                        continue
                elif os.path.isfile(log_path):
                    log_files.append(os.path.basename(log_path))
        
        # Add default logs if no logs found
        if not log_files:
            log_files = default_logs
            
        return list(set(log_files))  # Remove duplicates
    
    def read_log_file(self, filename, lines=2000):
        """Read last N lines from log file"""
        if not filename:
            return "No log file selected."

        # Security check - only allow .log files
        if not filename.endswith('.log'):
            return "Invalid log file format."

        # Possible log file locations
        possible_paths = [
            os.path.join(settings.BASE_DIR, 'logs', filename),
            os.path.join(settings.BASE_DIR, filename),
            os.path.join('/var/log', filename),
        ]

        for log_path in possible_paths:
            if os.path.exists(log_path) and os.path.isfile(log_path):
                try:
                    with open(log_path, 'r') as file:
                        lines_list = file.readlines()
                        if lines is None:
                            # If lines is None, return the entire file content
                            return lines_list
                        elif lines > 0:
                            # Return the specified number of lines from the end
                            return lines_list[-lines:]
                        else:
                            return ["Invalid number of lines specified."]
                except FileNotFoundError:
                    return ["Log file not found."]
                except Exception as e:
                    return [f"An error occurred while reading the log file: {str(e)}"]

        # If no log file found, return sample log data
        return self.get_sample_log_data()
    
    def get_sample_log_data(self):
        """Return sample log data when no actual log files are found"""
        sample_logs = []
        log_levels = ['INFO', 'WARNING', 'ERROR', 'DEBUG']
        messages = [
            'User login successful',
            'Database connection established',
            'Email sent successfully',
            'Cache cleared',
            'Session expired',
            'File upload completed',
            'API request processed',
            'Background task started',
            'System backup completed',
            'Security scan finished'
        ]
        
        for i in range(50):
            timestamp = datetime.now() - timedelta(minutes=random.randint(1, 1440))
            level = random.choice(log_levels)
            message = random.choice(messages)
            
            log_entry = f"[{timestamp.strftime('%Y-%m-%d %H:%M:%S')}] {level}: {message}\n"
            sample_logs.append(log_entry)
        
        return ''.join(reversed(sample_logs))  # Most recent first
    
class ContactUsView(TemplateView):
    """
    Class-based view for handling Contact Us page.
    Displays contact information and handles contact form submissions.
    """
    template_name = 'about/contact_us.html'
    
    def get_context_data(self, **kwargs):
        """
        Add context data for the contact us page.
        
        Returns:
            dict: Context data including contact information
        """
        context = super().get_context_data(**kwargs)
        
        # Add contact information
        context.update({
            'page_title': 'Contact Us',
            'company_name': 'Excel Tech',
            'welcome_message': "We're always here to help!",
            'description': 'For any inquiries, product details, or support, feel free to reach out to us through the following:',
            'contact_info': {
                'phones': [
                    '01715-894999',
                    '01303-039457'
                ],
                'email': 'theexceltechbd@gmail.com',
                'store_name': 'Excel Tech',
                'address': 'Shop No. 515 & 516, Level 5, Shyamoli Square, Dhaka',
                'business_hours': 'Saturday - Thursday: 9:00 AM - 8:00 PM',
                'friday_hours': 'Friday: 2:00 PM - 8:00 PM'
            },
            'social_media': {
                'facebook': 'https://facebook.com/exceltech',
                'instagram': 'https://instagram.com/exceltech',
                'youtube': 'https://youtube.com/exceltech'
            }
        })
        
        return context
    
    def post(self, request, *args, **kwargs):
        """
        Handle POST request for contact form submission.
        
        Args:
            request: HTTP request object
            
        Returns:
            JsonResponse or HttpResponse: Response based on request type
        """
        try:
            # Get form data
            name = request.POST.get('name', '').strip()
            email = request.POST.get('email', '').strip()
            phone = request.POST.get('phone', '').strip()
            subject = request.POST.get('subject', '').strip()
            message = request.POST.get('message', '').strip()
            
            # Basic validation
            errors = []
            if not name:
                errors.append('Name is required')
            if not email:
                errors.append('Email is required')
            if not message:
                errors.append('Message is required')
            
            # Email validation
            if email and '@' not in email:
                errors.append('Please enter a valid email address')
            
            if errors:
                if request.headers.get('Content-Type') == 'application/json':
                    return JsonResponse({
                        'success': False,
                        'errors': errors
                    }, status=400)
                else:
                    for error in errors:
                        messages.error(request, error)
                    return self.get(request, *args, **kwargs)
            
            # Process the contact form (you can add email sending logic here)
            contact_data = {
                'name': name,
                'email': email,
                'phone': phone,
                'subject': subject or 'General Inquiry',
                'message': message,
                'submitted_at': datetime.now(),
                'ip_address': self.get_client_ip(request)
            }
            
            # Here you can add logic to:
            # 1. Save to database
            # 2. Send email notification to theexceltechbd@gmail.com
            # 3. Log the contact request
            
            # For now, we'll just log it
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"Contact form submission from {name} ({email}): {message[:100]}...")
            
            # Success response
            success_message = 'Thank you for contacting Excel Tech! We will get back to you soon.'
            
            if request.headers.get('Content-Type') == 'application/json':
                return JsonResponse({
                    'success': True,
                    'message': success_message
                })
            else:
                messages.success(request, success_message)
                return redirect('contact_us')
                
        except Exception as e:
            # Log the error
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Contact form error: {str(e)}")
            
            error_message = 'Sorry, there was an error processing your request. Please try again later.'
            
            if request.headers.get('Content-Type') == 'application/json':
                return JsonResponse({
                    'success': False,
                    'message': error_message
                }, status=500)
            else:
                messages.error(request, error_message)
                return self.get(request, *args, **kwargs)
    
    def get_client_ip(self, request):
        """
        Get the client's IP address from the request.
        
        Args:
            request: HTTP request object
            
        Returns:
            str: Client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
class WarrantyPolicy(TemplateView):
    """View for displaying warranty policy page"""
    template_name = 'about/warranty_policy.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Warranty Policy'
        return context
    
class Privacy_Policy(TemplateView):
    """View for displaying warranty policy page"""
    template_name = 'about/Privacy_Policy.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Privacy Policy'
        return context
    
class Return_policy(TemplateView):
    """View for displaying warranty policy page"""
    template_name = 'about/Return_policy.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Return policy'
        return context

class Terms_of_Service(TemplateView):
    """View for displaying warranty policy page"""
    template_name = 'about/Terms_of_Service.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Terms of Service'
        return context
    
    
def custom_404_view(request, exception):
    # return render(request, '404.html', status=404)
    return redirect('home')
