import io
import json
import shutil
import tempfile

from PIL import Image

from django.contrib.auth.models import Group, User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models import ProtectedError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Categoria, CobroInvalido, Preventa, PreventaItem, Producto, STOCK_CRITICO
from .roles import ROL_BODEGA, ROL_CAJA, ROL_MESON


MEDIA_PRUEBAS = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_PRUEBAS)
class FerreteriaTestCase(TestCase):
    """Pruebas del CRUD de insumos. Usan una base de datos y una carpeta de imágenes temporales."""

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_PRUEBAS, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user('vendedor', password='clave-segura-123')
        # El CRUD de insumos y categorías es tarea del perfil Bodega (ES4)
        self.user.groups.add(Group.objects.get(name=ROL_BODEGA))
        self.categoria = Categoria.objects.create(nombre='Materiales Básicos')
        self.producto = Producto.objects.create(
            codigo='CEM-25', nombre='Cemento Especial 25 kg', categoria=self.categoria,
            descripcion='Saco de cemento', precio=6490, stock=40,
        )

    def login(self):
        self.client.login(username='vendedor', password='clave-segura-123')

    def datos_producto(self, **cambios):
        datos = {
            'codigo': 'POL-ES-01', 'nombre': 'Pintura Látex', 'categoria': self.categoria.pk,
            'descripcion': 'Galón blanco', 'precio': 15990, 'stock': 12,
            'unidad_medida': 'Galón / Litro', 'ubicacion_bodega': 'Pasillo 3', 'disponible': 'on',
        }
        datos.update(cambios)
        return datos

    # RF1: autenticación y control de acceso
    def test_login_valido_redirige_al_catalogo(self):
        res = self.client.post(reverse('ferreteria:log-in'),
                               {'username': 'vendedor', 'password': 'clave-segura-123'})
        self.assertRedirects(res, reverse('ferreteria:home'))

    def test_login_invalido_muestra_mensaje(self):
        res = self.client.post(reverse('ferreteria:log-in'),
                               {'username': 'vendedor', 'password': 'incorrecta'})
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Credenciales inválidas')

    def test_rutas_protegidas_exigen_sesion(self):
        for url in [reverse('ferreteria:home'), reverse('ferreteria:producto-create'),
                    reverse('ferreteria:producto-edit', args=[self.producto.pk]),
                    reverse('ferreteria:category-list')]:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 302, url)
            self.assertIn('next=', res['Location'])

    def test_no_existe_ruta_de_acceso_sin_clave(self):
        res = self.client.get('/autologin/')
        self.assertEqual(res.status_code, 404)

    def test_login_vuelve_a_la_pagina_pedida(self):
        destino = reverse('ferreteria:category-list')
        res = self.client.get(destino)  # sin sesión: redirige al login con ?next=
        res = self.client.post(res['Location'], {'username': 'vendedor', 'password': 'clave-segura-123'})
        self.assertRedirects(res, destino)

    def test_login_ignora_next_hacia_otro_sitio(self):
        res = self.client.post(reverse('ferreteria:log-in') + '?next=https://sitio-malicioso.com/',
                               {'username': 'vendedor', 'password': 'clave-segura-123'})
        self.assertRedirects(res, reverse('ferreteria:home'))

    def test_usuario_con_sesion_que_entra_al_login_va_al_catalogo(self):
        self.login()
        self.assertRedirects(self.client.get(reverse('ferreteria:log-in')), reverse('ferreteria:home'))

    def test_logout_sin_sesion_no_deja_next_hacia_logout(self):
        res = self.client.get(reverse('ferreteria:log-out'))
        self.assertRedirects(res, reverse('ferreteria:log-in'), fetch_redirect_response=False)

    def test_logout_solo_por_post(self):
        self.login()
        self.client.get(reverse('ferreteria:log-out'))  # un GET (enlace, imagen) no cierra la sesión
        self.assertEqual(self.client.get(reverse('ferreteria:home')).status_code, 200)
        self.client.post(reverse('ferreteria:log-out'))
        self.assertEqual(self.client.get(reverse('ferreteria:home')).status_code, 302)

    def test_enlace_al_admin_solo_para_staff(self):
        self.login()
        self.assertNotContains(self.client.get(reverse('ferreteria:home')), 'Panel de administración')
        self.user.is_staff = True
        self.user.save()
        self.assertContains(self.client.get(reverse('ferreteria:home')), 'Panel de administración')

    # RF2: catálogo, búsqueda y ficha
    def test_catalogo_lista_productos_y_kpis(self):
        self.login()
        res = self.client.get(reverse('ferreteria:home'))
        self.assertContains(res, 'CEM-25')
        self.assertEqual(res.context['total_items'], 1)

    def test_busqueda_filtra_por_texto(self):
        self.login()
        res = self.client.get(reverse('ferreteria:home'), {'q': 'inexistente'})
        self.assertEqual(res.context['total_items'], 0)

    def test_ficha_tecnica(self):
        self.login()
        res = self.client.get(reverse('ferreteria:producto-detail', args=[self.producto.pk]))
        self.assertContains(res, 'Cemento Especial 25 kg')

    # RF7: alta, ajuste y baja de insumos
    def test_crear_producto(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'), self.datos_producto())
        self.assertRedirects(res, reverse('ferreteria:home'))
        self.assertTrue(Producto.objects.filter(codigo='POL-ES-01').exists())

    def test_rechaza_sku_duplicado(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'), self.datos_producto(codigo='CEM-25'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(Producto.objects.filter(codigo='CEM-25').count(), 1)

    def test_rechaza_stock_negativo_y_precio_cero(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'),
                               self.datos_producto(stock=-5, precio=0))
        self.assertEqual(res.status_code, 200)
        self.assertIn('stock', res.context['form'].errors)
        self.assertIn('precio', res.context['form'].errors)

    def test_ajustar_stock(self):
        self.login()
        datos = self.datos_producto(codigo='CEM-25', stock=15)
        self.client.post(reverse('ferreteria:producto-edit', args=[self.producto.pk]), datos)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 15)

    def test_eliminar_requiere_post(self):
        self.login()
        url = reverse('ferreteria:producto-delete', args=[self.producto.pk])
        self.client.get(url)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())
        self.client.post(url)
        self.assertFalse(Producto.objects.filter(pk=self.producto.pk).exists())

    # Integridad referencial
    def test_no_se_borra_categoria_con_productos(self):
        with self.assertRaises(ProtectedError):
            self.categoria.delete()

    def test_crear_categoria(self):
        self.login()
        self.client.post(reverse('ferreteria:category-list'), {'nombre': 'Gasfitería', 'descripcion': ''})
        self.assertTrue(Categoria.objects.filter(nombre='Gasfitería').exists())

    # CRUD completo de categorías
    def test_rutas_de_categoria_exigen_sesion(self):
        for nombre in ('category-detail', 'category-edit', 'category-delete'):
            res = self.client.get(reverse(f'ferreteria:{nombre}', args=[self.categoria.pk]))
            self.assertEqual(res.status_code, 302, nombre)

    def test_detalle_categoria_lista_sus_productos(self):
        self.login()
        res = self.client.get(reverse('ferreteria:category-detail', args=[self.categoria.pk]))
        self.assertContains(res, 'Materiales Básicos')
        self.assertContains(res, 'CEM-25')
        self.assertEqual(self.client.get(reverse('ferreteria:category-detail', args=[999])).status_code, 404)

    def test_editar_categoria(self):
        self.login()
        res = self.client.post(reverse('ferreteria:category-edit', args=[self.categoria.pk]),
                               {'nombre': 'Obra Gruesa', 'descripcion': 'Cemento y áridos'})
        self.assertRedirects(res, reverse('ferreteria:category-detail', args=[self.categoria.pk]))
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.nombre, 'Obra Gruesa')

    def test_editar_categoria_con_nombre_repetido_se_rechaza(self):
        Categoria.objects.create(nombre='Gasfitería')
        self.login()
        res = self.client.post(reverse('ferreteria:category-edit', args=[self.categoria.pk]),
                               {'nombre': 'Gasfitería', 'descripcion': ''})
        self.assertEqual(res.status_code, 200)
        self.assertIn('nombre', res.context['form'].errors)

    def test_eliminar_categoria_vacia(self):
        vacia = Categoria.objects.create(nombre='Electricidad')
        self.login()
        url = reverse('ferreteria:category-delete', args=[vacia.pk])
        self.assertContains(self.client.get(url), '¿Eliminar esta categoría?')
        self.assertTrue(Categoria.objects.filter(pk=vacia.pk).exists())
        self.assertRedirects(self.client.post(url), reverse('ferreteria:category-list'))
        self.assertFalse(Categoria.objects.filter(pk=vacia.pk).exists())

    def test_eliminar_categoria_con_productos_se_bloquea(self):
        self.login()
        url = reverse('ferreteria:category-delete', args=[self.categoria.pk])
        self.assertContains(self.client.get(url), 'No se puede eliminar esta categoría')
        res = self.client.post(url)
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'todavía tiene insumos asociados')
        self.assertTrue(Categoria.objects.filter(pk=self.categoria.pk).exists())
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())

    # Imagen del producto
    def imagen_png(self):
        buffer = io.BytesIO()
        Image.new('RGB', (10, 10), 'red').save(buffer, 'PNG')
        return SimpleUploadedFile('foto.png', buffer.getvalue(), content_type='image/png')

    def test_crear_con_imagen_la_guarda_y_la_muestra(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'),
                               self.datos_producto(imagen=self.imagen_png()))
        self.assertRedirects(res, reverse('ferreteria:home'))
        producto = Producto.objects.get(codigo='POL-ES-01')
        self.assertTrue(producto.imagen.name.startswith('productos/'))
        self.assertContains(self.client.get(reverse('ferreteria:home')), producto.imagen.url)

    def test_archivo_que_no_es_imagen_se_rechaza(self):
        self.login()
        falso = SimpleUploadedFile('virus.png', b'no soy una imagen', content_type='image/png')
        res = self.client.post(reverse('ferreteria:producto-create'), self.datos_producto(imagen=falso))
        self.assertEqual(res.status_code, 200)
        self.assertFalse(Producto.objects.filter(codigo='POL-ES-01').exists())

    # Mensajes de feedback
    def test_mensaje_tras_crear_producto(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'), self.datos_producto(), follow=True)
        self.assertContains(res, 'Insumo &quot;Pintura Látex&quot; (POL-ES-01) registrado correctamente.')
        self.assertContains(res, 'mensaje-success')

    def test_mensaje_de_error_con_formulario_invalido(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-create'), self.datos_producto(precio=0))
        self.assertContains(res, 'No se pudo registrar el insumo')
        self.assertContains(res, 'mensaje-error')

    def test_mensaje_tras_editar_y_eliminar_producto(self):
        self.login()
        res = self.client.post(reverse('ferreteria:producto-edit', args=[self.producto.pk]),
                               self.datos_producto(codigo='CEM-25', nombre='Cemento 25 kg'), follow=True)
        self.assertContains(res, 'actualizado correctamente')
        res = self.client.post(reverse('ferreteria:producto-delete', args=[self.producto.pk]), follow=True)
        self.assertContains(res, 'dado de baja')

    def test_mensajes_de_categoria(self):
        self.login()
        res = self.client.post(reverse('ferreteria:category-list'), {'nombre': 'Gasfitería'}, follow=True)
        self.assertContains(res, 'registrada correctamente')
        nueva = Categoria.objects.get(nombre='Gasfitería')
        res = self.client.post(reverse('ferreteria:category-edit', args=[nueva.pk]), {'nombre': 'Gasfitería y PVC'}, follow=True)
        self.assertContains(res, 'actualizada correctamente')
        res = self.client.post(reverse('ferreteria:category-delete', args=[nueva.pk]), follow=True)
        self.assertContains(res, 'eliminada')

    def test_mensaje_tras_logout(self):
        self.login()
        res = self.client.post(reverse('ferreteria:log-out'), follow=True)
        self.assertContains(res, 'Sesión cerrada correctamente.')

    # Regla de stock en un solo lugar (STOCK_CRITICO)
    def crear_con_stock(self, codigo, stock):
        return Producto.objects.create(codigo=codigo, nombre=codigo, categoria=self.categoria,
                                       descripcion='d', precio=1000, stock=stock)

    def test_estado_stock_en_los_bordes_del_umbral(self):
        casos = [(0, 'agotado'), (1, 'critico'), (STOCK_CRITICO, 'critico'), (STOCK_CRITICO + 1, 'disponible')]
        for stock, esperado in casos:
            self.assertEqual(Producto(stock=stock).estado_stock, esperado, f'stock={stock}')

    def test_queryset_kpis_e_insignias_usan_la_misma_regla(self):
        agotado = self.crear_con_stock('AGO-1', 0)
        critico = self.crear_con_stock('CRI-1', STOCK_CRITICO)
        disponible = self.crear_con_stock('DIS-1', STOCK_CRITICO + 1)
        self.assertEqual(list(Producto.objects.agotados()), [agotado])
        self.assertEqual(list(Producto.objects.criticos()), [critico])
        self.assertNotIn(disponible, Producto.objects.criticos())

        self.login()
        res = self.client.get(reverse('ferreteria:home'))
        self.assertEqual(res.context['items_agotados'], 1)
        self.assertEqual(res.context['items_criticos'], 1)
        self.assertContains(res, f'Con stock crítico ({STOCK_CRITICO} o menos)')
        self.assertContains(res, '<span class="stock stock-agotado">Agotado</span>', html=True)
        self.assertContains(res, f'<span class="stock stock-critico">{STOCK_CRITICO} en stock</span>', html=True)
        self.assertContains(res, f'<span class="stock stock-disponible">{STOCK_CRITICO + 1} en stock</span>', html=True)

        ficha = self.client.get(reverse('ferreteria:producto-detail', args=[critico.pk]))
        self.assertContains(ficha, '<span class="stock stock-critico">Stock crítico</span>', html=True)


class ApiMovilTestCase(TestCase):
    """Pruebas de la API JSON que consume la PWA móvil (ES3)."""

    def setUp(self):
        usuario = User.objects.create_user('bodega', password='clave-segura-123')
        # Este usuario tiene los dos perfiles que usa la app: ajustar stock (Bodega) y armar preventas (Mesón)
        usuario.groups.add(*Group.objects.filter(name__in=[ROL_BODEGA, ROL_MESON]))
        categoria = Categoria.objects.create(nombre='Herramientas')
        self.producto = Producto.objects.create(
            codigo='HER-TAL-18V', nombre='Taladro 18V', categoria=categoria,
            descripcion='Taladro inalámbrico', precio=10000, stock=8,
        )

    def post_json(self, nombre, datos, *args, client=None):
        return (client or self.client).post(reverse(nombre, args=args), json.dumps(datos),
                                            content_type='application/json')

    def iniciar_sesion(self):
        return self.post_json('ferreteria:api-sesion', {'username': 'bodega', 'password': 'clave-segura-123'})

    def test_api_exige_sesion_y_responde_401_en_json(self):
        res = self.client.get(reverse('ferreteria:api-producto-list'))
        self.assertEqual(res.status_code, 401)
        self.assertEqual(res.json()['status'], 'error')

    def test_login_por_api_y_catalogo(self):
        self.assertEqual(self.iniciar_sesion().json()['usuario']['username'], 'bodega')
        datos = self.client.get(reverse('ferreteria:api-producto-list'), {'q': 'taladro'}).json()
        self.assertEqual(datos['count'], 1)
        self.assertEqual(datos['criticos'], 1)
        self.assertEqual(datos['productos'][0]['estado_stock'], 'critico')

    def test_login_por_api_con_clave_incorrecta(self):
        res = self.post_json('ferreteria:api-sesion', {'username': 'bodega', 'password': 'mala'})
        self.assertEqual(res.status_code, 401)

    def test_ajuste_de_stock_se_guarda_en_la_base(self):
        self.iniciar_sesion()
        res = self.post_json('ferreteria:api-ajuste-stock', {'nuevo_stock': 15}, self.producto.pk)
        self.assertEqual(res.json()['producto']['stock'], 15)
        self.post_json('ferreteria:api-ajuste-stock', {'delta': -3}, self.producto.pk)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 12)

    def test_ajuste_rechaza_stock_negativo(self):
        self.iniciar_sesion()
        res = self.post_json('ferreteria:api-ajuste-stock', {'delta': -100}, self.producto.pk)
        self.assertEqual(res.status_code, 400)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 8)

    def test_preventa_calcula_totales_en_el_servidor(self):
        self.iniciar_sesion()
        datos = self.post_json('ferreteria:api-preventa', {'items': [{'id': self.producto.pk, 'cantidad': 2}]}).json()
        self.assertEqual((datos['subtotal'], datos['iva'], datos['total']), (20000, 3800, 23800))
        self.assertTrue(datos['folio'].startswith('PRE-'))

    def test_preventa_se_guarda_con_folio_y_lineas(self):
        self.iniciar_sesion()
        res = self.post_json('ferreteria:api-preventa', {'items': [{'id': self.producto.pk, 'cantidad': 3}]})
        self.assertEqual(res.status_code, 201)
        venta = Preventa.objects.get(folio=res.json()['folio'])
        self.assertEqual(venta.folio, f'PRE-{venta.pk:05d}')
        self.assertEqual((venta.vendedor.username, venta.total, venta.estado), ('bodega', 35700, 'pendiente'))
        linea = venta.items.get()
        self.assertEqual((linea.producto, linea.cantidad, linea.precio_unitario, linea.total),
                         (self.producto, 3, 10000, 30000))
        # La preventa no descuenta stock: eso ocurre al pagar en caja
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 8)

    def test_preventa_entrega_qr_con_el_folio(self):
        self.iniciar_sesion()
        datos = self.post_json('ferreteria:api-preventa', {'items': [{'id': self.producto.pk, 'cantidad': 1}]}).json()
        self.assertIn('<svg', datos['qr_svg'])
        self.assertIn('<path', datos['qr_svg'])

    def test_preventa_rechaza_cantidad_mayor_al_stock(self):
        self.iniciar_sesion()
        res = self.post_json('ferreteria:api-preventa', {'items': [{'id': self.producto.pk, 'cantidad': 9}]})
        self.assertEqual(res.status_code, 409)
        self.assertFalse(Preventa.objects.exists())

    def test_api_exige_token_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.login(username='bodega', password='clave-segura-123')
        res = self.post_json('ferreteria:api-ajuste-stock', {'nuevo_stock': 1}, self.producto.pk, client=cliente)
        self.assertEqual(res.status_code, 403)

    def test_sesion_informa_los_perfiles(self):
        self.assertEqual(sorted(self.iniciar_sesion().json()['usuario']['roles']), sorted([ROL_BODEGA, ROL_MESON]))


