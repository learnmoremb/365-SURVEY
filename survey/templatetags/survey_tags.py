from django import template

from ..language import translate

register = template.Library()


@register.filter
def get(mapping, key):
    """{{ dict|get:key }} — dictionary lookup with a variable key."""
    try:
        return mapping.get(key)
    except AttributeError:
        return None


@register.simple_tag(takes_context=True)
def t(context, text):
    """{% t "English text" %} — the text in the respondent's language."""
    return translate(text, context.get("LANG", "en"))
