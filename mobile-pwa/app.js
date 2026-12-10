// ==========================================================================
// APLICACIÓN PWA MÓVIL - FERRETERÍA "EL CONSTRUCTOR"
// Identidad visual oficial ES1/ES2 - Sin emojis, fotos reales y SVG
// ==========================================================================

// Datos de demostración: solo se usan si la PWA se abre sin el servidor Django
// (por ejemplo, como archivo local para generar los mockups).
const PRODUCTOS_DEMO = [
  {
    id: 1,
    codigo: "POL-ES-01",
    nombre: "Cemento Especial 25 kg Melón",
    categoria: "Materiales Básicos y Obra Gruesa",
    precio: 6490,
    stock: 48,
    unidad: "Saco",
    ubicacion: "Patio Techado - Zona Cemento",
    foto: "img/pol-es-01.jpg",
    descripcion: "Cemento de alta resistencia para hormigón y pegado de ladrillos en obra general."
  },
  {
    id: 2,
    codigo: "ARI-GR-25",
    nombre: "Arena Gruesa Seleccionada 25 kg",
    categoria: "Materiales Básicos y Obra Gruesa",
    precio: 2500,
    stock: 40,
    unidad: "Saco",
    ubicacion: "Patio Techado - Pallet 3",
    foto: "img/ari-gr-25.jpg",
    descripcion: "Arena limpia harneada lista para mezclas de mortero y afinados de piso."
  },
  {
    id: 3,
    codigo: "HER-TAL-18V",
    nombre: "Taladro Percutor Inalámbrico 18V Bosch",
    categoria: "Herramientas y Maquinaria",
    precio: 129990,
    stock: 8,
    unidad: "Unidad",
    ubicacion: "Vitrina Seguridad Mesón",
    foto: "img/her-tal-18v.jpg",
    descripcion: "Mandril 13mm, 2 baterías de litio y maletín de transporte para trabajo pesado."
  },
  {
    id: 4,
    codigo: "PIN-LAT-01",
    nombre: "Látex Interior Blanco Mate 1 Galón",
    categoria: "Pinturas y Adhesivos",
    precio: 18990,
    stock: 12,
    unidad: "Galón",
    ubicacion: "Pasillo 4 - Estante B",
    foto: "img/pin-lat-01.jpg",
    descripcion: "Pintura lavable antihongos para muros interiores y cielos rasos."
  },
  {
    id: 5,
    codigo: "PIN-ESM-04",
    nombre: "Esmalte al Agua Satinado 1 Galón",
    categoria: "Pinturas y Adhesivos",
    precio: 24990,
    stock: 4,
    unidad: "Galón",
    ubicacion: "Pasillo 4 - Estante C",
    foto: "img/pin-esm-04.jpg",
    descripcion: "Alta durabilidad y lavabilidad para zonas húmedas (baños y cocinas)."
  },
  {
    id: 6,
    codigo: "FIJ-TAR-100",
    nombre: "Kit Tarugos y Tornillos 100 piezas",
    categoria: "Fijaciones y Tornillería",
    precio: 9990,
    stock: 35,
    unidad: "Caja",
    ubicacion: "Mesón Central - Gaveta 12",
    foto: "img/fij-tar-100.jpg",
    descripcion: "Juego surtido de tarugos plásticos Nº 6 y 8 con tornillos cincados correspondientes."
  },
  {
    id: 7,
    codigo: "ELE-DIS-16A",
    nombre: "Disyuntor Termomagnético 1P 16A Legrand",
    categoria: "Electricidad e Iluminación",
    precio: 4590,
    stock: 28,
    unidad: "Unidad",
    ubicacion: "Pasillo 1 - Vitrina Eléctrica",
    foto: "img/ele-dis-16a.jpg",
    descripcion: "Interruptor automático monofásico curva C 16A para tablero domiciliario."
  },
  {
    id: 8,
    codigo: "GAS-TUB-110",
    nombre: "Tubo Sanitario PVC 110 mm x 6 m",
    categoria: "Gasfitería y Tuberías",
    precio: 14990,
    stock: 0,
    unidad: "Tira",
    ubicacion: "Patio Exterior - Racks Tuberías",
    foto: "img/gas-tub-110.jpg",
    descripcion: "Tubería sanitaria PVC blanca para desagüe domiciliario y alcantarillado."
  }
];

