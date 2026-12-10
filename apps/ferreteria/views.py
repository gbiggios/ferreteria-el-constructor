from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q, Count, ProtectedError
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from .models import CobroInvalido, Preventa, Producto, Categoria, STOCK_CRITICO
from .forms import ProductoForm, LoginForm, CategoriaForm
from .roles import ROL_BODEGA, ROL_CAJA, rol_requerido, tiene_rol


def log_in(request):
    # Quien ya tiene sesión no necesita volver a ver el formulario
    if request.user.is_authenticated:
        return redirect('ferreteria:home')

    form = LoginForm(request.POST or None)
    context = {'message': None, 'form': form}
    if request.method == 'POST' and form.is_valid():
        user = authenticate(request, **form.cleaned_data)
        if user is not None:
            if user.is_active:
                login(request, user)
                messages.success(request, f'Bienvenido, {user.username}.')
                # Volver a la página que pidió @login_required (?next=), solo si es de este mismo sitio
                destino = request.GET.get('next', '')
                if url_has_allowed_host_and_scheme(destino, allowed_hosts={request.get_host()},
                                                   require_https=request.is_secure()):
                    return redirect(destino)
                return redirect('ferreteria:home')
            else:
                context['message'] = 'El usuario ha sido desactivado en el sistema.'
        else:
            context['message'] = 'Credenciales inválidas. Verifique usuario o contraseña.'
    return render(request, 'ferreteria/login.html', context)


def log_out(request):
    # Solo por POST (formulario con token CSRF): un enlace o imagen de otro sitio no puede cerrar la sesión.
    # Un GET no cambia nada: redirige al login, que a su vez manda al catálogo si hay sesión.
    # Sin @login_required: así /logout/ sin sesión no genera un ?next=/logout/.
    if request.method == 'POST' and request.user.is_authenticated:
        logout(request)
        messages.info(request, 'Sesión cerrada correctamente.')
    return redirect('ferreteria:log-in')


@login_required
def producto_list(request):
    query = request.GET.get('q', '').strip()
    cat_id = request.GET.get('categoria', '').strip()

    productos = Producto.objects.select_related('categoria').all()

    if query:
        productos = productos.filter(
            Q(nombre__icontains=query) |
            Q(codigo__icontains=query) |
            Q(descripcion__icontains=query)
        )

    if cat_id and cat_id.isdigit():
        productos = productos.filter(categoria_id=int(cat_id))

    categorias = Categoria.objects.annotate(total_prod=Count('productos'))

    # Métricas clave del inventario para la toma de decisiones
    total_items = productos.count()
    items_agotados = productos.agotados().count()
    items_criticos = productos.criticos().count()

    context = {
        'productos': productos,
        'categorias': categorias,
        'query': query,
        'categoria_seleccionada': int(cat_id) if cat_id.isdigit() else None,
        'total_items': total_items,
        'items_agotados': items_agotados,
        'items_criticos': items_criticos,
        'stock_critico': STOCK_CRITICO,
    }
    return render(request, 'ferreteria/index.html', context)


@login_required
def producto_detail(request, pk):
    producto = get_object_or_404(Producto.objects.select_related('categoria'), pk=pk)
    return render(request, 'ferreteria/detail.html', {'producto': producto})


@rol_requerido(ROL_BODEGA)
def producto_create(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST':
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Insumo "{producto.nombre}" ({producto.codigo}) registrado correctamente.')
            return redirect('ferreteria:home')
        messages.error(request, 'No se pudo registrar el insumo. Revisa los campos marcados en rojo.')
    return render(request, 'ferreteria/form.html', {
        'form': form,
        'titulo': 'Registrar insumo',
        'subtitulo': 'Ingresa el SKU, la categoría, el precio y el stock inicial del producto.'
    })


@rol_requerido(ROL_BODEGA)
def producto_update(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=producto)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, f'Insumo "{producto.nombre}" actualizado correctamente.')
            return redirect('ferreteria:home')
        messages.error(request, 'No se pudieron guardar los cambios. Revisa los campos marcados en rojo.')
    return render(request, 'ferreteria/form.html', {
        'form': form,
        'producto': producto,
        'titulo': f'Editar {producto.nombre}',
        'subtitulo': 'Ajusta el stock después de una recepción o un conteo, o corrige el precio y la ubicación.'
    })