def crear_usuario(nombre, *perfiles):
    usuario = User.objects.create_user(nombre, password='clave-segura-123')
    usuario.groups.add(*Group.objects.filter(name__in=perfiles))
    return usuario


class PerfilesTestCase(TestCase):
    """Perfiles del personal (ES4): cada acción la hace solo el perfil que corresponde."""

    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='Herramientas')
        self.producto = Producto.objects.create(
            codigo='HER-01', nombre='Martillo', categoria=self.categoria, descripcion='Martillo', precio=5000, stock=20,
        )

    def post_json(self, nombre, datos, *args):
        return self.client.post(reverse(nombre, args=args), json.dumps(datos), content_type='application/json')

    def test_los_perfiles_existen_tras_migrar(self):
        self.assertEqual(set(Group.objects.values_list('name', flat=True)), {ROL_BODEGA, ROL_MESON, ROL_CAJA})

    def test_meson_no_puede_ajustar_stock_por_api(self):
        crear_usuario('meson', ROL_MESON)
        self.client.login(username='meson', password='clave-segura-123')
        res = self.post_json('ferreteria:api-ajuste-stock', {'nuevo_stock': 1}, self.producto.pk)
        self.assertEqual(res.status_code, 403)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 20)

    def test_bodega_no_puede_armar_preventas(self):
        crear_usuario('bodega', ROL_BODEGA)
        self.client.login(username='bodega', password='clave-segura-123')
        res = self.post_json('ferreteria:api-preventa', {'items': [{'id': self.producto.pk, 'cantidad': 1}]})
        self.assertEqual(res.status_code, 403)
        self.assertFalse(Preventa.objects.exists())

    def test_sin_perfil_ve_el_catalogo_pero_no_edita(self):
        crear_usuario('visita')
        self.client.login(username='visita', password='clave-segura-123')
        res = self.client.get(reverse('ferreteria:home'))
        self.assertContains(res, 'Martillo')
        self.assertNotContains(res, reverse('ferreteria:producto-create'))
        self.assertEqual(self.client.get(reverse('ferreteria:producto-create')).status_code, 403)
        self.assertEqual(self.client.post(reverse('ferreteria:producto-delete', args=[self.producto.pk])).status_code, 403)
        self.assertTrue(Producto.objects.filter(pk=self.producto.pk).exists())

    def test_solo_bodega_registra_categorias(self):
        crear_usuario('caja', ROL_CAJA)
        self.client.login(username='caja', password='clave-segura-123')
        res = self.client.post(reverse('ferreteria:category-list'), {'nombre': 'Jardín', 'descripcion': ''})
        self.assertEqual(res.status_code, 403)
        self.assertFalse(Categoria.objects.filter(nombre='Jardín').exists())

    def test_el_superusuario_tiene_todos_los_perfiles(self):
        User.objects.create_superuser('admin', password='clave-segura-123')
        self.client.login(username='admin', password='clave-segura-123')
        self.assertEqual(self.client.get(reverse('ferreteria:caja')).status_code, 200)
        self.assertEqual(self.client.get(reverse('ferreteria:producto-create')).status_code, 200)


