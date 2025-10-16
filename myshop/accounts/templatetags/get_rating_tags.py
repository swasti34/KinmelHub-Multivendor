from django import template

register = template.Library()

@register.filter
def get_rating(ratings, key):
    # ratings should be dict, return rating object or None
    if isinstance(ratings, dict):
        return ratings.get(key)
    return None