@rol_requerido(ROL_BODEGA)
def producto_delete(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        producto.delete()
        messages.success(request, f'Insumo "{producto.nombre}" ({producto.codigo}) dado de baja.')
        return redirect('ferreteria:home')
    return render(request, 'ferreteria/confirm_delete.html', {'producto': producto})


@login_required
def categoria_list(request):
    categorias = Categoria.objects.annotate(total_prod=Count('productos')).order_by('nombre')
    form = CategoriaForm(request.POST or None)
    if request.method == 'POST':
        # Todos ven las categorías; registrar una nueva es tarea de bodega
        if not tiene_rol(request.user, ROL_BODEGA):
            raise PermissionDenied('Registrar categorías requiere el perfil Bodega.')
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" registrada correctamente.')
            return redirect('ferreteria:category-list')
        messages.error(request, 'No se pudo registrar la categoría. Revisa el formulario.')
    return render(request, 'ferreteria/category/category_list.html', {
        'categorias': categorias,
        'form': form
    })


@login_required
def categoria_detail(request, pk):
    categoria = get_object_or_404(Categoria.objects.annotate(total_prod=Count('productos')), pk=pk)
    return render(request, 'ferreteria/category/category_detail.html', {
        'categoria': categoria,
        'productos': categoria.productos.all(),
    })


@rol_requerido(ROL_BODEGA)
def categoria_update(request, pk):
    categoria = get_object_or_404(Categoria, pk=pk)
    form = CategoriaForm(request.POST or None, instance=categoria)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" actualizada correctamente.')
            return redirect(categoria.get_detail_url())
        messages.error(request, 'No se pudieron guardar los cambios. Revisa el formulario.')
    return render(request, 'ferreteria/category/category_form.html', {
        'form': form,
        'categoria': categoria,
    })


@rol_requerido(ROL_BODEGA)
def categoria_delete(request, pk):
    categoria = get_object_or_404(Categoria.objects.annotate(total_prod=Count('productos')), pk=pk)
    if request.method == 'POST':
        try:
            categoria.delete()
            messages.success(request, f'Categoría "{categoria.nombre}" eliminada.')
            return redirect('ferreteria:category-list')
        except ProtectedError:
            # on_delete=PROTECT: una categoría con insumos no se puede borrar
            messages.error(request, 'No se puede eliminar: la categoría todavía tiene insumos asociados.')
    return render(request, 'ferreteria/category/category_confirm_delete.html', {'categoria': categoria})


def normalizar_folio(texto):
    """Acepta el folio como lo escriba o lo lea el lector de QR: 'PRE-00012', '#pre-00012' o '12'."""
    texto = texto.strip().lstrip('#').upper()
    if texto.isdigit():
        return f'PRE-{int(texto):05d}'
    return texto


@rol_requerido(ROL_CAJA)
def caja(request):
    """
    Caja (ES4): busca la preventa por folio (escrito o leído desde el QR del comprobante) y la cobra.
    Un lector de QR USB funciona como teclado: escribe el folio en el buscador y envía el formulario.
    """
    folio = normalizar_folio(request.GET.get('folio', ''))
    venta = None
    if folio:
        venta = (Preventa.objects.select_related('vendedor', 'cajero')
                 .prefetch_related('items__producto').filter(folio=folio).first())
        if venta is None:
            messages.error(request, f'No existe una preventa con folio {folio}.')
    pendientes = Preventa.objects.filter(estado='pendiente').select_related('vendedor')[:15]
    return render(request, 'ferreteria/caja.html', {'folio': folio, 'venta': venta, 'pendientes': pendientes})


@require_POST
@rol_requerido(ROL_CAJA)
def caja_cobrar(request, pk):
    venta = get_object_or_404(Preventa, pk=pk)
    try:
        venta.pagar(request.user)
        messages.success(request, f'Preventa {venta.folio} pagada. El stock se descontó del inventario.')
    except CobroInvalido as error:
        messages.error(request, str(error))
    return redirect(f"{reverse('ferreteria:caja')}?folio={venta.folio}")


@require_POST
@rol_requerido(ROL_CAJA)
def caja_anular(request, pk):
    venta = get_object_or_404(Preventa, pk=pk)
    try:
        venta.anular(request.user)
        messages.info(request, f'Preventa {venta.folio} anulada.')
    except CobroInvalido as error:
        messages.error(request, str(error))
    return redirect(f"{reverse('ferreteria:caja')}?folio={venta.folio}")