class CajaTestCase(TestCase):
    """Cobro de preventas en caja (ES4): al pagar se descuenta el stock, todo o nada."""

    def setUp(self):
        self.cajero = crear_usuario('caja', ROL_CAJA)
        self.vendedor = crear_usuario('meson', ROL_MESON)
        categoria = Categoria.objects.create(nombre='Materiales')
        self.cemento = Producto.objects.create(
            codigo='CEM-25', nombre='Cemento', categoria=categoria, descripcion='Saco', precio=6000, stock=10,
        )
        self.arena = Producto.objects.create(
            codigo='ARE-25', nombre='Arena', categoria=categoria, descripcion='Saco', precio=2000, stock=5,
        )
        self.venta = self.crear_preventa([(self.cemento, 4), (self.arena, 2)])

    def crear_preventa(self, lineas):
        subtotal = sum(p.precio * c for p, c in lineas)
        venta = Preventa.objects.create(vendedor=self.vendedor, subtotal=subtotal, iva=round(subtotal * 0.19),
                                        total=subtotal + round(subtotal * 0.19))
        venta.folio = f'PRE-{venta.pk:05d}'
        venta.save()
        for p, c in lineas:
            PreventaItem.objects.create(preventa=venta, producto=p, cantidad=c, precio_unitario=p.precio)
        return venta

    def stock(self, producto):
        producto.refresh_from_db()
        return producto.stock

    def test_pagar_descuenta_stock_y_registra_cajero(self):
        self.venta.pagar(self.cajero)
        self.assertEqual((self.stock(self.cemento), self.stock(self.arena)), (6, 3))
        self.assertEqual((self.venta.estado, self.venta.cajero), ('pagada', self.cajero))
        self.assertIsNotNone(self.venta.fecha_cierre)

    def test_no_se_puede_pagar_dos_veces(self):
        self.venta.pagar(self.cajero)
        with self.assertRaises(CobroInvalido):
            self.venta.pagar(self.cajero)
        self.assertEqual(self.stock(self.cemento), 6)

    def test_sin_stock_suficiente_no_descuenta_nada(self):
        # Entre la preventa y el pago, bodega registró una merma de arena
        Producto.objects.filter(pk=self.arena.pk).update(stock=1)
        with self.assertRaises(CobroInvalido):
            self.venta.pagar(self.cajero)
        self.assertEqual((self.stock(self.cemento), self.stock(self.arena)), (10, 1))
        self.venta.refresh_from_db()
        self.assertEqual(self.venta.estado, 'pendiente')

    def test_lineas_repetidas_del_mismo_producto_se_suman(self):
        venta = self.crear_preventa([(self.arena, 3), (self.arena, 3)])
        with self.assertRaises(CobroInvalido):
            venta.pagar(self.cajero)
        self.assertEqual(self.stock(self.arena), 5)

    def test_anular_no_toca_el_stock(self):
        self.venta.anular(self.cajero)
        self.assertEqual(self.venta.estado, 'anulada')
        self.assertEqual(self.stock(self.cemento), 10)
        with self.assertRaises(CobroInvalido):
            self.venta.pagar(self.cajero)

    def test_caja_busca_por_folio_o_por_numero(self):
        self.client.login(username='caja', password='clave-segura-123')
        res = self.client.get(reverse('ferreteria:caja'), {'folio': str(self.venta.pk)})
        self.assertContains(res, self.venta.folio)
        self.assertContains(res, 'Registrar pago')
        res = self.client.get(reverse('ferreteria:caja'), {'folio': '#' + self.venta.folio.lower()})
        self.assertEqual(res.context['venta'], self.venta)

    def test_cobro_desde_la_vista_web(self):
        self.client.login(username='caja', password='clave-segura-123')
        res = self.client.post(reverse('ferreteria:caja-cobrar', args=[self.venta.pk]))
        self.assertRedirects(res, f"{reverse('ferreteria:caja')}?folio={self.venta.folio}")
        self.assertEqual(self.stock(self.cemento), 6)

    def test_cobro_rechazado_muestra_el_motivo(self):
        Producto.objects.filter(pk=self.cemento.pk).update(stock=0)
        self.client.login(username='caja', password='clave-segura-123')
        res = self.client.post(reverse('ferreteria:caja-cobrar', args=[self.venta.pk]), follow=True)
        self.assertContains(res, 'Stock insuficiente de Cemento')

    def test_mesón_no_puede_cobrar(self):
        self.client.login(username='meson', password='clave-segura-123')
        self.assertEqual(self.client.get(reverse('ferreteria:caja')).status_code, 403)
        self.assertEqual(self.client.post(reverse('ferreteria:caja-cobrar', args=[self.venta.pk])).status_code, 403)
        self.assertEqual(self.stock(self.cemento), 10)

    def test_preventa_por_api_y_cobro_en_caja_de_punta_a_punta(self):
        self.client.login(username='meson', password='clave-segura-123')
        res = self.client.post(reverse('ferreteria:api-preventa'),
                               json.dumps({'items': [{'id': self.cemento.pk, 'cantidad': 3}]}),
                               content_type='application/json')
        folio = res.json()['folio']
        self.assertEqual(self.stock(self.cemento), 10)
        self.client.login(username='caja', password='clave-segura-123')
        venta = self.client.get(reverse('ferreteria:caja'), {'folio': folio}).context['venta']
        self.client.post(reverse('ferreteria:caja-cobrar', args=[venta.pk]))
        self.assertEqual(self.stock(self.cemento), 7)


