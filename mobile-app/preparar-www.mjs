// Arma www/ (lo que Capacitor empaqueta en la app) a partir de la PWA de ../mobile-pwa.
// La interfaz queda dentro de la app, así abre sin señal; los datos los pide a la API del servidor
// en la nube, cuya dirección se toma de servidor.json.
import { cpSync, readFileSync, rmSync, writeFileSync } from "node:fs";

const aqui = (ruta) => new URL(ruta, import.meta.url);
const { url } = JSON.parse(readFileSync(aqui("./servidor.json"), "utf8"));
if (!/^https:\/\//.test(url) || url.includes("USUARIO")) {
  console.error(`servidor.json debe tener la URL https del servidor desplegado (ahora: ${url}).`);
  process.exit(1);
}

rmSync(aqui("./www"), { recursive: true, force: true });
// El service worker no se copia: en la app nativa los archivos ya están instalados
cpSync(aqui("../mobile-pwa"), aqui("./www"), { recursive: true, filter: (origen) => !origen.endsWith("sw.js") });

writeFileSync(aqui("./www/config.js"), `window.EL_CONSTRUCTOR_SERVIDOR = ${JSON.stringify(url.replace(/\/$/, ""))};\n`);
const indice = aqui("./www/index.html");
const html = readFileSync(indice, "utf8");
if (!html.includes('<script src="app.js"></script>')) throw new Error("No se encontró app.js en index.html");
writeFileSync(indice, html.replace('<script src="app.js"></script>', '<script src="config.js"></script>\n  <script src="app.js"></script>'));

console.log(`www/ listo para la app (API en ${url}).`);
