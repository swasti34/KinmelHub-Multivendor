from django import template
import math

register = template.Library()

@register.simple_tag
def progress_bar(total_quantity, availability):
    try:
        progress = (availability * 100) / total_quantity
        return math.floor(progress)
    except (ZeroDivisionError, TypeError):
        return 0


