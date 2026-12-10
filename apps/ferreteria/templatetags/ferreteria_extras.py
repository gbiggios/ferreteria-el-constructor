from django import template

from ..roles import tiene_rol as _tiene_rol

register = template.Library()


@register.filter
def clp(valor):
    """Formatea un monto en pesos chilenos: 6490 -> $ 6.490"""
    try:
        return '$ ' + f'{int(valor):,}'.replace(',', '.')
    except (TypeError, ValueError):
        return valor


@register.filter
def tiene_rol(user, rol):
    """{% if request.user|tiene_rol:'Bodega' %}: muestra solo las acciones que el perfil puede hacer."""
    return _tiene_rol(user, rol)
