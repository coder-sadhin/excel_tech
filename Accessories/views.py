from django.shortcuts import get_object_or_404, render
from django.views import View

from Accessories.models import Accessorise

# Create your views here.
class AccessoryDetailView(View):
    template_name = 'accessory/accessory_detail.html'

    def get(self, request, device_ref, *args, **kwargs):
        accessory = get_object_or_404(Accessorise, device_ref=device_ref)
        default_color = accessory.colors.first().name if accessory.colors.exists() else 'white'
        context = {
            'accessory': accessory,
            'default_color': default_color,
        }
        print(f"AccessoryDetailView: device_ref={device_ref}, user={request.user.username if request.user.is_authenticated else 'anonymous'}")
        return render(request, self.template_name, context)