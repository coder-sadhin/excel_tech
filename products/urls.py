from django.urls import path

from products.views import homepage, product_detail

urlpatterns = [
    path('',homepage,name="home_page"),
    path('device/<str:device_ref>/', product_detail, name='product_detail'),
]