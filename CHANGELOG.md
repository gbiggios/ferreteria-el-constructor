# Changelog

## [1.4.1] — 2026-12-09

- App móvil: sin sesión ya no muestra un usuario de ejemplo ni "Cerrar sesión" en la cabecera; con sesión muestra
  el usuario y sus perfiles. La sucursal, el PIN de turno y el turno eran solo ilustrativos de los mockups y ya no
  aparecen en el sistema real (siguen en el modo demostración).

## [1.4.0] — 2026-12-09 (ES4: app híbrida, caja y despliegue en la nube)

- **Caja** (`/caja/`): busca la preventa por folio o por su QR y registra el pago. Al pagar se descuenta el stock de
  todas las líneas en una transacción (`Preventa.pagar`), con bloqueo de filas para que dos cajas no cobren lo mismo;
  si algún insumo ya no alcanza, no se descuenta nada. También se puede anular. Migración `0005`: cajero y fecha de cierre.
- En el panel de administración las preventas pasan a solo lectura: cambiar el estado ahí se saltaba el descuento de stock.
- **Perfiles** Bodega, Mesón y Caja (grupos de Django creados por la migración `0005`, `roles.py`): el CRUD de insumos y
  categorías es de Bodega, el ajuste de stock por API de Bodega, la preventa de Mesón y la caja de Caja. La API responde
  403 y la app oculta lo que el perfil no puede hacer. `seed_data.py` crea un usuario por perfil.
- **App híbrida Android/iOS** con Capacitor 8 (`mobile-app/`): empaqueta la PWA y consume la API en la nube. Login por
  token (`Authorization: Bearer`, la clave de sesión de Django) sin cookies ni CSRF; peticiones por `CapacitorHttp`.
  Íconos y pantalla de inicio generados desde el ícono de la PWA.
- La app móvil tiene botón para cerrar sesión y, en un teléfono real, ocupa la pantalla completa sin el marco de mockup.
- **Producción**: `.env` opcional, `SECRET_KEY` obligatoria con `DEBUG=0`, cookies seguras, redirección a HTTPS,
  `CSRF_TRUSTED_ORIGINS`, WhiteNoise para los estáticos y fotos servidas también en producción.
- **Despliegue en PythonAnywhere** con `deploy/pythonanywhere.sh` (instala, configura y recarga; sirve para actualizar).
- Pruebas automatizadas: de 45 a 68.

## [1.3.0] — 2026-12-01 (ES3: preventas guardadas)

- Modelos `Preventa` y `PreventaItem` (migración `0004_preventas`): la preventa del mesón se guarda con folio correlativo (`PRE-00001`), vendedor, montos y el precio de cada línea al momento de la venta.
- El comprobante muestra un código QR real con el folio, generado por el servidor en SVG (nueva dependencia `qrcode`).
- Las preventas se revisan en el panel de administración: búsqueda por folio y cambio de estado (pendiente, pagada, anulada).
- Se quitó el texto "Reserva válida por 30 minutos" del comprobante: la preventa no aparta stock.
- Pruebas automatizadas: de 43 a 45.

## [1.2.0] — 2026-12-01 (ES3: integración móvil/web)

- Aplicación móvil PWA en `mobile-pwa/` (6 vistas: acceso, panel de turno, catálogo, ficha y ajuste de stock, preventa y comprobante), instalable desde el navegador sin tienda de aplicaciones.
- API JSON en `/api/v1/` (`apps/ferreteria/api.py`): sesión, catálogo, ficha, ajuste de stock y preventa. Usa la misma sesión de Django y exige token CSRF.
- La PWA se sirve en `/movil/` desde el mismo servidor, guarda una copia del catálogo para consultar sin señal y deja en cola los ajustes hechos sin conexión.
- Mockups de las 6 vistas en `mockups/` y documentación de la propuesta en `memoria/`.
- `ALLOWED_HOSTS` configurable por variable de entorno para probar desde un celular.
- Pruebas automatizadas: de 35 a 43.

## [1.1.0] — 2026-11-07

- CRUD completo de categorías; no se puede eliminar una categoría con productos.
- Mensajes flotantes de confirmación y error.
- Regla de stock crítico centralizada en el modelo.
- Login con retorno seguro a la página pedida, cierre de sesión por POST y panel de administración solo para staff.
- "Familia" renombrado a "Categoría".
- Limpieza de código y configuración; `check` sin advertencias.
- Pruebas automatizadas: de 16 a 35.

## [1.0.0] — 2026-11-05

- Adaptación del ejemplo `simple-crud-django` a la ferretería: productos y categorías.
- Corrección de defectos del ejemplo: borrado por GET, `objects.get()`, imagen al editar, borrado en cascada, `requierements.txt`, clave secreta en el código y zona horaria.
- Búsqueda, filtro por categoría e indicadores de stock.
- Validaciones de precio, stock y SKU único.
- 16 pruebas automatizadas.

## Pendiente

- Probar la app con operarios reales y medir los tiempos de atención.
- Compilar y firmar la app iOS (requiere macOS y cuenta de Apple Developer).
- Base de datos PostgreSQL si crece el número de usuarios simultáneos (SQLite bloquea en escrituras concurrentes).
- SKU y nombre de categoría únicos sin distinguir mayúsculas.
- Borrar del disco las fotos reemplazadas.
- Pasar los estilos en línea a la hoja de estilos.
