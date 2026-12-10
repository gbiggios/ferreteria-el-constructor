# Ferretería "El Constructor" — Inventario, app móvil y caja

Sistema web para gestionar los productos y categorías de una ferretería: stock, precios, búsqueda e indicadores de reposición,
con una aplicación móvil para mesón y bodega conectada al mismo inventario por una API JSON, y una caja que cobra las preventas.
La aplicación móvil existe como PWA (se instala desde el navegador) y como app híbrida Android/iOS hecha con Capacitor.
Basado en el ejemplo `simple-crud-django`. Grupo 6 — APTC106 Taller de Desarrollo Web y Móvil (UNAB).

**Despliegue en la nube (ES4):** https://gbiggios.pythonanywhere.com — ver [Despliegue](#despliegue-en-pythonanywhere).

## Tecnologías

| Tecnología | Uso |
|---|---|
| Python 3.12+ | Lenguaje |
| Django 6.1 | Framework web (MVT, ORM, autenticación, admin) |
| SQLite | Base de datos |
| Pillow 13 / qrcode 8 | Imágenes de productos y código QR del comprobante |
| django-widget-tweaks 1.5 | Estilos en los campos de formulario |
| WhiteNoise 6 | Archivos estáticos en producción |
| HTML, CSS y JavaScript | Plantillas de Django, hoja de estilos propia y app móvil |
| PWA (manifest + service worker) | App móvil instalable desde el navegador, sin tiendas |
| Capacitor 8 | App híbrida Android/iOS con el mismo código de la PWA |
| PythonAnywhere | Hosting en la nube con HTTPS |

## Estructura del proyecto

```
crud/                    configuración (settings, urls)
apps/ferreteria/
  models.py              Categoria, Producto, Preventa (con cobro en caja) y PreventaItem
  roles.py               perfiles del personal: Bodega, Mesón y Caja
  views.py               vistas del CRUD, login y caja
  api.py                 API JSON para la app móvil (sesión o token)
  forms.py, urls.py, admin.py
  templates/             plantillas HTML
  static/ferreteria/     CSS y JavaScript
  tests.py               pruebas automatizadas
media/productos/         fotos de ejemplo
seed_data.py             datos de ejemplo y un usuario por perfil
mobile-pwa/              app móvil (index.html, app.js, styles.css, manifest.json, sw.js)
mobile-app/              proyecto Capacitor: android/, ios/, íconos y script que empaqueta mobile-pwa/
deploy/pythonanywhere.sh despliegue y actualización en PythonAnywhere
mockups/                 capturas de las 6 vistas móviles
memoria/                 documentación de la propuesta (SpecKit: SPEC, PLAN, TASKS, CONTEXT, ES4)
```

## Instalación local

```powershell
python -m venv venv
venv\Scripts\Activate.ps1          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python seed_data.py                # datos de ejemplo y usuarios
python manage.py runserver
```

- Sitio web: http://127.0.0.1:8000 · App móvil: http://127.0.0.1:8000/movil/ · Caja: http://127.0.0.1:8000/caja/

| Usuario | Clave (local) | Perfil | Qué puede hacer |
|---|---|---|---|
| `admin` | `admin123` | todos + administración | todo |
| `bodega` | `bodega2026` | Bodega | registrar y editar insumos y categorías, ajustar stock en la app |
| `meson` | `meson2026` | Mesón | armar preventas en la app |
| `caja` | `caja2026` | Caja | cobrar o anular preventas en `/caja/` |

Todos los usuarios ven el catálogo. En producción la clave de `admin` no es `admin123`: la genera el script de despliegue.

## Pruebas

```powershell
python manage.py test apps.ferreteria.tests
```

## Despliegue en PythonAnywhere

1. Crear una cuenta gratuita en https://www.pythonanywhere.com y, en *Account → API token*, generar el token.
2. Abrir una consola **Bash** y ejecutar:
   ```bash
   git clone https://github.com/gbiggios/ferreteria-el-constructor.git && bash ferreteria-el-constructor/deploy/pythonanywhere.sh
   ```
   El script crea el entorno virtual, instala las dependencias, genera `.env` (clave secreta, `DEBUG=0`, dominio),
   aplica las migraciones, carga los datos, crea la aplicación web por la API de PythonAnywhere (Python, virtualenv,
   estáticos, HTTPS obligatorio, archivo WSGI) y la recarga. Al final muestra las direcciones y la clave de `admin`.