// Tres formas de correr el mismo código:
// - App Android/iOS (Capacitor, ES4): la interfaz va dentro de la app y la API está en el servidor de la nube,
//   cuya dirección deja mobile-app/preparar-www.mjs en window.EL_CONSTRUCTOR_SERVIDOR.
// - PWA servida por Django (https://.../movil/): API en el mismo servidor.
// - Abierta como archivo, sin servidor: datos de demostración (así se generan los mockups).
const ES_APP_NATIVA = !!(window.Capacitor && window.Capacitor.isNativePlatform && window.Capacitor.isNativePlatform());
const SERVIDOR = ES_APP_NATIVA ? (window.EL_CONSTRUCTOR_SERVIDOR || "") : "";
const API_BASE = ES_APP_NATIVA ? SERVIDOR + "/api/v1" : (location.protocol.startsWith("http") ? "/api/v1" : null);
const CLAVE_TOKEN = "ec-token";                   // token de sesión de la app nativa (no usa cookies)
const CLAVE_CATALOGO = "ec-catalogo";             // última copia del catálogo, para consultar sin señal
const CLAVE_PENDIENTES = "ec-ajustes-pendientes"; // ajustes hechos sin señal, por enviar
const CLAVE_PREVENTAS = "ec-preventas-hoy";
const CLAVE_USUARIO = "ec-usuario";               // último usuario: sin señal se trabaja con sus mismos perfiles

// Estado global de la aplicación móvil
const state = {
  currentView: "dashboard",
  modoDemo: !API_BASE,
  usuario: null,
  productos: API_BASE ? [] : PRODUCTOS_DEMO,
  categorias: [],
  selectedProduct: null,
  cart: [],
  tempStock: 0,
  selectedCategory: "Todas las familias",
  searchQuery: ""
};

if (state.modoDemo) {
  // Carro de ejemplo para la vista de mockup de preventa
  state.selectedProduct = PRODUCTOS_DEMO[2];
  state.tempStock = PRODUCTOS_DEMO[2].stock;
  state.cart = [
    { producto: PRODUCTOS_DEMO[0], cantidad: 4 },
    { producto: PRODUCTOS_DEMO[2], cantidad: 1 },
    { producto: PRODUCTOS_DEMO[5], cantidad: 2 }
  ];
}

// Formateador de moneda oficial CLP
function formatCLP(val) {
  return "$ " + val.toLocaleString("es-CL");
}

function leerLocal(clave, porDefecto) {
  try {
    const valor = localStorage.getItem(clave);
    return valor ? JSON.parse(valor) : porDefecto;
  } catch (e) {
    return porDefecto;
  }
}

function guardarLocal(clave, valor) {
  try {
    localStorage.setItem(clave, JSON.stringify(valor));
  } catch (e) { /* sin almacenamiento local: la app sigue funcionando en línea */ }
}

// ---------------------------------------------------------------------------
// Comunicación con la API Django (misma sesión y token CSRF que el sitio web)
// ---------------------------------------------------------------------------
function leerCookie(nombre) {
  const par = document.cookie.split("; ").find((c) => c.startsWith(nombre + "="));
  return par ? decodeURIComponent(par.split("=")[1]) : "";
}

async function api(ruta, opciones = {}) {
  const headers = { "Content-Type": "application/json" };
  if (ES_APP_NATIVA) {
    // La app se identifica con su token; al iniciar sesión pide uno con X-Cliente-App
    const token = leerLocal(CLAVE_TOKEN, "");
    if (token) headers["Authorization"] = "Bearer " + token;
    headers["X-Cliente-App"] = "capacitor";
  } else {
    headers["X-CSRFToken"] = leerCookie("csrftoken");
  }
  const resp = await fetch(API_BASE + ruta, {
    method: opciones.method || "GET",
    credentials: "same-origin",
    headers,
    body: opciones.body ? JSON.stringify(opciones.body) : undefined
  });
  const datos = await resp.json().catch(() => ({}));
  if (!resp.ok) {
    const error = new Error(datos.message || `Error ${resp.status}`);
    error.status = resp.status;
    throw error;
  }
  return datos;
}

