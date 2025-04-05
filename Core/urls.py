from django.urls import path
from .views import HomeView, OfferingView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('offers/', OfferingView.as_view(), name='offers'),
    # Add other URL patterns as needed
]