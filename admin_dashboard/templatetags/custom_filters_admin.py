from django import template


register = template.Library()

@register.filter
def multiply(dictionary, key):
    return dictionary * key