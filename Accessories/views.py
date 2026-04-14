from django.views.generic import View
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q, F, Min, Max, DecimalField
from django.db.models.functions import Coalesce
from django.urls import reverse
from decimal import Decimal, InvalidOperation
from .models import Accessorise, AccessoryColorStock,  AFeatures
from Core.models import Category
from typing import Optional
from django.templatetags.static import static

class AccessoryDetailView(View):
    template_name = 'accessory/accessory_detail.html'

    def get(self, request, device_ref: str, *args, **kwargs) -> render:
        # Retrieve the accessory or return 404
        if device_ref:
            device_ref = device_ref.lower()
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
        
        
        # Build dynamic OG image URL (absolute) and ALT
        first_image_field = None
        try:
            for cs in color_stocks:
                image_field = getattr(cs, 'image_url', None)
                if image_field:
                    first_image_field = image_field
                    break
        except Exception:
            first_image_field = None

        # Fetch URL if valid
        candidate_url = first_image_field.url if first_image_field and hasattr(first_image_field, 'url') else None

        if candidate_url:
            # Use as-is if already absolute; otherwise make absolute
            og_image_url = candidate_url if candidate_url.startswith('http') else request.build_absolute_uri(candidate_url)
        else:
            # Fallback to a public static image on your domain
            og_image_url = request.build_absolute_uri(static('images/og.jpg'))

        # Generate alt text dynamically
        og_image_alt = (f"{(accessory.brand or '').strip()} {(accessory.name or '').strip()} {(default_color or '').strip()}").strip() or "Excel Tech Accessory"
    

        # Prepare context for the template
        context = {
            'accessory': accessory,
            'default_color': default_color,
            'color_stocks': color_stocks,  # All color stocks for color selection
            'features': features,  # Detailed features
            'category': accessory.device_type,  # Explicitly pass category
            'og_image_url': og_image_url,  # Dynamic OG/Twitter image
            'og_image_alt': og_image_alt,  # Alt text for accessibility

            # ==================== WHATSAPP CONTEXT ====================
            'product_name': f"{accessory.name or ''}".strip(),
            'product_type': accessory.device_type.name if accessory.device_type else 'Accessory',
            # ===========================================================
        }
        
        return render(request, self.template_name, context)
    
    
class AllAccessoriesView(View):
    template_name = 'accessory/all_accessories.html'

    def get(self, request, *args, **kwargs):
        # Base queryset with prefetch for efficiency
        accessories = Accessorise.objects.filter(available=True).prefetch_related('color_stocks')

        # Parse filters from GET params
        brand_filter = request.GET.get('brand', '').strip()
        model_filter = request.GET.get('model', '').strip()
        category_filter = request.GET.get('category', '').strip()
        color_filter = request.GET.get('color', '').strip()
        min_price_str = request.GET.get('min_price', '').strip()
        max_price_str = request.GET.get('max_price', '').strip()

        # Apply category filter
        selected_category = None
        if category_filter:
            try:
                selected_category = int(category_filter)
                accessories = accessories.filter(device_type_id=selected_category)
            except (ValueError, TypeError):
                pass  # Invalid or empty input

        # Apply brand filter
        if brand_filter:
            accessories = accessories.filter(brand__icontains=brand_filter)

        # Apply model filter
        if model_filter:
            accessories = accessories.filter(Q(model__icontains=model_filter) | Q(name__icontains=model_filter))

        # Apply color filter
        if color_filter:
            accessories = accessories.filter(
                color_stocks__name__icontains=color_filter,
                color_stocks__stock__gt=0
            ).distinct()

        # Price range filter
        min_price = Decimal('0')
        max_price = Decimal('999999999')

        if min_price_str or max_price_str:
            try:
                if min_price_str:
                    min_price = Decimal(min_price_str)
                if max_price_str:
                    max_price = Decimal(max_price_str)
            except (ValueError, InvalidOperation):
                min_price = Decimal('0')
                max_price = Decimal('999999999')

            # For accessories: final price is price + profit_margin
            accessories = accessories.annotate(
                final_price=Coalesce(
                    F('price') + F('profit_margin'),
                    Decimal('0'),
                    output_field=DecimalField()
                )
            ).filter(
                final_price__gte=min_price,
                final_price__lte=max_price
            )

        # Build accessory list
        accessory_list = []

        for acc in accessories:
            colors = set(cs.name for cs in acc.color_stocks.all() if cs.stock > 0)
            first_image = next((cs.image_url for cs in acc.color_stocks.all() if cs.image_url), None)
            accessory_list.append({
                'type': 'accessory',
                'brand': acc.brand,
                'name': acc.name,
                'min_price': acc.final_price_bdt,
                'colors': colors,
                'description': acc.description,
                'is_featured': acc.is_featured,
                'image_url': first_image.url if first_image and hasattr(first_image, 'url') else '',
                'detail_url': reverse('accessory_detail', args=[acc.device_ref]),
                'created_at': acc.created_at,
                'device_type': acc.device_type.name if acc.device_type else 'Unknown',
            })

        # Sort by created_at descending
        accessory_list.sort(key=lambda p: p['created_at'], reverse=True)

        # Pagination (example: 20 per page)
        page = request.GET.get('page', 1)
        paginator = Paginator(accessory_list, 20)
        try:
            accessories_page = paginator.page(page)
        except PageNotAnInteger:
            accessories_page = paginator.page(1)
        except EmptyPage:
            accessories_page = paginator.page(paginator.num_pages)

        # Prepare filter options
        categories = Category.objects.all()

        # Brands: get distinct brands from accessories
        accessory_brands = Accessorise.objects.filter(brand__isnull=False).values_list('brand', flat=True).distinct()
        brands = sorted(list(accessory_brands))

        # Colors: get distinct colors from accessory color stocks
        accessory_color_stock_names = AccessoryColorStock.objects.values_list('name', flat=True).distinct()
        colors = sorted(list(accessory_color_stock_names))

        # Overall min/max for price slider
        acc_min = Accessorise.objects.annotate(
            final=F('price') + F('profit_margin')
        ).aggregate(min_p=Min('final'))['min_p'] or Decimal('0')
        acc_max = Accessorise.objects.annotate(
            final=F('price') + F('profit_margin')
        ).aggregate(max_p=Max('final'))['max_p'] or Decimal('0')
        overall_min_price = acc_min
        overall_max_price = acc_max

        context = {
            'products': accessories_page,  # Keep same name for template compatibility
            'categories': categories,
            'brands': brands,
            'colors': colors,
            'overall_min_price': overall_min_price,
            'overall_max_price': overall_max_price,
            'selected_category': selected_category,
            'current_filters': {
                'brand': brand_filter,
                'model': model_filter,
                'color': color_filter,
                'min_price': min_price_str,
                'max_price': max_price_str,
            }
        }

        return render(request, self.template_name, context)