// Convierte un producto de la API al formato que usan las vistas
function desdeApi(p) {
  return {
    id: p.id,
    codigo: p.codigo,
    nombre: p.nombre,
    categoria: p.categoria,
    precio: p.precio,
    stock: p.stock,
    unidad: p.unidad_medida,
    ubicacion: p.ubicacion_bodega,
    foto: p.imagen ? SERVIDOR + p.imagen : `img/${p.codigo.toLowerCase()}.jpg`,
    descripcion: p.descripcion
  };
}

async function cargarCatalogo() {
  try {
    const datos = await api("/productos/");
    state.productos = datos.productos.map(desdeApi);
    state.categorias = datos.categorias;
    guardarLocal(CLAVE_CATALOGO, { productos: state.productos, categorias: state.categorias });
  } catch (err) {
    if (err.status === 401) throw err;
    // Sin señal: se trabaja con la última copia descargada
    const copia = leerLocal(CLAVE_CATALOGO, null);
    if (copia) {
      state.productos = copia.productos;
      state.categorias = copia.categorias;
    }
  }
  aplicarPendientesAlCatalogo();
  renderCatalog();
  renderDashboard();
}

// ---------------------------------------------------------------------------
// Inicio de la aplicación y sesión
// ---------------------------------------------------------------------------
document.addEventListener("DOMContentLoaded", async () => {
  // El marco de teléfono es para los mockups; en un teléfono real o en la app nativa se usa la pantalla completa
  if (!state.modoDemo && (ES_APP_NATIVA || matchMedia("(max-width: 520px)").matches)) {
    document.body.classList.add("dispositivo");
  }
  if (!state.modoDemo) {
    document.body.classList.add("sistema-real");
    actualizarCabecera();
  }
  setupEventListeners();
  actualizarEstadoRed();

  // En la app nativa la interfaz ya viene instalada: el service worker solo hace falta en el navegador
  if ("serviceWorker" in navigator && API_BASE && !ES_APP_NATIVA) {
    navigator.serviceWorker.register("./sw.js")
      .then((reg) => console.log("[PWA] Service Worker activo:", reg.scope))
      .catch((err) => console.warn("[PWA] Error:", err));
  }

  if (state.modoDemo) {
    renderCatalog();
    renderDetail();
    renderCart();
    const viewParam = new URLSearchParams(window.location.search).get("view");
    if (viewParam) switchView(viewParam);
    return;
  }

  // Con servidor: la barra de mockups no se muestra y se parte sin datos de ejemplo
  const demoBar = document.querySelector(".demo-bar");
  if (demoBar) demoBar.style.display = "none";
  document.getElementById("login-pass").value = "";
  document.getElementById("login-user").value = "";
  renderCart();

  try {
    const sesion = await api("/sesion/");
    if (sesion.autenticado) {
      await entrar(sesion.usuario);
    } else {
      switchView("login");
    }
  } catch (err) {
    // Sin señal al abrir la app: si hay catálogo guardado, se puede consultar
    if (leerLocal(CLAVE_CATALOGO, null)) {
      await entrar(leerLocal(CLAVE_USUARIO, { nombre: "Sin conexión", roles: [] }));
    } else {
      switchView("login");
      mostrarMensajeLogin("No hay conexión con el servidor.");
    }
  }
});

// Perfiles (ES4): Bodega ajusta stock, Mesón arma preventas. En modo demo se muestra todo para los mockups.
function tieneRol(rol) {
  return state.modoDemo || ((state.usuario && state.usuario.roles) || []).includes(rol);
}

function aplicarPerfiles() {
  document.querySelectorAll("[data-rol]").forEach((el) => {
    el.classList.toggle("sin-perfil", !tieneRol(el.dataset.rol));
  });
  actualizarCabecera();
}

