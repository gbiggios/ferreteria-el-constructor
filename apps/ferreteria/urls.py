from django.urls import path, include
from apps.ferreteria import api, views

app_name = 'ferreteria'

producto_patterns = [
    path('', views.producto_list, name='home'),
    path('<int:pk>/', views.producto_detail, name='producto-detail'),
    path('crear/', views.producto_create, name='producto-create'),
    path('<int:pk>/editar/', views.producto_update, name='producto-edit'),
    path('<int:pk>/eliminar/', views.producto_delete, name='producto-delete'),
]

categoria_patterns = [
    path('', views.categoria_list, name='category-list'),
    path('<int:pk>/', views.categoria_detail, name='category-detail'),
    path('<int:pk>/editar/', views.categoria_update, name='category-edit'),
    path('<int:pk>/eliminar/', views.categoria_delete, name='category-delete'),
]

# API JSON para la aplicación móvil PWA (ES3)
api_patterns = [
    path('sesion/', api.sesion, name='api-sesion'),
    path('productos/', api.producto_list, name='api-producto-list'),
    path('productos/<int:pk>/', api.producto_detail, name='api-producto-detail'),
    path('productos/<int:pk>/ajuste/', api.ajuste_stock, name='api-ajuste-stock'),
    path('preventa/', api.preventa, name='api-preventa'),
]

# Caja: cobro de preventas con descuento de stock (ES4)
caja_patterns = [
    path('', views.caja, name='caja'),
    path('<int:pk>/cobrar/', views.caja_cobrar, name='caja-cobrar'),
    path('<int:pk>/anular/', views.caja_anular, name='caja-anular'),
]

urlpatterns = [
    path('', views.log_in, name='log-in'),
    path('logout/', views.log_out, name='log-out'),
    path('categorias/', include(categoria_patterns)),
    path('productos/', include(producto_patterns)),
    path('caja/', include(caja_patterns)),
    path('api/v1/', include(api_patterns)),
]
