# Ferretería "El Constructor" — Inventario

Sistema web para gestionar los productos y categorías de una ferretería: stock, precios, búsqueda e indicadores de reposición,
con una aplicación móvil (PWA) para mesón y bodega conectada al mismo inventario por una API JSON.
Basado en el ejemplo `simple-crud-django`. Grupo 6 — APTC106 Taller de Desarrollo Web y Móvil (UNAB).

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.12+ | Lenguaje |
| Django 6.1 | Framework web (MVT, ORM, autenticación, admin) |
| SQLite | Base de datos local |
| Pillow 13 | Validación y manejo de imágenes |
| django-widget-tweaks 1.5 | Estilos en los campos de formulario |
| HTML, CSS y JavaScript | Plantillas de Django, hoja de estilos propia y avisos flotantes |
| PWA (manifest + service worker) | Aplicación móvil instalable fuera de las tiendas |

## Estructura del proyecto

```
crud/                    configuración (settings, urls)
apps/ferreteria/
  models.py              modelos Categoria y Producto
  views.py               vistas del CRUD y del login
  api.py                 API JSON para la aplicación móvil
  forms.py               formularios
  urls.py                rutas
  admin.py               panel de administración
  templates/ferreteria/  plantillas HTML
  static/ferreteria/     CSS y JavaScript
  tests.py               pruebas automatizadas
media/productos/         fotos de ejemplo
seed_data.py             carga de datos de ejemplo
mobile-pwa/              aplicación móvil PWA (index.html, app.js, styles.css, manifest.json, sw.js)
mockups/                 capturas de las 6 vistas móviles y script que las genera
memoria/                 documentación de la propuesta (SpecKit: SPEC, PLAN, TASKS, CONTEXT)
```

## Instalación

```powershell
python -m venv venv
venv\Scripts\Activate.ps1          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python seed_data.py                # usuario admin y datos de ejemplo
python manage.py runserver
```

- Sitio web: http://127.0.0.1:8000 con usuario `admin` y clave `admin123`.
- Aplicación móvil: http://127.0.0.1:8000/movil/ (mismo usuario). En Chrome o Edge aparece la opción **Instalar aplicación**.

### Probar la aplicación móvil en un celular

```powershell
$env:DJANGO_ALLOWED_HOSTS="127.0.0.1,localhost,192.168.1.50"   # IP del PC en la red local
python manage.py runserver 0.0.0.0:8000
```

Abrir `http://192.168.1.50:8000/movil/` en el celular. Por HTTP la app funciona, pero el navegador solo permite
instalarla como PWA completa (con service worker) en `localhost` o con HTTPS.

## Aplicación móvil y API

| Vista móvil | Endpoint que usa |
|---|---|
| Acceso de operario | `GET/POST/DELETE /api/v1/sesion/` |
| Panel de turno y catálogo | `GET /api/v1/productos/?q=&categoria=` |
| Ficha y ajuste de stock | `GET /api/v1/productos/<id>/`, `POST /api/v1/productos/<id>/ajuste/` con `{"nuevo_stock": n}` o `{"delta": n}` |
| Preventa y comprobante | `POST /api/v1/preventa/` con `{"items": [{"id": 1, "cantidad": 2}]}` |

- La API usa la misma sesión de Django que el sitio web y exige el token CSRF en los POST.
- Sin señal, la app muestra la última copia del catálogo y guarda los ajustes en cola; al volver la conexión los envía.
- La preventa valida el stock, calcula subtotal, IVA (19 %) y total en el servidor y se guarda con un folio correlativo.
  El comprobante trae un código QR con el folio. En caja se busca en el panel de administración (Preventas) y se marca como pagada.
  La preventa no descuenta stock.
- Abierta como archivo (sin servidor), la app usa datos de demostración: así se generan los mockups (`mockups/generar_mockups.py`).

## Pruebas

```powershell
python manage.py test apps.ferreteria.tests
```

## Funcionalidades

- CRUD de productos (con foto) y de categorías.
- Búsqueda, filtro por categoría e indicadores de stock crítico y agotado.
- Inicio de sesión obligatorio y panel de administración.
- Aplicación móvil PWA: catálogo, ajuste de stock con modo sin conexión y preventa guardada con folio y código QR.

## Cambios

Ver [CHANGELOG.md](CHANGELOG.md).
