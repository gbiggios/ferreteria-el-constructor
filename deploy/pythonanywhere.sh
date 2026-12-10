#!/bin/bash
# Despliegue de Ferretería "El Constructor" en PythonAnywhere (ES4).
#
# En una consola Bash de PythonAnywhere:
#   git clone https://github.com/gbiggios/ferreteria-el-constructor.git && bash ferreteria-el-constructor/deploy/pythonanywhere.sh
# Para actualizar después de un push, volver a ejecutar:
#   bash ferreteria-el-constructor/deploy/pythonanywhere.sh
#
# Si la cuenta tiene un API token (Account -> API token), el script también crea y configura la
# aplicación web; si no, al final muestra los pasos para hacerlo en la pestaña "Web".
set -euo pipefail

REPO="https://github.com/gbiggios/ferreteria-el-constructor.git"
DOMINIO="${PA_DOMINIO:-$USER.pythonanywhere.com}"
API="https://${PA_API_HOST:-www.pythonanywhere.com}/api/v0/user/$USER"
DIR="$HOME/ferreteria-el-constructor"
VENV="$HOME/.virtualenvs/ferreteria"
WSGI="/var/www/${DOMINIO//./_}_wsgi.py"

# Django 6.1 necesita Python 3.12 o superior
for v in 3.13 3.12; do
    if command -v "python$v" >/dev/null; then PYVER=$v; break; fi
done
: "${PYVER:?No se encontró Python 3.12 o 3.13 en esta cuenta}"

echo "== 1/5 Código fuente"
if [ -d "$DIR/.git" ]; then
    git -C "$DIR" pull --ff-only
else
    git clone "$REPO" "$DIR"
fi
cd "$DIR"

echo "== 2/5 Entorno virtual (Python $PYVER) y dependencias"
[ -d "$VENV" ] || "python$PYVER" -m venv "$VENV"
"$VENV/bin/pip" install --quiet --upgrade pip
"$VENV/bin/pip" install --quiet -r requirements.txt

echo "== 3/5 Configuración de producción (.env)"
if [ ! -f .env ]; then
    CLAVE_ADMIN=$("$VENV/bin/python" -c 'import secrets; print(secrets.token_urlsafe(12))')
    cat > .env <<CONF
DJANGO_DEBUG=0
DJANGO_SECRET_KEY=$("$VENV/bin/python" -c 'import secrets; print(secrets.token_urlsafe(50))')
DJANGO_ALLOWED_HOSTS=$DOMINIO
DJANGO_CSRF_TRUSTED_ORIGINS=https://$DOMINIO
SEED_ADMIN_PASSWORD=$CLAVE_ADMIN
CONF
    chmod 600 .env
    echo "   .env creado (no se sube a git)."
fi

echo "== 4/5 Base de datos, estáticos y datos de demostración"
"$VENV/bin/python" manage.py migrate --noinput
"$VENV/bin/python" manage.py collectstatic --noinput --verbosity 0
"$VENV/bin/python" seed_data.py

echo "== 5/5 Aplicación web $DOMINIO"
escribir_wsgi() {
    cat > "$WSGI" <<PY
# Generado por deploy/pythonanywhere.sh
import os
import sys

sys.path.insert(0, '$DIR')
os.environ['DJANGO_SETTINGS_MODULE'] = 'crud.settings'

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
PY
}

if [ -n "${API_TOKEN:-}" ]; then
    auth=(-H "Authorization: Token $API_TOKEN")
    if [ "$(curl -s -o /dev/null -w '%{http_code}' "${auth[@]}" "$API/webapps/$DOMINIO/")" = 404 ]; then
        curl -sS --fail-with-body "${auth[@]}" -X POST "$API/webapps/" \
            -d "domain_name=$DOMINIO" -d "python_version=python${PYVER//./}" >/dev/null
        echo "   Aplicación web creada."
    fi
    curl -sS --fail-with-body "${auth[@]}" -X PATCH "$API/webapps/$DOMINIO/" \
        -d "virtualenv_path=$VENV" -d "source_directory=$DIR" -d "force_https=true" >/dev/null
    mapeos=$(curl -sf "${auth[@]}" "$API/webapps/$DOMINIO/static_files/")
    for par in "/static/ $DIR/staticfiles" "/media/ $DIR/media"; do
        set -- $par
        if ! grep -q "\"url\": *\"$1\"" <<<"$mapeos"; then
            curl -sS --fail-with-body "${auth[@]}" -X POST "$API/webapps/$DOMINIO/static_files/" -d "url=$1" -d "path=$2" >/dev/null
        fi
    done
    escribir_wsgi
    curl -sS --fail-with-body "${auth[@]}" -X POST "$API/webapps/$DOMINIO/reload/" >/dev/null
    echo "   Configurada y recargada."
else
    if [ -f "$WSGI" ]; then
        escribir_wsgi
        echo "   Archivo WSGI actualizado. Falta recargar la app en la pestaña Web (botón Reload)."
    else
        cat <<PASOS
   No hay API token: cree la app web a mano en la pestaña "Web":
     1. Add a new web app -> Manual configuration -> Python $PYVER
     2. Virtualenv: $VENV
     3. Static files: /static/ -> $DIR/staticfiles   y   /media/ -> $DIR/media
     4. Security: Force HTTPS = enabled
     5. Vuelva a ejecutar este script (escribe el archivo WSGI) y pulse Reload.
PASOS
    fi
fi

echo
echo "Listo:"
echo "  Sitio web (escritorio):  https://$DOMINIO/"
echo "  App móvil (PWA):         https://$DOMINIO/movil/"
echo "  Caja:                    https://$DOMINIO/caja/"
echo "  Usuarios de prueba:      bodega/bodega2026, meson/meson2026, caja/caja2026"
grep -q '^SEED_ADMIN_PASSWORD=' .env && echo "  Administrador:           admin / $(grep '^SEED_ADMIN_PASSWORD=' .env | cut -d= -f2-)"
