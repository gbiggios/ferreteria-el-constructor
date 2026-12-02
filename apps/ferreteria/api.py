"""
API REST (JSON) que consume la aplicación móvil PWA (ES3).
Usa la misma sesión de Django que el sitio web: el móvil inicia sesión en /api/v1/sesion/
y luego envía la cookie de sesión y el token CSRF en cada petición que modifica datos.
"""
import json
from functools import wraps

import qrcode
import qrcode.image.svg

from django.contrib.auth import authenticate, login, logout
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .models import Categoria, Preventa, PreventaItem, Producto

IVA = 0.19


def api_login_required(vista):
    """Como @login_required, pero responde 401 en JSON en vez de redirigir al formulario de login."""
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'status': 'error', 'message': 'Debe iniciar sesión.'}, status=401)
        return vista(request, *args, **kwargs)
    return envoltura


def leer_json(request):
    try:
        return json.loads(request.body.decode('utf-8')) if request.body else {}
    except (ValueError, UnicodeDecodeError):
        return None


def producto_a_dict(p):
    return {
        'id': p.id,
        'codigo': p.codigo,
        'nombre': p.nombre,
        'categoria': p.categoria.nombre,
        'categoria_id': p.categoria_id,
        'descripcion': p.descripcion,
        'precio': p.precio,
        'stock': p.stock,
        'estado_stock': p.estado_stock,
        'unidad_medida': p.unidad_medida,
        'ubicacion_bodega': p.ubicacion_bodega,
        'disponible': p.disponible,
        'imagen': p.imagen.url if p.imagen else '',
    }


def usuario_a_dict(user):
    return {'username': user.username, 'nombre': user.get_full_name() or user.username}


@ensure_csrf_cookie
@require_http_methods(['GET', 'POST', 'DELETE'])
def sesion(request):
    """GET: estado de la sesión (y entrega la cookie CSRF). POST: iniciar sesión. DELETE: cerrar sesión."""
    if request.method == 'GET':
        if request.user.is_authenticated:
            return JsonResponse({'status': 'ok', 'autenticado': True, 'usuario': usuario_a_dict(request.user)})
        return JsonResponse({'status': 'ok', 'autenticado': False})

    if request.method == 'DELETE':
        logout(request)
        return JsonResponse({'status': 'ok', 'autenticado': False})

    datos = leer_json(request)
    if datos is None:
        return JsonResponse({'status': 'error', 'message': 'JSON inválido.'}, status=400)
    user = authenticate(request, username=datos.get('username', ''), password=datos.get('password', ''))
    if user is None or not user.is_active:
        return JsonResponse({'status': 'error', 'message': 'Credenciales inválidas.'}, status=401)
    login(request, user)
    return JsonResponse({'status': 'ok', 'autenticado': True, 'usuario': usuario_a_dict(user)})


@require_GET
@api_login_required
def producto_list(request):
    """Catálogo con los mismos filtros que la vista web: ?q= (nombre, SKU o descripción) y ?categoria=<id>."""
    query = request.GET.get('q', '').strip()
    cat_id = request.GET.get('categoria', '').strip()

    productos = Producto.objects.select_related('categoria').all()
    if query:
        productos = productos.filter(
            Q(nombre__icontains=query) | Q(codigo__icontains=query) | Q(descripcion__icontains=query)
        )
    if cat_id.isdigit():
        productos = productos.filter(categoria_id=int(cat_id))

    return JsonResponse({
        'status': 'ok',
        'count': productos.count(),
        'criticos': productos.criticos().count(),
        'agotados': productos.agotados().count(),
        'categorias': list(Categoria.objects.values('id', 'nombre')),
        'productos': [producto_a_dict(p) for p in productos],
    })


@require_GET
@api_login_required
def producto_detail(request, pk):
    try:
        p = Producto.objects.select_related('categoria').get(pk=pk)
    except Producto.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Producto no encontrado.'}, status=404)
    return JsonResponse({'status': 'ok', 'producto': producto_a_dict(p)})


