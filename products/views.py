from django.shortcuts import get_object_or_404, redirect, render

from products.models import Cart, CartItem, Device, DeviceVariant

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


# this is the view for adding items to the cart
# def add_to_cart(request):
# def add_to_cart(request):
#     if request.method == 'POST':
#         variant_id = request.POST.get('variant_id')
#         quantity = int(request.POST.get('quantity', 1))

#         variant = DeviceVariant.objects.select_related('device', 'color').get(id=variant_id)
#         device = variant.device
#         color = variant.color

#         cart, _ = Cart.objects.get_or_create(user=request.user)

#         cart_item, created = CartItem.objects.get_or_create(
#             cart=cart,
#             product=device,
#             variant=variant,
#             color=color  # ✅ Save the color here too
#         )

#         cart_item.quantity = quantity if created else cart_item.quantity + quantity
#         cart_item.save()

#         return redirect('cart_view')