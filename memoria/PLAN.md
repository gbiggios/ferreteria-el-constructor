# PLAN TÉCNICO Y ARQUITECTURA (PLAN.md) - SpecKit

## 1. Decisiones Arquitectónicas Relevantes (ADRs)

### ADR-01: Arquitectura de Integración Móvil-Web Desacoplada
- **Contexto:** En ES2 se implementó un sistema Django clásico con patrón MVT (*Model-View-Template*). Para dar soporte a la operativa móvil en bodega y mesón (mejora de Semana 8), se requiere movilidad e interfaces táctiles ligeras.
- **Decisión:** Extender el backend Django existente incorporando una capa de endpoints API REST (formato JSON) que conviva con la base de datos relacional SQLite/PostgreSQL, mientras que el cliente móvil opera como una capa frontend *mobile-first* desacoplada.
- **Consecuencias:** Permite que cualquier dispositivo móvil acceda a la misma fuente de verdad de inventario en tiempo real sin duplicar la lógica de negocio ni las validaciones del modelo.

### ADR-02: Estrategia de Distribución Directa fuera de Tiendas (PWA)
- **Contexto:** El indicador de logro 3.2 exige "Crear un aplicativo distribuible de manera directa fuera de una tienda de aplicaciones".
- **Decisión:** Implementar la solución móvil bajo el estándar **Progressive Web App (PWA)**, complementada con empaquetado opcional de instalación directa (APK / TWA mediante herramientas de despliegue directo).
- **Justificación:**
  1. **Independencia de tiendas:** No requiere publicación ni pago de licencias de desarrollador en Google Play Store ni Apple App Store.
  2. **Instalación directa (Sideloading web):** El usuario ingresa a la URL y con un solo toque selecciona *"Instalar Ferretería Móvil"*, creando un icono nativo en la pantalla de inicio con ventana dedicada independiente del navegador.
  3. **Capacidad Offline:** Mediante `sw.js` (Service Worker) y `manifest.json`, los activos estáticos y los datos de catálogo se almacenan en caché local para operar incluso ante caídas de señal en galpones ferreteros.
  4. **Distribución corporativa inmediata:** Cualquier cambio en la plataforma se despliega instantáneamente a todos los dispositivos de la ferretería sin esperar aprobaciones de terceros.

### ADR-03: Repositorio GitHub y Estructura del MVP
- **Contexto:** La rúbrica asigna 15% al despliegue en GitHub con commit inicial respetando los requerimientos de la propuesta.
- **Decisión:** Crear y configurar un repositorio público en GitHub con:
  - Estructura limpia de directorios:
    - `/backend`: Núcleo Django con modelos de Ferretería, APIs REST y semillas de datos.
    - `/mobile-app`: Interfaz móvil PWA (HTML5, CSS3 táctil, JS, manifest, service worker).
    - `/mockups`: Archivos vectoriales y capturas de alta definición de las vistas de navegación.
    - `/docs`: Especificaciones técnicas, diagramas y memorias de ingeniería.
  - `README.md` exhaustivo y profesional con badges, guía de instalación local, diagrama de arquitectura y capturas del MVP.
  - Commit inicial bien estructurado y trazable.

---

## 2. Plan de Diseño de Mockups y Flujo Táctil
- **Herramienta y formato:** Renderizado de mockups en marcos de smartphone modernos (resolución nítida 390x844 px, estilo iPhone/Android ergonómico).
- **Paleta visual:** Tonos industriales ferreteros (Azul marino institucional `#1E3A8A`, Naranja industrial `#EA580C`, Gris neutro `#F3F4F6`, Blanco y alertas semáforo).
- **Flujo de pantallas:**
  1. Pantalla 1: Acceso de Operario (Login).
  2. Pantalla 2: Panel de Control (Dashboard móvil).
  3. Pantalla 3: Catálogo interactivo con filtrado y buscador.
  4. Pantalla 4: Detalle técnico de producto y ajuste de stock.
  5. Pantalla 5: Preventa móvil para mesón.
  6. Pantalla 6: Notificación de confirmación y estado de sincronización.

---

## 3. Plan de Redacción del Informe Word (Control Estricto de 8 Páginas)

Para obtener el 100% en todos los criterios de la rúbrica y respetar el límite formal de máximo 8 páginas:

| N° Página | Sección Oficial | Contenido Específico según Rúbrica y Plantilla | Criterio Rúbrica Asociado |
| :---: | :--- | :--- | :--- |
| **Pág. 1** | **Portada Institucional** | Logotipo UNAB, datos de asignatura (APTC106), título oficial de la Sumativa 3, profesor Jerry Peña Morales, integrantes del Grupo 6 y fecha. | Portada, índice e introducción (10%) |
| **Pág. 2** | **Índice Paginado e Introducción** | Índice de materias con número de página exacto. Inicio de Introducción: motivación del caso ferretero, contexto comercial y operativo. | Portada, índice e introducción (10%) |
| **Pág. 3** | **Introducción (cont.) y Análisis Crítico** | Objetivos del proyecto, objetivos de este informe y estructura del documento. Sección 2: Análisis crítico de las decisiones de diseño y mejoras respecto a ES1, ES2 y Semana 8. | Portada, índice e intro (10%) + Análisis crítico (10%) |
| **Pág. 4** | **Propuesta de Arquitectura e Integración Móvil/Web** | Modelo de arquitectura en capas, justificación de API REST, distribución directa PWA fuera de tiendas (Indicador 3.2), resiliencia offline y diagrama de integración. | Análisis crítico (10%) + Funcionamiento Mínimo Viable (15%) |
| **Pág. 5** | **Funcionamiento Mínimo Viable (MVP) y Despliegue en GitHub** | Detalle de componentes funcionales del MVP, enlace público al repositorio de GitHub, estructura de carpetas y evidencia del primer commit. | Despliegue Git (15%) + Funcionamiento Mínimo Viable (15%) |
| **Pág. 6** | **Mockups del Aplicativo Móvil y Flujo de Navegación (Parte 1)** | Vistas de Acceso (Login), Panel de Operario y Catálogo Táctil con buscador y filtros de insumos. Explicación de usabilidad ergonómica. | Mockups (30%) |
| **Pág. 7** | **Mockups del Aplicativo Móvil (Parte 2) y Conclusiones Críticas** | Vistas de Ficha de Stock, Preventa de Mesón y Confirmación. Sección Conclusiones: análisis crítico de resultados, nivel de logro de objetivos e integración de mejoras de Semana 8. | Mockups (30%) + Conclusiones (20%) |
| **Pág. 8** | **Marco de Acción Futura y Referencias Bibliográficas (APA)** | Continuidad operativa, escalamiento del sistema y lista de referencias bibliográficas en formato APA 7ma edición estricto (Sommerville, Pressman, Fielding, PWA W3C, OWASP). | Conclusiones (20%) + Aspectos Formales |
