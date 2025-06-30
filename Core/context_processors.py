from products.models import Cart

def cart_count(request):
    if request.user.is_authenticated:
        try:
            cart = Cart.objects.get(user=request.user)
            cart_count = sum(item.quantity for item in cart.items.all())
        except Cart.DoesNotExist:
            cart_count = 0
    else:
        cart_count = 0  # Or implement session-based cart logic
    return {'cart_count': cart_count}