class TokenAppNativaTestCase(TestCase):
    """Autenticación por token de la app Android/iOS (ES4): sin cookies ni token CSRF."""

    def setUp(self):
        crear_usuario('bodega', ROL_BODEGA)
        categoria = Categoria.objects.create(nombre='Herramientas')
        self.producto = Producto.objects.create(
            codigo='HER-01', nombre='Martillo', categoria=categoria, descripcion='Martillo', precio=5000, stock=20,
        )
        self.app = Client(enforce_csrf_checks=True)  # como la app: nunca envía token CSRF

    def login_app(self, clave='clave-segura-123'):
        return self.app.post(reverse('ferreteria:api-sesion'), json.dumps({'username': 'bodega', 'password': clave}),
                             content_type='application/json', headers={'X-Cliente-App': 'capacitor'})

    def con_token(self, token):
        return Client(enforce_csrf_checks=True, headers={'Authorization': f'Bearer {token}'})

    def test_login_de_la_app_entrega_token(self):
        datos = self.login_app().json()
        self.assertTrue(datos['token'])
        self.assertEqual(datos['usuario']['roles'], [ROL_BODEGA])

    def test_login_del_navegador_no_entrega_token(self):
        res = self.client.post(reverse('ferreteria:api-sesion'),
                               json.dumps({'username': 'bodega', 'password': 'clave-segura-123'}),
                               content_type='application/json')
        self.assertNotIn('token', res.json())

    def test_token_permite_leer_y_ajustar_sin_cookie_ni_csrf(self):
        cliente = self.con_token(self.login_app().json()['token'])
        self.assertEqual(cliente.get(reverse('ferreteria:api-producto-list')).json()['count'], 1)
        res = cliente.post(reverse('ferreteria:api-ajuste-stock', args=[self.producto.pk]),
                           json.dumps({'nuevo_stock': 7}), content_type='application/json')
        self.assertEqual(res.status_code, 200)
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 7)

    def test_token_inventado_responde_401(self):
        res = self.con_token('no-existe').get(reverse('ferreteria:api-producto-list'))
        self.assertEqual(res.status_code, 401)

    def test_cerrar_sesion_invalida_el_token(self):
        token = self.login_app().json()['token']
        cliente = self.con_token(token)
        cliente.delete(reverse('ferreteria:api-sesion'))
        self.assertEqual(self.con_token(token).get(reverse('ferreteria:api-producto-list')).status_code, 401)

    def test_login_fallido_de_la_app_no_entrega_token(self):
        res = self.login_app('mala')
        self.assertEqual(res.status_code, 401)
        self.assertNotIn('token', res.json())
