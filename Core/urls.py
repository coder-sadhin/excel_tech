from django.urls import path
from .views import HomeView, OfferingView, ProductDetailView

urlpatterns = [
    # Add other URL patterns as needed
    path('', HomeView.as_view(), name='home'),
    path('offers/', OfferingView.as_view(), name='offers'),

    # this is the all urls form products app
    path('device/<str:device_ref>/', ProductDetailView.as_view(), name='product_detail'),
]