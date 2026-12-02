from django.contrib import admin
from .models import Categoria, Preventa, PreventaItem, Producto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'descripcion', 'created')
    search_fields = ('nombre',)


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'categoria', 'precio', 'stock', 'unidad_medida', 'disponible', 'updated')
    list_filter = ('categoria', 'disponible', 'unidad_medida')
    search_fields = ('codigo', 'nombre', 'descripcion')
    list_editable = ('precio', 'stock', 'disponible')


class PreventaItemInline(admin.TabularInline):
    model = PreventaItem
    extra = 0
    readonly_fields = ('producto', 'cantidad', 'precio_unitario')
    can_delete = False


@admin.register(Preventa)
class PreventaAdmin(admin.ModelAdmin):
    # En caja se busca la preventa por folio y se cambia su estado al pagarla o anularla
    list_display = ('folio', 'vendedor', 'total', 'estado', 'created')
    list_filter = ('estado', 'created')
    search_fields = ('folio',)
    list_editable = ('estado',)
    readonly_fields = ('folio', 'vendedor', 'subtotal', 'iva', 'total', 'created')
    inlines = [PreventaItemInline]
