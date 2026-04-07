from django.urls import path
from django.views.generic import TemplateView
from Accessories.views import AccessoryDetailView, AllAccessoriesView
from Cart.views import AddToCartView, ApplyCouponView, CartView, ClearCartView, RemoveFromCartView, UpdateCartView
from Order.views import CheckoutView, CustomerOrdersView, OrderView, download_invoice_pdf
from products.views import ProductDetailView
from .views import  HomeView, OfferingView, SearchProductsView, AllProductsView, AdminLogsView, ContactUsView, WarrantyPolicy, Privacy_Policy,Return_policy,Terms_of_Service

urlpatterns = [
    # Add other URL patterns as needed
    path('', HomeView.as_view(), name='home'),
    path('offers/', OfferingView.as_view(), name='offers'),
    path('search/', SearchProductsView.as_view(), name='search_products'),

    path('all-products/', AllProductsView.as_view(), name='all_products'),
    path('all-accessories/', AllAccessoriesView.as_view(), name='all_accessories'),
  


    # this is the all urls form products app
    path('device/<str:device_ref>/', ProductDetailView.as_view(), name='product_detail'),
    path('accessory/<slug:device_ref>/', AccessoryDetailView.as_view(), name='accessory_detail'),
    
    
    
    
    # Cart URLs
    path('cart/', CartView.as_view(), name='cart'),
    path('update-delivery-option/', CartView.as_view(), name='update_delivery_option'),
    path('cart/add/', AddToCartView.as_view(), name='add_to_cart'),
    path('apply-coupon/', ApplyCouponView.as_view(), name='apply_coupon'),
    path('cart/update/', UpdateCartView.as_view(), name='update_cart'),
    path('cart/remove/', RemoveFromCartView.as_view(), name='remove_from_cart'),
    path('cart/clear/', ClearCartView.as_view(), name='clear_cart'),

    path('checkout/', CheckoutView.as_view(), name='checkout'),
    path('order-confirmation/<str:order_ref>/', TemplateView.as_view(template_name='order/confirmation.html'), name='order_confirmation'),
    path('orders/', CustomerOrdersView.as_view(), name='customer_orders'),
    path('order/<str:order_ref>/', OrderView.as_view(), name='order_detail'),
    path('invoice/download/<str:order_ref>/', download_invoice_pdf, name='download_invoice'),
    
    
     # Admin URLs
    path('system/logs/', AdminLogsView.as_view(), name='admin_logs'),
    
    # Contact Us URL
    path('contact-us/', ContactUsView.as_view(), name='contact_us'),
    path('warranty-policy/', WarrantyPolicy.as_view(), name='warranty_policy'),
    path('privacy-policy/', Privacy_Policy.as_view(), name='privacy_policy'),
    path('return-policy/', Return_policy.as_view(), name='return_policy'),
    path('terms-of-service/', Terms_of_Service.as_view(), name='terms_of_service'),
    
    
    
    
]