// Sin sesión la cabecera no muestra usuario ni "Cerrar sesión"; con sesión muestra el usuario y sus perfiles
function actualizarCabecera() {
  if (state.modoDemo) return; // los mockups conservan sus textos de ejemplo
  const usuario = state.usuario;
  const bloque = document.getElementById("cabecera-usuario");
  if (bloque) bloque.style.visibility = usuario ? "visible" : "hidden";
  const cabecera = document.getElementById("header-usuario");
  if (cabecera) cabecera.textContent = usuario ? (usuario.username || "") : "";
  const perfil = document.getElementById("dash-perfil");
  if (perfil) {
    const roles = (usuario && usuario.roles) || [];
    perfil.textContent = roles.length ? "Perfil: " + roles.join(", ") : "Solo consulta del catálogo";
  }
}

async function entrar(usuario) {
  state.usuario = usuario;
  if (usuario.roles) guardarLocal(CLAVE_USUARIO, usuario);
  aplicarPerfiles();
  const nombre = document.getElementById("dash-nombre");
  if (nombre) nombre.textContent = usuario.nombre;
  switchView("dashboard");
  try {
    await cargarCatalogo();
    sincronizarPendientes();
  } catch (err) {
    switchView("login");
  }
}

function mostrarMensajeLogin(texto) {
  const msg = document.getElementById("login-msg");
  if (msg) msg.textContent = texto;
}

async function iniciarSesion() {
  if (state.modoDemo) {
    switchView("dashboard");
    return;
  }
  const username = document.getElementById("login-user").value.trim();
  const password = document.getElementById("login-pass").value;
  if (!username || !password) {
    mostrarMensajeLogin("Ingrese usuario y contraseña.");
    return;
  }
  try {
    mostrarMensajeLogin("");
    const datos = await api("/sesion/", { method: "POST", body: { username, password } });
    if (datos.token) guardarLocal(CLAVE_TOKEN, datos.token);
    document.getElementById("login-pass").value = "";
    await entrar(datos.usuario);
  } catch (err) {
    mostrarMensajeLogin(err.status === 401 ? "Usuario o contraseña incorrectos." : "No hay conexión con el servidor.");
  }
}

async function cerrarSesion() {
  if (!confirm("¿Cerrar la sesión en este dispositivo?")) return;
  try {
    await api("/sesion/", { method: "DELETE" });
  } catch (err) { /* sin señal: igual se limpia el dispositivo */ }
  // El catálogo, el usuario y el carro guardados eran de esta sesión: el siguiente operario parte de cero
  [CLAVE_USUARIO, CLAVE_CATALOGO, CLAVE_TOKEN].forEach((clave) => {
    try { localStorage.removeItem(clave); } catch (e) { /* sin almacenamiento local */ }
  });
  state.usuario = null;
  state.cart = [];
  renderCart();
  actualizarCabecera();
  switchView("login");
}

function accesoPin() {
  if (state.modoDemo) {
    switchView("dashboard");
    return;
  }
  mostrarMensajeLogin("El acceso con PIN de turno aún no está disponible. Use usuario y contraseña.");
}

// ---------------------------------------------------------------------------
// Navegación entre vistas
// ---------------------------------------------------------------------------
function switchView(viewName) {
  state.currentView = viewName;
  document.querySelectorAll(".view-section").forEach((sec) => {
    sec.classList.remove("active");
  });

  const target = document.getElementById("view-" + viewName);
  if (target) {
    target.classList.add("active");
  }

  document.querySelectorAll(".nav-link").forEach((item) => {
    item.classList.remove("activo");
    if (item.dataset.view === viewName) {
      item.classList.add("activo");
    }
  });

  const bNav = document.getElementById("nav-inferior");
  if (bNav) {
    bNav.style.display = viewName === "login" ? "none" : "flex";
  }

  const demoSel = document.getElementById("demo-view-select");
  if (demoSel) {
    demoSel.value = viewName;
  }
}

function renderDashboard() {
  if (state.modoDemo) return; // el mockup conserva sus cifras de ejemplo
  const hoy = new Date().toISOString().slice(0, 10);
  const preventas = leerLocal(CLAVE_PREVENTAS, {});
  const valores = {
    "kpi-criticos": state.productos.filter((p) => p.stock <= 10).length,
    "kpi-activos": state.productos.length,
    "kpi-preventas": preventas[hoy] || 0,
    "kpi-familias": state.categorias.length || new Set(state.productos.map((p) => p.categoria)).size
  };
  Object.entries(valores).forEach(([id, valor]) => {
    const el = document.getElementById(id);
    if (el) el.textContent = valor;
  });
}

