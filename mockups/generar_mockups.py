"""
Script para generar las capturas de alta definición de los 6 mockups móviles
de la Ferretería El Constructor (Evaluación Sumativa 3 - UNAB APTC106).
Utiliza Playwright con el Microsoft Edge instalado en el sistema.
"""
import os
from playwright.sync_api import sync_playwright

# El script vive en mockups/; la PWA está en la carpeta hermana mobile-pwa/
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML_PATH = os.path.join(BASE_DIR, "mobile-pwa", "index.html")
MOCKUPS_DIR = os.path.join(BASE_DIR, "mockups")

os.makedirs(MOCKUPS_DIR, exist_ok=True)

VISTAS = [
    ("captura1_login_movil.png", "login"),
    ("captura2_dashboard_movil.png", "dashboard"),
    ("captura3_catalogo_movil.png", "catalogo"),
    ("captura4_detalle_stock_movil.png", "detalle"),
    ("captura5_preventa_meson_movil.png", "preventa"),
    ("captura6_confirmacion_qr_movil.png", "confirmacion"),
]

def main():
    file_url = "file:///" + HTML_PATH.replace("\\", "/")
    print(f"Cargando prototipo PWA desde: {file_url}")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        # Emulamos resolución de pantalla de alta densidad (device_scale_factor=2 para máxima nitidez)
        context = browser.new_context(
            viewport={"width": 600, "height": 960},
            device_scale_factor=2
        )
        page = context.new_page()
        page.goto(file_url)
        page.wait_for_load_state("networkidle")
        
        # Ocultar la barra flotante de demostración antes de capturar
        page.evaluate("document.querySelector('.demo-bar').style.display = 'none';")

        for nombre_archivo, view_name in VISTAS:
            print(f"Generando mockup: {view_name} -> {nombre_archivo}...")
            page.evaluate(f"switchView('{view_name}')")
            page.wait_for_timeout(300) # Dejar renderizar transiciones
            
            # Capturar exactamente el marco del teléfono celular
            phone_el = page.locator(".phone-wrapper")
            
            path_mockup = os.path.join(MOCKUPS_DIR, nombre_archivo)
            phone_el.screenshot(path=path_mockup)
            print(f"✓ Guardado: {path_mockup}")

        browser.close()
        print("\n¡Todos los mockups fueron generados exitosamente en alta definición!")

if __name__ == "__main__":
    main()
