"""
Rutas globales del sistema para Ferretería "El Constructor".
"""
from django.contrib import admin
from django.urls import path, re_path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.static import serve

# La PWA (carpeta mobile-pwa/) se sirve desde el mismo origen que la API: así comparte la cookie de sesión
# sin configurar CORS. En producción la serviría el servidor web (Nginx) con HTTPS.
PWA_DIR = settings.BASE_DIR / 'mobile-pwa'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('movil/', serve, {'path': 'index.html', 'document_root': PWA_DIR}),
    re_path(r'^movil/(?P<path>.+)$', serve, {'document_root': PWA_DIR}),
    path('', include('apps.ferreteria.urls')),
]

# En desarrollo Django sirve las imágenes subidas (media/). Los estáticos los sirve runserver por sí solo.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
