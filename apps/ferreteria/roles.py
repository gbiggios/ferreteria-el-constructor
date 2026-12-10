"""
Perfiles del personal (ES4). Cada perfil es un grupo de Django creado por la migración 0005:
- Bodega: mantiene el catálogo (insumos y categorías) y ajusta el stock.
- Mesón: arma preventas desde la app móvil.
- Caja: cobra las preventas; al pagarlas se descuenta el stock.
El superusuario tiene los tres perfiles. Ver el catálogo solo exige iniciar sesión.
"""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import JsonResponse

ROL_BODEGA = 'Bodega'
ROL_MESON = 'Mesón'
ROL_CAJA = 'Caja'
ROLES = (ROL_BODEGA, ROL_MESON, ROL_CAJA)


def roles_de(user):
    """Perfiles del usuario. Se guardan en el objeto para no consultar la base en cada plantilla."""
    if not user.is_authenticated:
        return []
    if not hasattr(user, '_roles_ferreteria'):
        if user.is_superuser:
            user._roles_ferreteria = list(ROLES)
        else:
            user._roles_ferreteria = [r for r in user.groups.values_list('name', flat=True) if r in ROLES]
    return user._roles_ferreteria


def tiene_rol(user, rol):
    return rol in roles_de(user)


def rol_requerido(rol):
    """Para vistas web: exige sesión (redirige al login) y el perfil indicado (si no, 403)."""
    def decorador(vista):
        @login_required
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not tiene_rol(request.user, rol):
                raise PermissionDenied(f'Esta acción requiere el perfil {rol}.')
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador


def api_rol_requerido(rol):
    """Para la API: responde 403 en JSON si el usuario no tiene el perfil. Va después de @api_login_required."""
    def decorador(vista):
        @wraps(vista)
        def envoltura(request, *args, **kwargs):
            if not tiene_rol(request.user, rol):
                return JsonResponse({'status': 'error', 'message': f'Esta acción requiere el perfil {rol}.'},
                                    status=403)
            return vista(request, *args, **kwargs)
        return envoltura
    return decorador
