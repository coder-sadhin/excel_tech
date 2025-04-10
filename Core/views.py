from django.shortcuts import get_object_or_404, render
# Create your views here.
from django.views.generic.detail import DetailView
from django.views.generic import TemplateView
from products.models import Category, Device, Device_Brand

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
        context['devices'] = Device.objects.filter(available=True).select_related('brand').prefetch_related('variants', 'images')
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

    def get_queryset(self):
        return Device.objects.select_related(
            'brand', 'device_type', 'description', 'platform_info',
            'display_info', 'network_info', 'body_info', 'expert_rating'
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


# class ProductDetailView(DetailView):
#     model = Device
#     template_name = 'product/details_page.html'
#     context_object_name = 'device'
#     slug_field = 'device_ref'
#     slug_url_kwarg = 'device_ref'

#     def get_queryset(self):
#         return Device.objects.select_related(
#             'brand', 'device_type', 'description', 'platform_info',
#             'display_info', 'network_info', 'body_info', 'expert_rating'
#         ).prefetch_related(
#             'variants', 'colors', 'images', 'main_camera_info', 'selfie_camera_info',
#             'sound_info', 'connectivity_info', 'features_info', 'batteries'
#         )