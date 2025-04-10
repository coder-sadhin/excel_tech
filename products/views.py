from django.shortcuts import get_object_or_404, render

from products.models import Device

# Create your views here.
# def homepage(request):
#     categories = Device.objects.all().values_list('device_type__name', flat=True).distinct()
#     brands = Device.objects.all().values_list('brand__name', flat=True).distinct()
#     devices = Device.objects.filter(available=True).select_related('brand', 'description')
#     context= {
#         'categories': categories,
#         'brands': brands,
#         'devices': devices,
#     }
#     return render(request, 'home.html', context)


# views.py (continued)
# def product_detail(request, device_ref):
#     device = get_object_or_404(Device.objects.select_related(
#         'brand', 'device_type', 'description', 'platform_info',
#         'display_info', 'network_info', 'body_info', 'expert_rating'
#     ).prefetch_related(
#         'variants', 'colors', 'images', 'main_camera_info', 'selfie_camera_info',
#         'sound_info', 'connectivity_info', 'features_info', 'batteries'
#     ), device_ref=device_ref)

#     return render(request, 'products/product_detail.html', {'device': device})
