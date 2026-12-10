"""
API REST (JSON) que consumen la PWA (ES3) y la app híbrida Android/iOS hecha con Capacitor (ES4).
Acepta dos formas de autenticarse:
- PWA en el navegador (/movil/): la misma cookie de sesión que el sitio web, más el token CSRF en cada POST.
- App nativa: inicia sesión con el encabezado X-Cliente-App, recibe un token y lo envía como
  "Authorization: Bearer <token>". El token es la clave de la sesión de Django: vence como la sesión
  y cerrar sesión lo invalida.
"""
import json
from functools import wraps
from importlib import import_module

import qrcode
import qrcode.image.svg

from django.conf import settings
from django.contrib.auth import authenticate, get_user, login, logout
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.middleware.csrf import CsrfViewMiddleware
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from .models import Categoria, Preventa, PreventaItem, Producto
from .roles import ROL_BODEGA, ROL_MESON, api_rol_requerido, roles_de

IVA = 0.19

# Encabezado con el que la app nativa pide un token al iniciar sesión
ENCABEZADO_APP = 'X-Cliente-App'
SessionStore = import_module(settings.SESSION_ENGINE).SessionStore


def token_de(request):
    auth = request.headers.get('Authorization', '')
    return auth[7:].strip() if auth.startswith('Bearer ') else ''


class _VerificadorCsrf(CsrfViewMiddleware):
    """El chequeo CSRF de Django, pero devuelve el motivo del rechazo en vez de una página HTML."""

    def _reject(self, request, reason):
        return reason


def api_vista(vista):
    """
    Autenticación común de la API. Con "Authorization: Bearer <token>" carga la sesión de ese token;
    sin él, usa la cookie y exige el token CSRF en los POST/DELETE, igual que el sitio web.
    Las peticiones con Authorization o X-Cliente-App no necesitan CSRF: un sitio ajeno no puede enviar
    esos encabezados desde el navegador de la víctima sin un permiso CORS que esta API no entrega.
    """
    @csrf_exempt
    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        token = token_de(request)
        if token:
            request.session = SessionStore(session_key=token)
            request.user = get_user(request)
        elif ENCABEZADO_APP not in request.headers:
            verificador = _VerificadorCsrf(lambda r: None)
            verificador.process_request(request)
            if verificador.process_view(request, None, (), {}):
                return JsonResponse({'status': 'error', 'message': 'Token CSRF inválido o ausente.'}, status=403)
        return vista(request, *args, **kwargs)
    return envoltura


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
    # Los perfiles le dicen a la app qué botones mostrar; la API igual los verifica en cada acción
    return {'username': user.username, 'nombre': user.get_full_name() or user.username, 'roles': roles_de(user)}


@api_vista
@ensure_csrf_cookie
@require_http_methods(['GET', 'POST', 'DELETE'])
def sesion(request):
    """
    GET: estado de la sesión (y entrega la cookie CSRF). POST: iniciar sesión. DELETE: cerrar sesión.
    Si el login trae el encabezado X-Cliente-App, la respuesta incluye el token para la app nativa.
    """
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
    respuesta = {'status': 'ok', 'autenticado': True, 'usuario': usuario_a_dict(user)}
    if ENCABEZADO_APP in request.headers:
        request.session.save()  # la clave de sesión existe recién al guardarla
        respuesta['token'] = request.session.session_key
    return JsonResponse(respuesta)


@api_vista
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


@api_vista
@require_GET
@api_login_required
def producto_detail(request, pk):
    try:
        p = Producto.objects.select_related('categoria').get(pk=pk)
    except Producto.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Producto no encontrado.'}, status=404)
    return JsonResponse({'status': 'ok', 'producto': producto_a_dict(p)})


@api_vista
@require_POST
@api_login_required
@api_rol_requerido(ROL_BODEGA)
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


@api_vista
@require_POST
@api_login_required
@api_rol_requerido(ROL_MESON)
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
