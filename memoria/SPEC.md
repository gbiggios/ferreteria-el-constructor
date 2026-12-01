# ESPECIFICACIÓN DEL PRODUCTO (SPEC.md) - SpecKit

## 1. Identificación del Sistema
- **Nombre:** Sistema de Gestión y Ventas Omnicanal para Ferretería *"El Constructor"*
- **Módulo ES3:** Aplicativo Móvil Distribuible Directamente (PWA / Mobile Web) & Integración con Backend Django
- **Semana de Entrega:** Semana 9 - Sumativa 3 (ES3)
- **Caso de Estudio:** Ferretería "El Constructor" (Continuidad de ES1 y ES2)
- **Grupo Responsable:** Grupo 6 (María Muena, Giovanni Biggio, Saúl Millar, Mauricio Gutiérrez)

---

## 2. Visión del Producto y Justificación de la Mejora (Semana 8)
En las etapas previas:
- **ES1 (Semana 3):** Se definió la arquitectura global y los casos de uso para modernizar los procesos comerciales y de inventario de la ferretería.
- **ES2 (Semana 6):** Se implementó exitosamente el CRUD central de catálogo e inventario en Django (MVT + SQLite) para personal de administración.
- **Propuesta de Mejora (Semana 8):** Se identificó el cuello de botella crítico en el mesón de atención y en las bodegas físicas de la ferretería. Los vendedores y operarios de bodega perdían tiempo valioso desplazándose hasta un terminal fijo de escritorio para verificar stock, consultar precios o ingresar despachos.
- **Alcance ES3 (Semana 9):** Diseñar y estructurar la **solución móvil distribuible directamente** (fuera de tiendas de aplicaciones comerciales) que permita a vendedores y bodegueros operar en terreno, consultar inventario en tiempo real, preparar cotizaciones y registrar ajustes de stock con navegación táctil ágil y soporte de funcionamiento sin conexión básica.

---

## 3. Indicadores de Logro de la Unidad
- **IL 3.1:** Diseñar la estructura de un aplicativo móvil enfocado en las necesidades operativas de la ferretería.
- **IL 3.2:** Crear un aplicativo distribuible de manera directa fuera de una tienda de aplicaciones (arquitectura PWA instalable con Service Worker y Manifest).
- **IL 3.3:** Crear la versión mínimamente viable (MVP) de la propuesta de software integrada al repositorio de control de versiones.

---

## 4. Requerimientos Funcionales del Aplicativo Móvil (RF-M)

- **RF-M01 (Autenticación y Perfiles de Operario):**
  - Inicio de sesión rápido para vendedores de mesón y encargados de bodega con validación de credenciales y roles.
- **RF-M02 (Catálogo Móvil y Búsqueda en Tiempo Real):**
  - Exploración visual y táctil de productos ferreteros organizada por categorías (Herramientas, Fijaciones, Pinturas, Gasfitería, etc.).
  - Búsqueda instantánea por SKU / Código de barra o nombre comercial del artículo.
- **RF-M03 (Ficha Técnica y Consulta de Stock en Bodega):**
  - Visualización del detalle del insumo: descripción técnica, precio unitario con IVA, unidad de medida (saco, metro, unidad) y unidades disponibles en bodega.
- **RF-M04 (Ajuste Rápido de Inventario en Terreno):**
  - Interfaz simplificada para que el bodeguero ingrese ajustes por recepción de mercadería, mermas o inventario físico sin requerir un PC de escritorio.
- **RF-M05 (Generador de Preventa / Carrito en Mesón):**
  - Capacidad para que el vendedor añada productos a una preventa móvil mientras acompaña al cliente en el mesón o patio de materiales, generando un código o resumen para pago en caja.
- **RF-M06 (Sincronización y Resiliencia Offline):**
  - Almacenamiento local temporal (Cache Storage / IndexedDB) de catálogo básico para permitir consultas en zonas de la bodega con baja señal Wi-Fi/móvil.

---

## 5. Requerimientos No Funcionales (RNF-M)

- **RNF-M01 (Distribución Directa / Sideloading / PWA):**
  - El aplicativo debe ser instalable directamente en el dispositivo móvil (Android / iOS / Tablet) mediante navegador web a través del estándar Progressive Web App (PWA) con `manifest.json` y `sw.js` (Service Worker), eliminando los costos, revisiones y restricciones de Google Play Store y Apple App Store.
- **RNF-M02 (Arquitectura de Integración Móvil-Web):**
  - El aplicativo móvil consume una capa de servicios API REST provista por el backend Django (`/api/v1/productos/`, `/api/v1/categorias/`, `/api/v1/ajustes/`), manteniendo desacoplada la lógica de negocio de la capa de presentación táctil.
- **RNF-M03 (Diseño Táctil y Ergonomía Móvil):**
  - Diseño *mobile-first* con áreas de toque mínimas de 48x48 px, tipografía legible bajo luz natural de patio de materiales y navegación intuitiva con barra inferior (*bottom navigation bar*).
- **RNF-M04 (Seguridad y Trazabilidad):**
  - Comunicación cifrada HTTPS y tokens de autenticación para asegurar que solo personal autorizado modifique el stock ferretero.

---

## 6. Especificación de Vistas y Flujo de Navegación del Mockup

1. **Vista 01 - Login / Acceso de Operador Móvil:**
   - Logotipo de Ferretería El Constructor, campos de usuario/RUT, contraseña, botón de ingreso biométrico/PIN rápido y selector de sucursal/bodega.
2. **Vista 02 - Dashboard Principal del Operador:**
   - Resumen rápido del turno, accesos directos táctiles a: *Buscar Insumo*, *Ajuste de Stock*, *Nueva Preventa*, *Alertas de Stock Bajo*.
3. **Vista 03 - Catálogo Móvil y Filtros:**
   - Buscador superior tipo barra interactiva, carrusel de categorías ferreteras con iconos táctiles y tarjetas de producto con indicador visual de semáforo de stock (Verde: >10, Amarillo: <10, Rojo: Agotado).
4. **Vista 04 - Ficha de Detalle y Ajuste Rápido de Stock:**
   - Fotografía del producto, SKU, precio unitario, desglose de stock por bodega, y controles `+` / `-` rápidos para recepción o ajuste en terreno.
5. **Vista 05 - Carrito de Preventa en Mesón:**
   - Listado de productos seleccionados para el cliente, cálculo automático de subtotal, IVA y total en CLP, y botón de confirmación de preventa.
6. **Vista 06 - Confirmación de Operación y Estado de Sincronización:**
   - Notificación de éxito con código QR de la preventa para caja y badge de estado de conexión ("En línea / Sincronizado").
