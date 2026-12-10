"""
Genera los íconos y la pantalla de inicio de la app Android/iOS a partir del ícono de la PWA
(../mobile-pwa/icon-512.png), para que las tres versiones compartan la identidad visual.
Uso: python generar_iconos.py  (requiere Pillow)
"""
from pathlib import Path

from PIL import Image, ImageDraw

AQUI = Path(__file__).parent
ICONO = Image.open(AQUI.parent / 'mobile-pwa' / 'icon-512.png').convert('RGBA')
ROJO = (220, 38, 38, 255)
TINTA = (15, 23, 42, 255)
RES = AQUI / 'android' / 'app' / 'src' / 'main' / 'res'
DENSIDADES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}


def guardar(imagen, ruta):
    imagen.save(ruta, optimize=True)
    print('  ', ruta.relative_to(AQUI))


def icono_redondo(lado):
    icono = ICONO.resize((lado, lado), Image.LANCZOS)
    mascara = Image.new('L', (lado, lado), 0)
    ImageDraw.Draw(mascara).ellipse((0, 0, lado - 1, lado - 1), fill=255)
    fondo = Image.new('RGBA', (lado, lado), ROJO)
    redondo = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    redondo.paste(Image.alpha_composite(fondo, icono), (0, 0), mascara)
    return redondo


def primer_plano(lado):
    """Ícono adaptativo: el sistema recorta un círculo o cuadrado; el dibujo va en el 61 % central."""
    capa = Image.new('RGBA', (lado, lado), (0, 0, 0, 0))
    interior = round(lado * 66 / 108)
    capa.alpha_composite(ICONO.resize((interior, interior), Image.LANCZOS),
                         ((lado - interior) // 2, (lado - interior) // 2))
    return capa


for nombre, factor in DENSIDADES.items():
    carpeta = RES / f'mipmap-{nombre}'
    guardar(ICONO.resize((round(48 * factor),) * 2, Image.LANCZOS), carpeta / 'ic_launcher.png')
    guardar(icono_redondo(round(48 * factor)), carpeta / 'ic_launcher_round.png')
    guardar(primer_plano(round(108 * factor)), carpeta / 'ic_launcher_foreground.png')

(RES / 'values' / 'ic_launcher_background.xml').write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n'
    '    <color name="ic_launcher_background">#DC2626</color>\n</resources>\n', encoding='utf-8')

# Pantallas de inicio: fondo tinta (background_color del manifest) con el ícono al centro
for splash in RES.glob('drawable*/splash.png'):
    ancho, alto = Image.open(splash).size
    lienzo = Image.new('RGBA', (ancho, alto), TINTA)
    lado = min(ancho, alto) // 3
    lienzo.alpha_composite(ICONO.resize((lado, lado), Image.LANCZOS), ((ancho - lado) // 2, (alto - lado) // 2))
    guardar(lienzo.convert('RGB'), splash)

# iOS: un ícono de 1024 px sin transparencia (Apple la rechaza)
ios = AQUI / 'ios' / 'App' / 'App' / 'Assets.xcassets' / 'AppIcon.appiconset' / 'AppIcon-512@2x.png'
if ios.exists():
    fondo = Image.new('RGBA', (1024, 1024), ROJO)
    guardar(Image.alpha_composite(fondo, ICONO.resize((1024, 1024), Image.LANCZOS)).convert('RGB'), ios)
for splash in (AQUI / 'ios' / 'App' / 'App' / 'Assets.xcassets' / 'Splash.imageset').glob('*.png'):
    ancho, alto = Image.open(splash).size
    lienzo = Image.new('RGBA', (ancho, alto), TINTA)
    lado = min(ancho, alto) // 3
    lienzo.alpha_composite(ICONO.resize((lado, lado), Image.LANCZOS), ((ancho - lado) // 2, (alto - lado) // 2))
    guardar(lienzo.convert('RGB'), splash)
