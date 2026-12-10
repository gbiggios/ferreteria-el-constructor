"""
Rutas globales del sistema para Ferretería "El Constructor".
"""
from django.contrib import admin
from django.urls import path, re_path, include
from django.conf import settings
from django.views.static import serve

# La PWA (carpeta mobile-pwa/) se sirve desde el mismo origen que la API: así comparte la cookie de sesión
# sin configurar CORS. La app Android/iOS (Capacitor, carpeta mobile-app/) abre esta misma URL.
PWA_DIR = settings.BASE_DIR / 'mobile-pwa'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('movil/', serve, {'path': 'index.html', 'document_root': PWA_DIR}),
    re_path(r'^movil/(?P<path>.+)$', serve, {'document_root': PWA_DIR}),
    # Fotos de los productos. Las sirve Django también en producción porque el prototipo tiene pocas;
    # con más tráfico se mapearían en el servidor web (en PythonAnywhere, "Static files" -> /media/).
    re_path(r'^media/(?P<path>.+)$', serve, {'document_root': settings.MEDIA_ROOT}),
    path('', include('apps.ferreteria.urls')),
]
