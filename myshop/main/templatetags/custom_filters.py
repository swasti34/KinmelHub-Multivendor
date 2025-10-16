from django import template

register = template.Library()


# templatetags/custom_filters.py




@register.filter
def percentage(sold, total):
    try:
        return round((sold / total) * 100)
    except Exception:
        return 0
from django import template
from main.models import Rating  # adjust path as necessary

register = template.Library()

@register.filter
def get_rating(ratings, args):
    user_id, product_id, order_id = args.split(',')
    try:
        return ratings.get(user__id=user_id, product__id=product_id, order__id=order_id)
    except Rating.DoesNotExist:
        return None