function renderCatalog() {
  const container = document.getElementById("catalog-list");
  if (!container) return;

  const filtered = state.productos.filter((p) => {
    const matchCat = state.selectedCategory === "Todas las familias" || p.categoria.includes(state.selectedCategory);
    const matchSearch = p.nombre.toLowerCase().includes(state.searchQuery.toLowerCase()) ||
                        p.codigo.toLowerCase().includes(state.searchQuery.toLowerCase());
    return matchCat && matchSearch;
  });

  if (filtered.length === 0) {
    container.innerHTML = `<p style="font-size:12px; color:var(--gris); padding:12px;">Sin resultados.</p>`;
    return;
  }

  container.innerHTML = filtered.map((p) => {
    let stockClass = "disponible";
    let stockTxt = `• ${p.stock} en stock`;
    if (p.stock === 0) {
      stockClass = "agotado";
      stockTxt = "• Agotado";
    } else if (p.stock <= 10) {
      stockClass = "critico";
      stockTxt = `• Crítico (${p.stock})`;
    }

    return `
      <div class="item-producto" onclick="openDetail(${p.id})">
        <img class="thumb-producto" src="${p.foto}" alt="${p.nombre}" onerror="this.src='img/ele-dis-16a.jpg'">
        <div class="info-producto">
          <div class="sku-familia">${p.codigo} &bull; ${p.categoria}</div>
          <div class="nombre-producto">${p.nombre}</div>
          <div class="precio-stock-linea">
            <span class="precio-valor">${formatCLP(p.precio)}</span>
            <span class="stock-etiqueta ${stockClass}">${stockTxt}</span>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

function openDetail(id) {
  const prod = state.productos.find((p) => p.id === id);
  if (prod) {
    state.selectedProduct = prod;
    state.tempStock = prod.stock;
    renderDetail();
    switchView("detalle");
  }
}

// Acceso rápido del panel: abre el primer insumo con stock crítico (o el primero del catálogo)
function abrirAjusteRapido() {
  const prod = state.productos.find((p) => p.stock <= 10) || state.productos[0];
  if (prod) openDetail(prod.id);
  else switchView("catalogo");
}

function renderDetail() {
  const p = state.selectedProduct;
  if (!p) return;

  const titleEl = document.getElementById("detail-product-name");
  const skuEl = document.getElementById("detail-product-sku");
  const descEl = document.getElementById("detail-product-desc");
  const priceEl = document.getElementById("detail-product-price");
  const locEl = document.getElementById("detail-product-location");
  const imgEl = document.getElementById("detail-product-img");
  const stockDisplay = document.getElementById("stepper-display");

  if (titleEl) titleEl.textContent = p.nombre;
  if (skuEl) skuEl.textContent = `${p.codigo} · ${p.categoria} · ${p.unidad}`;
  if (descEl) descEl.textContent = p.descripcion;
  if (priceEl) priceEl.textContent = formatCLP(p.precio);
  if (locEl) locEl.textContent = `Ubicación en bodega: ${p.ubicacion}`;
  if (imgEl) imgEl.src = p.foto;
  if (stockDisplay) stockDisplay.textContent = state.tempStock;
}

function adjustStockStep(delta) {
  state.tempStock = Math.max(0, state.tempStock + delta);
  const stockDisplay = document.getElementById("stepper-display");
  if (stockDisplay) stockDisplay.textContent = state.tempStock;
}

// ---------------------------------------------------------------------------
// Ajustes de stock: se envían al servidor; sin señal quedan en cola y se envían al volver la conexión
// ---------------------------------------------------------------------------
async function saveStockAdjustment() {
  const p = state.selectedProduct;
  if (!p) return;
  const nuevoStock = state.tempStock;

  if (state.modoDemo) {
    p.stock = nuevoStock;
    renderCatalog();
    alert(`Ajuste confirmado: ${p.nombre} actualizado a ${nuevoStock} unidades.`);
    switchView("catalogo");
    return;
  }

  try {
    const datos = await api(`/productos/${p.id}/ajuste/`, { method: "POST", body: { nuevo_stock: nuevoStock } });
    p.stock = datos.producto.stock;
    alert(`Ajuste guardado: ${p.nombre} quedó con ${p.stock} unidades.`);
  } catch (err) {
    if (err.status) {
      alert(`No se pudo guardar el ajuste: ${err.message}`);
      return;
    }
    // Sin conexión: se guarda el conteo para enviarlo después (el último conteo de cada insumo manda)
    const pendientes = leerLocal(CLAVE_PENDIENTES, {});
    pendientes[p.id] = nuevoStock;
    guardarLocal(CLAVE_PENDIENTES, pendientes);
    p.stock = nuevoStock;
    alert(`Sin conexión: el ajuste de ${p.nombre} quedó pendiente y se enviará al recuperar la señal.`);
  }
  guardarLocal(CLAVE_CATALOGO, { productos: state.productos, categorias: state.categorias });
  actualizarEstadoRed();
  renderCatalog();
  renderDashboard();
  switchView("catalogo");
}

function aplicarPendientesAlCatalogo() {
  const pendientes = leerLocal(CLAVE_PENDIENTES, {});
  state.productos.forEach((p) => {
    if (p.id in pendientes) p.stock = pendientes[p.id];
  });
}

async function sincronizarPendientes() {
  if (state.modoDemo) return;
  const pendientes = leerLocal(CLAVE_PENDIENTES, {});
  let enviados = 0;
  for (const id of Object.keys(pendientes)) {
    try {
      await api(`/productos/${id}/ajuste/`, { method: "POST", body: { nuevo_stock: pendientes[id] } });
      delete pendientes[id];
      enviados += 1;
    } catch (err) {
      if (!err.status) break; // sigue sin señal: se reintenta más tarde
      delete pendientes[id];  // el servidor lo rechazó (p. ej. insumo eliminado): no se reintenta
    }
  }
  guardarLocal(CLAVE_PENDIENTES, pendientes);
  actualizarEstadoRed();
  if (enviados > 0) {
    await cargarCatalogo();
  }
}

// ---------------------------------------------------------------------------
// Preventa de mesón
// ---------------------------------------------------------------------------
function addCurrentToCart() {
  const p = state.selectedProduct;
  if (!p) return;
  const existing = state.cart.find((item) => item.producto.id === p.id);
  const enCarro = existing ? existing.cantidad : 0;
  if (!state.modoDemo && enCarro + 1 > p.stock) {
    alert(`No hay stock suficiente de ${p.nombre}.`);
    return;
  }
  if (existing) {
    existing.cantidad += 1;
  } else {
    state.cart.push({ producto: p, cantidad: 1 });
  }
  renderCart();
  switchView("preventa");
}

function renderCart() {
  const container = document.getElementById("cart-items-container");
  if (!container) return;

  let subtotal = 0;
  container.innerHTML = state.cart.map((item, idx) => {
    const itemTotal = item.producto.precio * item.cantidad;
    subtotal += itemTotal;
    return `
      <div class="item-preventa">
        <div style="display:flex; align-items:center; gap:10px;">
          <img src="${item.producto.foto}" style="width:38px; height:38px; border-radius:4px; object-fit:cover; border:1px solid #e2e8f0;">
          <div>
            <div style="font-size:12px; font-weight:700; color:var(--tinta);">${item.producto.nombre}</div>
            <div style="font-size:11px; color:var(--gris);">${formatCLP(item.producto.precio)} x ${item.cantidad} ${item.producto.unidad}</div>
          </div>
        </div>
        <div style="text-align:right;">
          <div style="font-size:13px; font-weight:800; color:var(--tinta);">${formatCLP(itemTotal)}</div>
          <span style="font-size:10px; color:var(--rojo); cursor:pointer; font-weight:600;" onclick="removeCartItem(${idx})">Quitar</span>
        </div>
      </div>
    `;
  }).join("") || `<p style="font-size:12px; color:var(--gris); padding:12px;">El carro está vacío. Agregue insumos desde el catálogo.</p>`;

  const iva = Math.round(subtotal * 0.19);
  const total = subtotal + iva;

  const subEl = document.getElementById("cart-subtotal");
  const ivaEl = document.getElementById("cart-iva");
  const totEl = document.getElementById("cart-total");

  if (subEl) subEl.textContent = formatCLP(subtotal);
  if (ivaEl) ivaEl.textContent = formatCLP(iva);
  if (totEl) totEl.textContent = formatCLP(total);

  const badge = document.getElementById("cart-badge");
  if (badge) badge.textContent = state.cart.length;
}

function removeCartItem(idx) {
  state.cart.splice(idx, 1);
  renderCart();
}

async function checkoutPreventa() {
  if (state.cart.length === 0) {
    alert("El carro de preventa está vacío.");
    return;
  }

  let folio;
  const nota = document.getElementById("confirmation-nota");
  if (state.modoDemo) {
    folio = "PRE-" + Math.floor(1000 + Math.random() * 9000);
    if (nota) nota.textContent = "Modo demostración (sin servidor) • Folio y QR ilustrativos.";
  } else {
    try {
      // El servidor valida el stock y calcula los totales; el celular no decide precios
      const items = state.cart.map((item) => ({ id: item.producto.id, cantidad: item.cantidad }));
      const datos = await api("/preventa/", { method: "POST", body: { items } });
      folio = datos.folio;
      if (nota) nota.textContent = `Guardada en el servidor • Total ${formatCLP(datos.total)} • ${datos.estado}.`;
      // El QR lo genera el servidor (SVG con el folio) para que caja lo escanee desde la pantalla
      const qr = document.getElementById("confirmation-qr");
      if (qr) qr.innerHTML = datos.qr_svg;
    } catch (err) {
      alert(err.status ? err.message : "La preventa requiere conexión con el servidor.");
      return;
    }
    const hoy = new Date().toISOString().slice(0, 10);
    const preventas = leerLocal(CLAVE_PREVENTAS, {});
    guardarLocal(CLAVE_PREVENTAS, { [hoy]: (preventas[hoy] || 0) + 1 });
    state.cart = [];
    renderCart();
    renderDashboard();
  }

  const folioEl = document.getElementById("confirmation-folio");
  if (folioEl) folioEl.textContent = "#" + folio;
  switchView("confirmacion");
}

// ---------------------------------------------------------------------------
// Estado de la red (eventos reales del navegador)
// ---------------------------------------------------------------------------
function actualizarEstadoRed() {
  const pill = document.getElementById("network-pill");
  const text = document.getElementById("network-text");
  if (!pill || !text) return;
  const pendientes = Object.keys(leerLocal(CLAVE_PENDIENTES, {})).length;
  if (navigator.onLine) {
    pill.className = "estado-red-pill";
    text.textContent = pendientes ? `En línea (${pendientes} por enviar)` : "En línea";
  } else {
    pill.className = "estado-red-pill offline";
    text.textContent = pendientes ? `Sin señal (${pendientes} pendientes)` : "Sin señal";
  }
}

function setupEventListeners() {
  window.addEventListener("online", () => {
    actualizarEstadoRed();
    sincronizarPendientes();
  });
  window.addEventListener("offline", actualizarEstadoRed);

  document.querySelectorAll(".pastilla").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.querySelectorAll(".pastilla").forEach((c) => c.classList.remove("activa"));
      chip.classList.add("activa");
      state.selectedCategory = chip.dataset.category;
      renderCatalog();
    });
  });

  const searchInput = document.getElementById("search-input");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      renderCatalog();
    });
  }

  const passInput = document.getElementById("login-pass");
  if (passInput) {
    passInput.addEventListener("keydown", (e) => {
      if (e.key === "Enter") iniciarSesion();
    });
  }

  document.querySelectorAll(".nav-link").forEach((item) => {
    item.addEventListener("click", (e) => {
      e.preventDefault();
      if (item.dataset.view === "detalle" && !state.selectedProduct) {
        abrirAjusteRapido();
        return;
      }
      switchView(item.dataset.view);
    });
  });
}
