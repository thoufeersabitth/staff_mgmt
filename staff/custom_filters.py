from django import template

register = template.Library()

@register.filter
def dict_get(d, key_tuple):
    """Usage: dict|get:staff.id,"worked" """
    key, subkey = key_tuple.split(',')
    return d[int(key)][subkey]
