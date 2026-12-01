# BITÁCORA Y MEMORIA DE ESTADO (CONTEXT.md) - SpecKit

## 1. Estado Actual del Proyecto
- **Fecha:** 2026-11-25
- **Hito Actual:** Proyecto y Entregable Oficial completados con éxito al 100%.
- **Entregable Principal:** `itso001_s9grupo6.docx` generado y verificado en exactamente 8 páginas.
- **Caso de Estudio:** Ferretería *"El Constructor"* (Continuidad integral de ES1, ES2 y ES3).
- **Equipo de Trabajo (Grupo 6):**
  - María Muena
  - Giovanni Biggio
  - Saúl Millar
  - Mauricio Gutiérrez
- **Asignatura:** Taller de Desarrollo Web y Móvil (APTC106) - UNAB Online.
- **Profesor:** Jerry Jesús Peña Morales.
- **Acción en Curso:** Entrega de informe, prototipo y evidencia al usuario.

---

## 2. Bitácora de Decisiones y Consultas

| Fecha | Tipo | Descripción de la Decisión / Hallazgo | Estado |
| :--- | :--- | :--- | :--- |
| 2026-11-25 | Metodología | Adopción de la metodología Spec-Kit (Spec-Driven Development) con memoria permanente en `/memoria`. | Aprobado |
| 2026-11-25 | Caso Base | Continuidad directa con el caso Ferretería "El Constructor" desarrollado en ES1 y ES2. | Confirmado |
| 2026-11-25 | Distribución Móvil | Cumplimiento de Indicador 3.2 ("distribuible fuera de tiendas") mediante arquitectura Progressive Web App (PWA) instalable directamente vía web (sideloading corporativo sin intermediación de tiendas). | Definido |
| 2026-11-25 | Integración | Arquitectura híbrida desacoplada: Backend Django (API REST de Catálogo/Inventario) + Frontend móvil táctil PWA con soporte offline básico. | Definido |
| 2026-11-25 | Ajuste de Identidad | Reemplazados todos los emojis por iconos vectoriales SVG de uso libre (Lucide) y fotos reales del catálogo en `/mobile-pwa/img`. Alineación estricta con la identidad visual oficial de ES2 (`el-constructor.css`, rojo corporativo `#dc2626`, tinta `#0f172a`, Inter). | Completado |
| 2026-11-25 | Enfoque de Rúbrica | Ratificado el enfoque del proyecto: no es reemplazar todo por una app móvil, sino una **propuesta de integración móvil/web** (la plataforma web Django central convive y se integra con la extensión móvil PWA para terreno). | Confirmado |
| 2026-11-25 | Regeneración Mockups | Regeneradas las 6 capturas en `/capturas` y `/mockups` con Playwright + Edge bajo la nueva estética oficial. | Completado |
| 2026-11-25 | Informe Oficial | Recompilado `itso001_s9grupo6.docx` validado en exactamente 8 páginas con Word COM. | Completado |

---

## 3. Notas y Hallazgos Relevantes
- **Ponderación clave en rúbrica:**
  - Mockups y propuesta móvil/web: **30%** (es el criterio más pesado). Los mockups deben ser detallados y mostrar la navegación real.
  - Conclusiones integrando mejoras de Semana 8: **20%**. Debe haber un apartado crítico explícito conectando con la propuesta previa.
  - Despliegue en GitHub con primer commit: **15%**. Requiere repositorio público funcional.
  - Funcionamiento mínimo viable (MVP): **15%**.
  - Portada, índice e introducción: **10%**.
  - Análisis crítico: **10%**.
- **Entorno del sistema:** Python 3.13 / 3.14 disponible en el equipo (`C:\Python313\python.exe`). Se cuenta con la experiencia del script de generación de informes de ES2 para garantizar formato Word impecable de 8 páginas.
