# In your templatetags/myfilters.py (or wherever you put your filters)
from django import template
register = template.Library()

@register.filter
def dict_get(d, key):
    if isinstance(d, dict):
        return d.get(key)
    return None