@require_POST
@api_login_required
def ajuste_stock(request, pk):
    """Ajuste de inventario desde bodega: {"nuevo_stock": n} (conteo físico) o {"delta": n} (ingreso o merma)."""
    datos = leer_json(request)
    if datos is None:
        return JsonResponse({'status': 'error', 'message': 'JSON inválido.'}, status=400)
    try:
        p = Producto.objects.select_related('categoria').get(pk=pk)
    except Producto.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Producto no encontrado.'}, status=404)

    try:
        if 'nuevo_stock' in datos:
            nuevo = int(datos['nuevo_stock'])
        elif 'delta' in datos:
            nuevo = p.stock + int(datos['delta'])
        else:
            return JsonResponse({'status': 'error', 'message': 'Debe indicar nuevo_stock o delta.'}, status=400)
    except (TypeError, ValueError):
        return JsonResponse({'status': 'error', 'message': 'Valor de stock inválido.'}, status=400)
    if nuevo < 0:
        return JsonResponse({'status': 'error', 'message': 'El stock no puede quedar negativo.'}, status=400)

    p.stock = nuevo
    p.save(update_fields=['stock', 'updated'])
    return JsonResponse({'status': 'ok', 'producto': producto_a_dict(p)})


def qr_svg(texto):
    """Código QR del folio en SVG, para que caja lo escanee desde la pantalla del celular."""
    imagen = qrcode.make(texto, image_factory=qrcode.image.svg.SvgPathImage, box_size=10, border=2)
    return imagen.to_string(encoding='unicode')


@require_POST
@api_login_required
def preventa(request):
    """
    Preventa de mesón: {"items": [{"id": 1, "cantidad": 2}, ...]}.
    Valida stock, calcula los totales en el servidor (el cliente no decide precios) y guarda la preventa
    con un folio correlativo. No descuenta stock: eso ocurre al pagar en caja.
    """
    datos = leer_json(request)
    items = (datos or {}).get('items')
    if not isinstance(items, list) or not items:
        return JsonResponse({'status': 'error', 'message': 'La preventa no tiene productos.'}, status=400)

    lineas = []
    subtotal = 0
    for item in items:
        try:
            p = Producto.objects.get(pk=int(item.get('id')))
            cantidad = int(item.get('cantidad'))
        except (Producto.DoesNotExist, TypeError, ValueError, AttributeError):
            return JsonResponse({'status': 'error', 'message': 'Producto o cantidad inválidos.'}, status=400)
        if cantidad < 1:
            return JsonResponse({'status': 'error', 'message': 'La cantidad debe ser al menos 1.'}, status=400)
        if not p.disponible or cantidad > p.stock:
            return JsonResponse({'status': 'error',
                                 'message': f'Stock insuficiente de {p.nombre} (quedan {p.stock}).'}, status=409)
        subtotal += p.precio * cantidad
        lineas.append((p, cantidad))

    iva = round(subtotal * IVA)
    with transaction.atomic():
        venta = Preventa.objects.create(vendedor=request.user, subtotal=subtotal, iva=iva, total=subtotal + iva)
        venta.folio = f'PRE-{venta.pk:05d}'
        venta.save(update_fields=['folio'])
        PreventaItem.objects.bulk_create(
            PreventaItem(preventa=venta, producto=p, cantidad=cantidad, precio_unitario=p.precio)
            for p, cantidad in lineas
        )

    return JsonResponse({
        'status': 'ok',
        'folio': venta.folio,
        'estado': venta.get_estado_display(),
        'lineas': [{'id': p.id, 'codigo': p.codigo, 'nombre': p.nombre, 'precio': p.precio,
                    'cantidad': cantidad, 'total': p.precio * cantidad} for p, cantidad in lineas],
        'subtotal': subtotal,
        'iva': iva,
        'total': venta.total,
        'qr_svg': qr_svg(venta.folio),
    }, status=201)
