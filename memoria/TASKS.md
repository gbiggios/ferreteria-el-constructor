# REGISTRO DE TAREAS Y SEGUIMIENTO (TASKS.md) - SpecKit

## Fase 1: Alineación, Lectura de Rúbrica y Memoria Permanente SpecKit
- [x] **T1.1:** Leer y analizar las instrucciones del trabajo (`APTC106_s9_entegable6.docx`) y la rúbrica oficial (`APTC106_s9_rubrica6.pdf`).
- [x] **T1.2:** Crear la carpeta `/memoria` como memoria permanente del proyecto.
- [x] **T1.3:** Redactar `CONSTITUTION.md` con guardrails inmutables, criterios de rúbrica y restricciones formales UNAB.
- [x] **T1.4:** Redactar `SPEC.md` con especificación técnica, requerimientos funcionales móviles (RF-M), no funcionales (RNF-M) e integración con ES2/Semana 8.
- [x] **T1.5:** Redactar `PLAN.md` con decisiones arquitectónicas (ADRs), estrategia de distribución directa fuera de tiendas (PWA) y plan de 8 páginas del informe Word.
- [x] **T1.6:** Inicializar `CONTEXT.md` como bitácora de estado vivo del proyecto.

---

## Fase 2: Diseño de Mockups del Aplicativo Móvil y Flujo de Navegación (30% Rúbrica)
- [x] **T2.1:** Diseñar las 6 pantallas móviles de alta fidelidad:
  - Vista 1: Login / Acceso de Operador Móvil (`captura1_login_movil.png`).
  - Vista 2: Dashboard principal del Operador con accesos rápidos (`captura2_dashboard_movil.png`).
  - Vista 3: Catálogo interactivo móvil con barra de búsqueda rápida y filtros por categoría (`captura3_catalogo_movil.png`).
  - Vista 4: Ficha técnica de producto y ajuste rápido de inventario en terreno (`captura4_detalle_stock_movil.png`).
  - Vista 5: Preventa móvil y carrito ágil para mesón de atención (`captura5_preventa_meson_movil.png`).
  - Vista 6: Confirmación de operación con código de preventa y estado de sincronización (`captura6_confirmacion_qr_movil.png`).
- [x] **T2.2:** Generar las imágenes y diagramas de navegación en alta resolución para su inclusión en el informe Word (generados con Playwright y Edge a 2x densidad).
- [x] **T2.3:** Documentar la justificación ergonómica, patrones de interacción táctil y flujo de usuario para el informe.

---

## Fase 3: Arquitectura del MVP, Integración Móvil/Web y Distribución Directa (30% Rúbrica: 15% MVP + 15% Despliegue Git)
- [x] **T3.1:** Estructurar el MVP móvil distribuible directamente fuera de tiendas (arquitectura PWA: `manifest.json`, `sw.js`, interfaz responsive touch-first).
- [x] **T3.2:** Integrar con la lógica del catálogo ferretero (Backend Django ES2) para consulta y actualización de stock vía API REST JSON (`/api/v1/productos/`, `/api/v1/productos/:id/ajuste/`).
- [x] **T3.3:** Configurar y validar el repositorio público en GitHub (`https://github.com/gbiggios/ferreteria-el-constructor`) con estructura limpia (`/backend`, `/mobile-pwa`, `/mockups`, `/memoria`).
- [x] **T3.4:** Realizar y verificar el commit inicial respetando los requerimientos de la propuesta con un `README.md` exhaustivo y profesional.

---

## Fase 4: Redacción y Generación Automatizada del Informe Word Oficial (40% Rúbrica)
- [x] **T4.1:** Desarrollar el script de generación del informe Word (`generar_informe_word.py`) basado en la plantilla institucional de la universidad (`APTC106_s9_entegable6.docx`).
- [x] **T4.2:** Redactar la Portada formal, Índice de contenidos e Introducción completa (motivación, objetivos del proyecto y del informe, estructura del documento).
- [x] **T4.3:** Redactar el Análisis Crítico fundamentando todas las decisiones de diseño arquitectónico y las mejoras respecto a ES1, ES2 y Semana 8.
- [x] **T4.4:** Documentar la propuesta de integración móvil/web, distribución directa fuera de tiendas (PWA) y el funcionamiento mínimo viable (MVP).
- [x] **T4.5:** Incrustar los mockups de alta calidad con sus respectivas fichas técnicas y explicaciones del flujo de navegación táctil.
- [x] **T4.6:** Redactar las Conclusiones críticas con nivel de logro de objetivos, integración explícita de mejoras de Semana 8 y marco de acción futura.
- [x] **T4.7:** Compilar las Referencias Bibliográficas en formato APA 7ma edición estricto.

---

## Fase 5: Validación, Control de Calidad y Cierre de Entrega
- [x] **T5.1:** Validar el conteo de páginas: garantizar exactamente 8 páginas tamaño carta mediante automatización de Word COM (`d.ComputeStatistics(2) == 8`).
- [x] **T5.2:** Cotejar la lista de verificación contra la rúbrica al 100% (Análisis crítico, Portada/Índice/Intro, Conclusiones, Git/Commit, MVP, Mockups).
- [x] **T5.3:** Validar aspectos formales del archivo: nombre normado (`itso001_s9grupo6.docx`), sin caracteres no permitidos, márgenes, interlineado 1,15 y tipografía Calibri 11 pt.
