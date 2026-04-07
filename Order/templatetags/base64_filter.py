from django import template
import base64

register = template.Library()

@register.filter(name='base64')
def base64_encode(value):
    """Convert bytes to base64 string for embedding images"""
    if isinstance(value, bytes):
        return base64.b64encode(value).decode('utf-8')
    return value