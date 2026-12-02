# Changelog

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

- Descontar el stock al marcar una preventa como pagada en caja.
- Roles por perfil (mesón, bodega) con grupos de Django.
- Servir la PWA con HTTPS en producción (requisito para instalarla desde otro equipo).
- SKU y nombre de categoría únicos sin distinguir mayúsculas.
- Borrar del disco las fotos reemplazadas.
- Pasar los estilos en línea a la hoja de estilos.
