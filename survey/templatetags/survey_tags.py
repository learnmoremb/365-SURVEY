from django import template

register = template.Library()


@register.filter
def get(mapping, key):
    """{{ dict|get:key }} — dictionary lookup with a variable key."""
    try:
        return mapping.get(key)
    except AttributeError:
        return None
