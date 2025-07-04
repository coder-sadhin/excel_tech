from django.views.generic import View
from django.shortcuts import render, get_object_or_404
from .models import Accessorise
from typing import Optional


class AccessoryDetailView(View):
    template_name = 'accessory/accessory_detail.html'

    def get(self, request, device_ref: str, *args, **kwargs) -> render:
        # Retrieve the accessory or return 404
        accessory = get_object_or_404(Accessorise, device_ref=device_ref)
        
        # Safely get the default color name or fallback to 'Unknown'
        default_color: Optional[str] = 'Unknown'
        color_stocks = accessory.color_stocks.all()
        try:
            first_color_stock = color_stocks.first()
            if first_color_stock and first_color_stock.name:
                default_color = first_color_stock.name
        except AttributeError:
            pass

        # Safely get features, default to None if not available
        features = None
        try:
            features = accessory.features
        except Accessorise.features.RelatedObjectDoesNotExist:
            pass

        # Prepare context for the template
        context = {
            'accessory': accessory,
            'default_color': default_color,
            'color_stocks': color_stocks,  # All color stocks for color selection
            'features': features,  # Detailed features
            'category': accessory.device_type,  # Explicitly pass category
        }
        
        return render(request, self.template_name, context)