from django.shortcuts import render
# Create your views here.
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
        context['devices'] = Device.objects.filter(available=True).select_related('brand').prefetch_related('variants','images'),
        context['discount_message'] = "Up to 30% off on select devices!"


        return context
    
    
class OfferingView(TemplateView):
    template_name = 'offers.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context
    
    