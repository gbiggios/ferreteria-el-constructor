# ES4 — Prototipo híbrido y despliegue en la nube (Semana 11)

## 1. Qué pide la evaluación

- Instrucciones: `APTC106_s11_entregable7.docx`; rúbrica: `APTC106_s11_rubrica7.pdf`.
- Construir un prototipo con un **framework de desarrollo híbrido iOS/Android**, **desplegarlo** (web/móvil, en la nube),
  integrar el informe de la semana 10 y documentar todo en un informe de cierre con **análisis post mortem**.
- Informe Word, máximo 8 páginas carta con portada y bibliografía APA, Calibri/Arial 11, interlineado 1,15.
  Nombre: `itso001_s11grupo6.docx`.

| Criterio | Peso | Cómo se cubre |
|---|---|---|
| Funcionamiento mínimo viable | 40 % | 68 pruebas automatizadas + prueba de punta a punta en navegador y en el celular; README fiel al sistema |
| Despliegue según diseño | 25 % | Capacitor 8 (Android + iOS) y despliegue en PythonAnywhere con HTTPS |
| Conclusiones | 15 % | Nivel de logro por objetivo, integración de la propuesta de mejora (semana 10), acción futura |
| Análisis crítico | 10 % | Porqué de cada decisión (abajo) |
| Portada, índice, introducción | 10 % | Motivación, objetivos del proyecto y del informe, estructura |

## 2. Propuesta de mejora de la semana 10

No hubo un documento aparte de la semana 10: se toma como propuesta de mejora la lista de limitaciones y acción futura
con que cerró el informe de la ES3 (sección 6.3 y 6.4). Estado en la ES4:

| Mejora propuesta (ES3) | Estado ES4 |
|---|---|
| Descontar el stock al pagar la preventa en caja | Hecho: vista `/caja/` + `Preventa.pagar()` transaccional |
| Separar perfiles de mesón y bodega con grupos de Django | Hecho: Bodega, Mesón y Caja (`roles.py`, migración 0005) |
| Publicar el servidor con HTTPS para usar la app desde otros equipos | Hecho: PythonAnywhere, HTTPS forzado |
| Probar con el personal y medir tiempos de atención | Pendiente (no hay operarios reales en el curso) |
| Escaneo óptico, notificaciones push, pago en terreno | Fuera de alcance; quedan como acción futura |

## 3. Decisiones (análisis crítico)

| # | Decisión | Por qué | Alternativa descartada |
|---|---|---|---|
| D1 | **Capacitor** como framework híbrido | Reutiliza el 100 % del código de la PWA de la ES3 y genera proyectos nativos Android e iOS; no hay que reescribir la interfaz | Ionic con Angular/React o Flutter: obligaban a reescribir las 6 vistas; React Native, lo mismo |
| D2 | La interfaz va **dentro** de la app y los datos vienen de la API en la nube | La app abre sin señal (bodegas con mala cobertura). La documentación de Capacitor indica que `server.url` (cargar la página remota) es solo para desarrollo | `server.url` apuntando a `/movil/`: más simple, pero no apto para producción y sin arranque offline |
| D3 | Login de la app por **token** (`Authorization: Bearer` = clave de sesión de Django) | La app nativa corre en otro origen (`https://localhost`): la cookie de sesión y el token CSRF no viajan. Usar la sesión como token evita un modelo nuevo y hereda vencimiento e invalidación al cerrar sesión | JWT o Django REST Framework: más dependencias para el mismo resultado |
| D4 | **CapacitorHttp** en vez de abrir CORS | Las peticiones salen por la capa nativa; la API no expone CORS a ningún origen. Esto además sostiene que los encabezados `Authorization`/`X-Cliente-App` no puedan llegar desde un sitio ajeno, por lo que esas peticiones no necesitan CSRF | `django-cors-headers`: abre la API a orígenes que habría que controlar |
| D5 | Cobro **transaccional** con `select_for_update` | Dos cajas no pueden cobrar la misma preventa ni dejar stock negativo; si falta un insumo no se descuenta nada | Descontar en el admin con `list_editable` (lo que había en la ES3): se saltaba el descuento |
| D6 | Perfiles con **grupos de Django**, creados en una migración | Existen en cualquier base (producción, pruebas) sin depender del script de datos; se administran desde el admin | Campo "rol" en un perfil de usuario: duplica lo que Django ya trae |
| D7 | **PythonAnywhere** como nube | Plan gratuito con HTTPS, Django y SQLite persistente; se configura por API desde un script | Render/Railway: el plan gratuito borra el disco (SQLite) o duerme; AWS: costo y más configuración para un prototipo |
| D8 | **WhiteNoise** para estáticos y `.env` para la configuración | El sitio funciona igual en cualquier hosting sin configurar un servidor web; los secretos no van a git | Mapear estáticos a mano en cada hosting |

## 4. Post mortem (para el informe)

**Qué salió bien**
- La arquitectura de la ES3 (API separada de las vistas) permitió sumar un tercer cliente (app nativa) cambiando solo la autenticación.
- El código móvil es uno solo para la PWA, Android e iOS.
- Las pruebas automatizadas pasaron de 45 a 68 y detectaron el caso de líneas repetidas de un mismo producto en una preventa.

**Qué salió mal o costó**
- La ES3 dejó una falla de diseño: en el admin se podía marcar una preventa como pagada sin descontar stock. Se corrigió dejando el estado de solo lectura y moviendo el cobro a la caja.
- La primera idea para la app (cargar `/movil/` remoto con `server.url`) resultó desaconsejada por la documentación de Capacitor; hubo que rediseñar la autenticación para la app nativa.
- La PWA dibujaba un marco de teléfono pensado para los mockups, que en un teléfono real se veía como "un teléfono dentro de otro". Se agregó un modo de pantalla completa.
- La app iOS no se puede compilar en Windows: queda generado el proyecto Xcode, sin probar en un iPhone.

**Lecciones**
- Leer la documentación del framework antes de elegir la forma de integrarlo (D2).
- Toda regla de negocio que mueve stock debe estar en un único lugar del modelo y cubierta por pruebas, no en la interfaz.
- Probar en el dispositivo real temprano: los mockups no muestran los problemas de pantalla completa.

## 5. Limitaciones conocidas

- SQLite: suficiente para el prototipo, bloquea con muchas escrituras simultáneas (pasar a PostgreSQL al crecer).
- Plan gratuito de PythonAnywhere: hay que renovar la app web cada 3 meses y la salida a internet está limitada a una lista blanca.
- Sin pruebas con operarios reales: la ergonomía y los tiempos de atención no están medidos.
