from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.urls import reverse_lazy
from django.utils import timezone

# Regla de negocio del stock: con 0 unidades el insumo está agotado y con STOCK_CRITICO o menos, crítico.
# Es el único lugar donde se define el umbral; lo usan Producto.estado_stock, ProductoQuerySet y las plantillas.
STOCK_CRITICO = 10


class BaseModel(models.Model):
    created = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de registro')
    updated = models.DateTimeField(auto_now=True, verbose_name='Última actualización')

    class Meta:
        abstract = True


class Categoria(BaseModel):
    nombre = models.CharField(max_length=120, unique=True, verbose_name='Nombre de la Categoría')
    descripcion = models.CharField(max_length=255, blank=True, verbose_name='Descripción')

    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']

    def __str__(self):
        return self.nombre

    def get_detail_url(self):
        return reverse_lazy('ferreteria:category-detail', kwargs={'pk': self.pk})

    def get_edit_url(self):
        return reverse_lazy('ferreteria:category-edit', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse_lazy('ferreteria:category-delete', kwargs={'pk': self.pk})


class ProductoQuerySet(models.QuerySet):
    """Filtros por estado de stock, en la base de datos. Misma regla que Producto.estado_stock."""

    def agotados(self):
        return self.filter(stock__lte=0)

    def criticos(self):
        return self.filter(stock__gt=0, stock__lte=STOCK_CRITICO)


class Producto(BaseModel):
    UNIDADES_CHOICES = [
        ('Unidad', 'Unidad'),
        ('Saco', 'Saco (25kg/40kg)'),
        ('Bolsa', 'Bolsa / Paquete'),
        ('Galón / Litro', 'Galón / Litro'),
        ('Metro lineal', 'Metro lineal'),
        ('Tira / Barra', 'Tira / Barra (6m)'),
        ('Caja / Set', 'Caja / Set'),
    ]

    codigo = models.CharField(max_length=50, unique=True, verbose_name='Código / SKU')
    nombre = models.CharField(max_length=150, verbose_name='Nombre del Insumo')
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='productos', verbose_name='Categoría')
    descripcion = models.TextField(verbose_name='Descripción / Especificaciones Técnicas')
    precio = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name='Precio de Venta ($ CLP)')
    stock = models.PositiveIntegerField(default=0, verbose_name='Stock Disponible (Bodega / Mesón)')
    unidad_medida = models.CharField(max_length=50, choices=UNIDADES_CHOICES, default='Unidad', verbose_name='Unidad de Medida')
    ubicacion_bodega = models.CharField(max_length=100, default='Bodega Central - Estante 1', verbose_name='Ubicación en Bodega')
    disponible = models.BooleanField(default=True, verbose_name='Disponible para Venta')
    imagen = models.ImageField(upload_to='productos/', blank=True, verbose_name='Imagen del producto')

    objects = ProductoQuerySet.as_manager()

    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-updated']

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"

    def get_edit_url(self):
        return reverse_lazy('ferreteria:producto-edit', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse_lazy('ferreteria:producto-delete', kwargs={'pk': self.pk})

    def get_detail_url(self):
        return reverse_lazy('ferreteria:producto-detail', kwargs={'pk': self.pk})

    @property
    def estado_stock(self):
        """'agotado', 'critico' o 'disponible'. Las plantillas lo usan vía fragments/estado_stock.html."""
        if self.stock <= 0:
            return 'agotado'
        if self.stock <= STOCK_CRITICO:
            return 'critico'
        return 'disponible'


class Preventa(BaseModel):
    """Preventa armada en el mesón desde la app móvil. Se paga en caja presentando el folio o su código QR."""
    ESTADOS = [
        ('pendiente', 'Pendiente de pago'),
        ('pagada', 'Pagada en caja'),
        ('anulada', 'Anulada'),
    ]

    folio = models.CharField(max_length=20, unique=True, null=True, blank=True, verbose_name='Folio')
    vendedor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
                                 related_name='preventas', verbose_name='Vendedor')
    subtotal = models.PositiveIntegerField(verbose_name='Subtotal ($ CLP)')
    iva = models.PositiveIntegerField(verbose_name='IVA 19% ($ CLP)')
    total = models.PositiveIntegerField(verbose_name='Total ($ CLP)')
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente', verbose_name='Estado')
    cajero = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='cobros', verbose_name='Cajero')
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de pago o anulación')

    class Meta:
        verbose_name = 'Preventa'
        verbose_name_plural = 'Preventas'
        ordering = ['-created']

    def __str__(self):
        return self.folio or f'Preventa {self.pk}'

    def pagar(self, cajero):
        """
        Cobro en caja (ES4): descuenta el stock de cada línea y marca la preventa como pagada, todo o nada.
        Bloquea la preventa y los productos (select_for_update) para que dos cajas no cobren lo mismo
        ni dejen el stock negativo. Lanza CobroInvalido si ya no está pendiente o si falta stock.
        """
        with transaction.atomic():
            venta = Preventa.objects.select_for_update().get(pk=self.pk)
            if venta.estado != 'pendiente':
                raise CobroInvalido(f'La preventa {venta.folio} ya está {venta.get_estado_display().lower()}.')

            # Una preventa puede traer el mismo producto en dos líneas: se suma por producto
            pedido = {}
            for item in venta.items.all():
                pedido[item.producto_id] = pedido.get(item.producto_id, 0) + item.cantidad
            productos = Producto.objects.select_for_update().in_bulk(list(pedido))
            for pk, cantidad in pedido.items():
                if cantidad > productos[pk].stock:
                    p = productos[pk]
                    raise CobroInvalido(f'Stock insuficiente de {p.nombre}: la preventa pide {cantidad} '
                                        f'y quedan {p.stock}. Debe anularse o rehacerse en el mesón.')
            for pk, cantidad in pedido.items():
                p = productos[pk]
                p.stock -= cantidad
                p.save(update_fields=['stock', 'updated'])

            venta.estado, venta.cajero, venta.fecha_cierre = 'pagada', cajero, timezone.now()
            venta.save(update_fields=['estado', 'cajero', 'fecha_cierre', 'updated'])
        self.refresh_from_db()

    def anular(self, cajero):
        """Anula una preventa pendiente. No toca el stock, porque la preventa nunca lo descontó."""
        with transaction.atomic():
            venta = Preventa.objects.select_for_update().get(pk=self.pk)
            if venta.estado != 'pendiente':
                raise CobroInvalido(f'La preventa {venta.folio} ya está {venta.get_estado_display().lower()}.')
            venta.estado, venta.cajero, venta.fecha_cierre = 'anulada', cajero, timezone.now()
            venta.save(update_fields=['estado', 'cajero', 'fecha_cierre', 'updated'])
        self.refresh_from_db()


class CobroInvalido(Exception):
    """La preventa no se puede pagar o anular (ya cerrada o sin stock suficiente)."""


class PreventaItem(models.Model):
    """Línea de la preventa. Guarda el precio del momento para que el comprobante no cambie si sube el precio."""
    preventa = models.ForeignKey(Preventa, on_delete=models.CASCADE, related_name='items', verbose_name='Preventa')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name='preventa_items', verbose_name='Producto')
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)], verbose_name='Cantidad')
    precio_unitario = models.PositiveIntegerField(verbose_name='Precio unitario ($ CLP)')

    class Meta:
        verbose_name = 'Línea de preventa'
        verbose_name_plural = 'Líneas de preventa'

    def __str__(self):
        return f'{self.cantidad} x {self.producto.nombre}'

    @property
    def total(self):
        return self.precio_unitario * self.cantidad
