from django import template

register = template.Library()

@register.filter
def split(value, delimiter=','):
    """
    Split a string by delimiter and return a list.
    Usage: {{ "apple,banana,orange"|split:"," }}
    """
    if not value:
        return []
    try:
        return [item.strip() for item in str(value).split(delimiter) if item.strip()]
    except (AttributeError, TypeError):
        return []

@register.filter
def trim(value):
    """
    Remove leading and trailing whitespace from a string.
    Usage: {{ " hello world "|trim }}
    """
    if not value:
        return value
    try:
        return str(value).strip()
    except (AttributeError, TypeError):
        return value

@register.filter
def join_with(value, delimiter=', '):
    """
    Join a list with a delimiter.
    Usage: {{ my_list|join_with:", " }}
    """
    if not value:
        return ''
    try:
        if isinstance(value, (list, tuple)):
            return delimiter.join(str(item) for item in value)
        return str(value)
    except (AttributeError, TypeError):
        return ''

@register.filter
def default_if_empty(value, default_value):
    """
    Return default value if the given value is empty or None.
    Usage: {{ my_value|default_if_empty:"No value" }}
    """
    if not value or (isinstance(value, str) and not value.strip()):
        return default_value
    return value