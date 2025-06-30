from django.urls import path
from .views import AccessoriseDetailView, ApplyCouponView, HomeView, OfferingView, ProductDetailView , CartView, AddToCartView, UpdateCartView, RemoveFromCartView, ClearCartView

urlpatterns = [
    # Add other URL patterns as needed
    path('', HomeView.as_view(), name='home'),
    path('offers/', OfferingView.as_view(), name='offers'),

    # this is the all urls form products app
    path('device/<str:device_ref>/', ProductDetailView.as_view(), name='product_detail'),
    path('accessory/<slug:device_ref>/', AccessoriseDetailView.as_view(), name='accessory_detail'),
    
    
    
    # Cart URLs
    path('cart/', CartView.as_view(), name='cart'),
    path('cart/add/', AddToCartView.as_view(), name='add_to_cart'),
    path('apply-coupon/', ApplyCouponView.as_view(), name='apply_coupon'),
    path('cart/update/', UpdateCartView.as_view(), name='update_cart'),
    path('cart/remove/', RemoveFromCartView.as_view(), name='remove_from_cart'),
    path('cart/clear/', ClearCartView.as_view(), name='clear_cart'),
]