3. Para publicar cambios: `git push` y volver a ejecutar `bash ferreteria-el-constructor/deploy/pythonanywhere.sh`.

En producción (`DJANGO_DEBUG=0`) la clave secreta es obligatoria, las cookies van solo por HTTPS, `http://` redirige
a `https://` y WhiteNoise sirve los estáticos. La cuenta gratuita exige renovar la app web cada 3 meses desde la pestaña *Web*.

## App híbrida Android/iOS (Capacitor)

**Descarga del APK:** [Release v1.4.0](https://github.com/gbiggios/ferreteria-el-constructor/releases/tag/v1.4.0). Para instalarlo, abrir el archivo en el teléfono y permitir "Instalar apps desconocidas".

La carpeta `mobile-app/` envuelve la PWA en una app nativa. La interfaz va **dentro** de la app (abre sin señal) y los
datos se piden a la API del servidor en la nube, cuya dirección está en `mobile-app/servidor.json`.

```powershell
cd mobile-app
npm install
npm run sync                       # copia mobile-pwa/ a www/ con la URL del servidor y actualiza android/ e ios/
cd android
.\gradlew.bat assembleDebug        # APK en android/app/build/outputs/apk/debug/ (requiere JDK 21 y Android SDK)
```

- iOS: `npm run abrir:ios` abre el proyecto en Xcode (requiere macOS). El proyecto usa Swift Package Manager.
- GitHub Actions (`.github/workflows/apps-nativas.yml`) compila el APK y la app iOS (simulador, sin firma, en un runner macOS)
  en cada cambio de `mobile-pwa/` o `mobile-app/`; los binarios quedan como artefactos del run.
- Íconos y pantalla de inicio: `python generar_iconos.py` los genera desde `mobile-pwa/icon-512.png`.
- La app inicia sesión con el encabezado `X-Cliente-App` y recibe un token que envía como `Authorization: Bearer`.
  Las peticiones salen por la capa HTTP nativa de Capacitor (`CapacitorHttp`), por lo que la API no necesita abrir CORS.

## Aplicación móvil y API

| Vista móvil | Endpoint que usa | Perfil |
|---|---|---|
| Acceso de operario | `GET/POST/DELETE /api/v1/sesion/` | — |
| Panel de turno y catálogo | `GET /api/v1/productos/?q=&categoria=` | cualquiera |
| Ficha y ajuste de stock | `GET /api/v1/productos/<id>/`, `POST /api/v1/productos/<id>/ajuste/` con `{"nuevo_stock": n}` o `{"delta": n}` | Bodega |
| Preventa y comprobante | `POST /api/v1/preventa/` con `{"items": [{"id": 1, "cantidad": 2}]}` | Mesón |

- La PWA del navegador usa la misma sesión de Django que el sitio web y envía el token CSRF en los POST.
  La app nativa usa el token de sesión (`Authorization: Bearer`); cerrar sesión lo invalida.
- Sin perfil para una acción, la API responde 403 y la app oculta el botón.
- Sin señal, la app muestra la última copia del catálogo y guarda los ajustes en cola; al volver la conexión los envía.
- La preventa valida el stock, calcula subtotal, IVA (19 %) y total en el servidor y se guarda con un folio correlativo
  y un código QR. No descuenta stock: eso ocurre al pagarla en caja.
- **Caja** (`/caja/`): se escribe el folio o se lee el QR con un lector USB (funciona como teclado). *Registrar pago*
  descuenta el stock de todas las líneas en una sola transacción y falla completa si algún insumo ya no alcanza.
  En el panel de administración las preventas son de solo lectura para que nadie se salte ese descuento.
- Abierta como archivo (sin servidor), la app usa datos de demostración: así se generan los mockups.

## Funcionalidades

- CRUD de productos (con foto) y de categorías, solo para el perfil Bodega.
- Búsqueda, filtro por categoría e indicadores de stock crítico y agotado.
- Perfiles Bodega, Mesón y Caja con grupos de Django.
- App móvil (PWA y Android/iOS): catálogo, ajuste de stock con modo sin conexión y preventa con folio y código QR.
- Caja: cobro de preventas con descuento de stock, o anulación.
- Despliegue en la nube con HTTPS.

## Cambios

Ver [CHANGELOG.md](CHANGELOG.md).
