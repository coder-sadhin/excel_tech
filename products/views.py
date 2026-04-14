from django.forms import ValidationError
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView, View
from Accessories.models import Accessorise
from Core.models import Brand, Category
from .models import Device, Features, MainCamera, SelfieCamera, Sound, Connectivity
from django.contrib import messages
from itertools import chain
from operator import attrgetter
from django.http import HttpResponseRedirect
from django.urls import reverse
from decimal import Decimal
from django.db.models import Prefetch
from django.contrib.contenttypes.models import ContentType
from typing import Optional
from django.db.models import Q
import functools
import operator

# Additional imports for logging system
import logging
import time
from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from django.templatetags.static import static  # added for building static fallback URLs
# Initialize loggers
logger = logging.getLogger('products')
performance_logger = logging.getLogger('performance')
security_logger = logging.getLogger('security')


# this is the view for the product detail page
class ProductDetailView(DetailView):
    model = Device
    template_name = 'product/details_page.html'
    context_object_name = 'device'
    slug_field = 'device_ref'
    slug_url_kwarg = 'device_ref'

    def get_queryset(self):
        """Override get_queryset with proper error handling and logging"""
        start_time = time.time()
        
        try:
            queryset = Device.objects.select_related(
                'device_type', 'platform_info', 'display_info', 'body_info'
            ).prefetch_related(
                'variants', 'main_camera_info', 'selfie_camera_info',
                'sound_info', 'connectivity_info', 'features_info', 'batteries',
                'variants__color_stocks'
            )
            
            query_time = time.time() - start_time
            performance_logger.info(f"Device queryset built in {query_time:.4f}s")
            logger.debug("Device queryset prepared with optimized relations")
            
            return queryset
            
        except Exception as e:
            logger.error(f"Error building queryset: {str(e)}", exc_info=True)
            # Return basic queryset as fallback
            return Device.objects.all()

    def get_context_data(self, **kwargs):
        start_time = time.time()
        device_ref = self.kwargs.get('device_ref')
        if device_ref:
            device_ref = device_ref.lower()
        logger.info("Entering ProductDetailView for device_ref: %s", device_ref)
        
        try:
            context = super().get_context_data(**kwargs)
            device = self.get_object()
            logger.debug("Fetched Device object: %s", device)

            # Add variants to context with error handling
            try:
                variants = device.variants.all().order_by('price')
                context['variants'] = variants
                logger.debug("Device variants fetched: %d", variants.count())
            except Exception as e:
                logger.warning(f"Error fetching variants for device {device.device_ref}: {str(e)}")
                context['variants'] = []

            # Set default color from the first variant's color_stocks
            default_color: Optional[str] = 'Unknown'
            try:
                if context['variants']:
                    first_variant = context['variants'].first()
                    if first_variant and hasattr(first_variant, 'color_stocks'):
                        color_stock = first_variant.color_stocks.first()
                        if color_stock and hasattr(color_stock, 'name') and color_stock.name:
                            default_color = color_stock.name
            except Exception as e:
                logger.warning(f"Error setting default color for device {device.device_ref}: {str(e)}")
                
            context['default_color'] = default_color
            logger.debug("Default color set: %s", default_color)
            
            # Compute dynamic OG image URL (absolute) from variant color stock image, with safe fallback
            try:
                # Initialize og_image_url as None
                og_image_url: Optional[str] = None

                # Prefer the first variant's first color stock that has an image
                try:
                    for v in context.get('variants', []):
                        # Avoid extra queries if prefetch wasn't available
                        for cs in v.color_stocks.all():
                            image_field = getattr(cs, 'image_url', None)
                            if image_field:
                                try:
                                    candidate_url = image_field.url
                                    if candidate_url:
                                        # Build absolute URL for og_image_url
                                        og_image_url = self.request.build_absolute_uri(candidate_url)
                                        break
                                except Exception:
                                    # Image field exists but invalid; continue to next
                                    continue
                        if og_image_url:
                            break
                except Exception as e:
                    logger.debug("Variant image scanning error: %s", str(e))

                # Fallback to the device's main image if available
                if not og_image_url:
                    try:
                        main_image = getattr(device, 'image', None)
                        if main_image and hasattr(main_image, 'url'):
                            # Use device's main image as fallback for OG image URL
                            og_image_url = self.request.build_absolute_uri(main_image.url)
                    except Exception:
                        og_image_url = None

                # Final fallback to a static banner if no product image was found
                if not og_image_url:
                    # If no image is found, use a default static image
                    og_image_url = self.request.build_absolute_uri(static('images/og.jpg'))

                # Ensure HTTPS if the current request is secure
                try:
                    if og_image_url and self.request.is_secure() and og_image_url.startswith("http://"):
                        # Force HTTPS if the current request is over HTTPS
                        og_image_url = "https://" + og_image_url[len("http://"):]
                except Exception:
                    pass

                # Pass the final og_image_url and twitter_image_url to the context
                context['og_image_url'] = og_image_url
                context['twitter_image_url'] = og_image_url

                # Provide alt text for the OG image (brand + model)
                try:
                    context['og_image_alt'] = f"{device.brand} {device.model_name}"
                except Exception:
                    context['og_image_alt'] = "Excel Tech"

                # Debugging output to ensure og_image_url is set correctly
                logger.debug("OG image URL set: %s", og_image_url)

            except Exception as e:
                # Handle any errors and log them
                logger.warning("Error building og_image_url for device %s: %s", device.device_ref, str(e))
            
            # # Create search term: brand + model
            search_term = f"{device.brand} {device.model_name}"

            # # Look for accessories where model text contains brand+model
            # # accessories = Accessorise.objects.filter(model__icontains=search_term).prefetch_related("color_stocks")   # prefetch related stocks
            # accessories = Accessorise.objects.filter(
            #         Q(model__icontains=search_term) | Q(name__icontains=search_term)
            #     ).prefetch_related("color_stocks").distinct()

            raw_tags = device.tags
            if raw_tags:
                tag_list = [t.strip() for t in raw_tags.split(',') if t.strip()]
                query_list = []
                for tag in tag_list:
                    query_list.append(
                        Q(name__icontains=tag) | 
                        Q(model__icontains=tag) | 
                        Q(tags__icontains=tag)
                    )

                final_query = functools.reduce(operator.or_, query_list)
                accessories = Accessorise.objects.filter(final_query).prefetch_related("color_stocks").distinct()
            else:
                accessories = Accessorise.objects.filter(
                    Q(model__icontains=search_term) | Q(name__icontains=search_term)
                ).prefetch_related("color_stocks").distinct()

            context['related_accessories'] = accessories

            # One-to-one relationships with proper error handling
            try:
                context['main_cameras'] = device.main_camera_info
            except (MainCamera.DoesNotExist, AttributeError):
                context['main_cameras'] = None
                logger.warning("MainCamera info not found for device %s", device.device_ref)

            try:
                context['selfie_cameras'] = device.selfie_camera_info
            except (SelfieCamera.DoesNotExist, AttributeError):
                context['selfie_cameras'] = None
                logger.warning("SelfieCamera info not found for device %s", device.device_ref)

            try:
                context['sound_info'] = device.sound_info
            except (Sound.DoesNotExist, AttributeError):
                context['sound_info'] = None
                logger.warning("Sound info not found for device %s", device.device_ref)

            try:
                context['connectivity_info'] = device.connectivity_info
            except (Connectivity.DoesNotExist, AttributeError):
                context['connectivity_info'] = None
                logger.warning("Connectivity info not found for device %s", device.device_ref)

            try:
                context['features_info'] = device.features_info
            except (Features.DoesNotExist, AttributeError):
                context['features_info'] = None
                logger.warning("Features info not found for device %s", device.device_ref)
                
            # Fix batteries handling
            try:
                if hasattr(device, 'batteries') and device.batteries:
                    context['batteries'] = [device.batteries]
                else:
                    context['batteries'] = []
            except Exception as e:
                logger.warning(f"Error handling batteries for device {device.device_ref}: {str(e)}")
                context['batteries'] = []
            
            # Welcome message
            try:
                if self.request.user.is_authenticated:
                    first_name = getattr(self.request.user, 'first_name', '') or self.request.user.username
                    email = getattr(self.request.user, 'email', '')
                    context['welcome_message'] = f"Welcome, {first_name} ({email})!"
                    security_logger.info("Authenticated user: %s (%s)", self.request.user.username, email)
                else:
                    context['welcome_message'] = "Welcome to our site! Please log in or register."
                    security_logger.info("Anonymous user visited device detail page.")
            except Exception as e:
                logger.warning(f"Error creating welcome message: {str(e)}")
                context['welcome_message'] = "Welcome to our site!"

            # Extra context
            context['site_title'] = "Mobile Device Shop"

            # Related products with error handling
            try:
                context['related_devices'] = Device.objects.filter(
                    brand=device.brand
                ).exclude(device_ref=device.device_ref)[:4]
                logger.debug("Related devices fetched: %d", context['related_devices'].count())
            except Exception as e:
                logger.warning(f"Error fetching related devices: {str(e)}")
                context['related_devices'] = []

            context['product_name'] = f"{device.brand} {device.model_name}".strip()
            # Get device_type safely
            if hasattr(device, 'device_type') and device.device_type:
                context['product_type'] = device.device_type.name  # This is what you want
            else:
                context['product_type'] = "Device"
            
            # Performance log (fixed indentation)
            duration = time.time() - start_time
            performance_logger.info("ProductDetailView rendered in %.2f seconds", duration)

            logger.info("Exiting ProductDetailView for device_ref: %s", device.device_ref)
            
            return context
            
        except Exception as e:
            # Log the error and return minimal context
            logger.error(f"Critical error in get_context_data for device_ref {device_ref}: {str(e)}", exc_info=True)
            
            # Return minimal safe context
            try:
                context = super().get_context_data(**kwargs)
                context.update({
                    'variants': [],
                    'default_color': 'Unknown',
                    'main_cameras': None,
                    'selfie_cameras': None,
                    'sound_info': None,
                    'connectivity_info': None,
                    'features_info': None,
                    'batteries': [],
                    'welcome_message': "Welcome to our site!",
                    'site_title': "Mobile Device Shop",
                    'related_devices': [],
                    'og_image_url': self.request.build_absolute_uri(static('images/og.jpg')),
                    'twitter_image_url': self.request.build_absolute_uri(static('images/og.jpg')),
                    'og_image_alt': "Excel Tech",
                })
                return context
            except Exception as critical_error:
                logger.critical(f"Critical error creating minimal context: {str(critical_error)}", exc_info=True)
                raise

    def get(self, request, *args, **kwargs):
        """Override get method to add comprehensive logging and error handling"""
        start_time = time.time()
        device_ref = kwargs.get('device_ref')
        if device_ref:
            device_ref = device_ref.lower()
        
        # Log request details
        user_info = request.user.username if request.user.is_authenticated else 'Anonymous'
        ip_address = self._get_client_ip(request)
        user_agent = request.META.get('HTTP_USER_AGENT', 'Unknown')
        
        logger.info(f"Product detail page accessed - Device: {device_ref}, User: {user_info}, IP: {ip_address}")
        
        # Security logging
        security_logger.info(f"Page access - Device: {device_ref}, User: {user_info}, IP: {ip_address}")
        
        try:
            response = super().get(request, *args, **kwargs)
            
            # Log successful response
            total_time = time.time() - start_time
            performance_logger.info(f"Product detail page served successfully in {total_time:.4f}s - Device: {device_ref}")
            
            return response
            
        except Http404:
            logger.warning(f"Product not found (404) - Device: {device_ref}, User: {user_info}")
            raise
            
        except Exception as e:
            total_time = time.time() - start_time
            logger.error(f"Error serving product detail page - Device: {device_ref}, Error: {str(e)}, Time: {total_time:.4f}s", exc_info=True)
            raise

    def _get_client_ip(self, request):
        """Get client IP address from request"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR', 'Unknown')
        return ip