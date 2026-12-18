# Instalación, operación y respaldos

## Requisitos verificados

- Python 3.14.11.
- Dependencias fijadas en `requirements.txt`; Django 6.1.4.
- En la estación Windows configurada: PostgreSQL 19.0 portable, persistente y
  limitado a `127.0.0.1:55432`. Django carga su URL privada desde
  `%LOCALAPPDATA%\FORAJ\foraj.env`. SQLite sigue disponible como alternativa
  cuando no se configura `DATABASE_URL`.
- El clúster no está registrado como servicio Windows ni tiene inicio
  automático; debe iniciarse manualmente antes de Django después de reiniciar
  el equipo.

## Instalación local en Windows PowerShell

Desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Abrir `http://127.0.0.1:8000/`; Admin está en
`http://127.0.0.1:8000/admin/`. `migrate` crea las tablas de contenido y los
grupos de permisos, publica el formulario y el Manual de voluntariado, y carga
los siete perfiles directivos, además del contenido institucional confirmado
en el Manual (historia, misión, objetivo, valores y ejes). También crea los
modelos del apartado Debate y publica dos consignas iniciales sin respuestas
ficticias. El explorador de países usa un dataset local con licencia ODbL; las
noticias consultan GDELT desde el backend y no requieren una clave API. Sus
límites y fuentes están en `docs/debate/`. Sus retratos están incluidos en
`static/brand/foraj/team/`. Asignar `is_staff` y un grupo a cada cuenta desde
Admin; los moderadores deben quedar asignados antes de promocionar la
participación públicamente. Los aportes siguen ocultos mientras no los apruebe
el equipo.

La dependencia Django Axes agrega el control temporal de intentos fallidos al
login. Las migraciones `axes.*` se aplican con `migrate`; cinco fallos por IP
dentro de 15 minutos devuelven HTTP 429. Para ambientes detrás de proxy, revisar
la dirección remota antes de publicar para evitar bloqueos compartidos.

### Sobre el fragmento `{% load static %}` visible

`templates/base.html` es una plantilla, no un HTML estático independiente. Si
se abre con `file:///.../templates/base.html`, el navegador no ejecuta Django y
muestra literalmente `{% load %}`, `{% block %}` y `{% include %}`. No es un
error de sintaxis del servidor. Probar siempre con `runserver` y una URL HTTP,
por ejemplo `http://127.0.0.1:8000/`.

## Variables de entorno

`.env.example` contiene valores solo para desarrollo HTTP. Copiarlo a `.env`,
que está excluido de Git. No reutilizar esos valores en producción.
En Windows también se lee `%LOCALAPPDATA%\FORAJ\foraj.env` antes del `.env`
del proyecto; usar ese archivo local para credenciales de base de datos y
evitar sincronizarlas con el repositorio en OneDrive. Las variables del proceso
siguen teniendo prioridad.

- `DJANGO_DEBUG=true` localmente en `.env`; el valor predeterminado del código
  es `false` y producción debe mantenerlo así.
- `DJANGO_SECRET_KEY` requerida fuera de DEBUG; usar una clave larga aleatoria
  generada y guardada fuera del repositorio.
- Para generar una clave local, ejecutar
  `python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`
  y guardarla en el gestor de secretos o `.env`, nunca en Git.
- `DJANGO_ALLOWED_HOSTS` debe enumerar los hosts reales en producción.
- `DJANGO_CSRF_TRUSTED_ORIGINS` solo necesita los orígenes HTTPS de confianza.
- `DATABASE_URL` es opcional; sin ella se usa `db.sqlite3`.
- `DJANGO_SECURE_SSL_REDIRECT`, `DJANGO_SESSION_COOKIE_SECURE` y
  `DJANGO_CSRF_COOKIE_SECURE` se activan por defecto fuera de DEBUG.
- `DJANGO_SECURE_HSTS_SECONDS` queda en cero por defecto hasta verificar TLS.
- `DJANGO_SECURE_PROXY_SSL_HEADER` solo debe configurarse tras confirmar que el
  proxy es confiable y reemplaza la cabecera recibida del cliente.

### PostgreSQL portable de esta estación

La instancia persistente está fuera de OneDrive: los binarios están en
`%LOCALAPPDATA%\Programs\PostgreSQL\19\pgsql` y los datos en
`%LOCALAPPDATA%\FORAJ\PostgreSQL\19\data`. No exponer el puerto ni cambiar la
escucha de `127.0.0.1`. La contraseña de Django está en el archivo privado
local; no imprimirla ni copiarla a `.env` dentro del repositorio.

Comprobar el estado e iniciar el servidor si está detenido:

```powershell
$pgCtl = Join-Path $env:LOCALAPPDATA "Programs\PostgreSQL\19\pgsql\bin\pg_ctl.exe"
$data = Join-Path $env:LOCALAPPDATA "FORAJ\PostgreSQL\19\data"
$log = Join-Path $env:LOCALAPPDATA "FORAJ\PostgreSQL\19\postgres.log"
& $pgCtl status -D $data
# Solo si el comando anterior informa que está detenido:
& $pgCtl start -D $data -l $log -o "-h 127.0.0.1 -p 55432"
```

Para apagarlo ordenadamente cuando Django ya no lo esté usando:

```powershell
& $pgCtl stop -D $data -m fast
```

La conexión Django, las migraciones y las 51 pruebas se verificaron contra
PostgreSQL después de migrar el contenido local. La migración productiva y la
prueba de respaldo/restauración PostgreSQL siguen pendientes.

## Migraciones, pruebas y checks

```powershell
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py check
python manage.py test apps.debate apps.content apps.security apps.site
python manage.py check --deploy
python -m pip check
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

`check --deploy` debe ejecutarse con variables de producción temporales en esa
consola. Las advertencias sobre incluir subdominios en HSTS o preload requieren
revisión de DNS/TLS y no deben silenciarse por conveniencia.

Auditoría opcional de dependencias:

```powershell
python -m pip install pip-audit
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

`pip-audit` es una herramienta de desarrollo, no dependencia de ejecución.

## Archivos estáticos y medios

En desarrollo, Django sirve los assets estáticos y los medios locales. Para
preparar estáticos de producción:

```powershell
python manage.py collectstatic
```

WhiteNoise sirve `staticfiles/` con DEBUG desactivado. Los medios no se sirven
por Django en producción: usar almacenamiento aislado o servidor dedicado,
deshabilitar ejecución, configurar `X-Content-Type-Options: nosniff` y un límite
de carga de cuerpo de 12 MiB o menor en el proxy. Los validadores limitan las
imágenes a 5 MiB y los PDF a 10 MiB.

El PDF del Manual no se incluye en Git porque contiene datos de contacto.
Después de recibirlo por un canal seguro, guardarlo como
`private_media/private/volunteer_resources/manual-de-foraj.pdf`. La base
contiene la ruta del archivo; `PrivateVolunteerStorage` no genera una URL
pública y el archivo queda fuera de `MEDIA_ROOT`. La página de Voluntariado
ofrece su descarga como adjunto a través de una vista Django que solo entrega
recursos publicados. Mantener `private_media/` fuera de cualquier ruta estática
del servidor; respaldarla de forma protegida junto con la base de datos.

## Copia de seguridad SQLite

Detener cambios administrativos durante el respaldo, o usar la API de respaldo
de SQLite, que genera una copia consistente aun si el proceso está activo. En
PowerShell, desde la raíz:

```powershell
$backupName = "foraj-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss")
$backupRoot = Join-Path $env:USERPROFILE $backupName
New-Item -ItemType Directory -Path $backupRoot -Force | Out-Null
$env:FORAJ_DB_BACKUP = Join-Path $backupRoot "db.sqlite3"
python -c "import os,sqlite3; source=sqlite3.connect('db.sqlite3'); target=sqlite3.connect(os.environ['FORAJ_DB_BACKUP']); source.backup(target); target.close(); source.close()"
if (Test-Path .\media) { Copy-Item .\media (Join-Path $backupRoot "media") -Recurse -Force }
if (Test-Path .\private_media) { Copy-Item .\private_media (Join-Path $backupRoot "private_media") -Recurse -Force }
```

Si `media/` no existe, no hay archivos que copiar. La ruta de respaldo queda
fuera del repositorio; proteger su acceso y cifrarla cuando salga del equipo.

## Recuperación SQLite

1. Detener el servidor.
2. Preservar el archivo de base de datos actual antes de reemplazarlo.
3. Copiar el `db.sqlite3` verificado desde `foraj-backups` a la raíz del
   proyecto.
4. Restaurar `media/` y `private_media/` correspondientes desde
   `foraj-backups`; las rutas de archivos se guardan en la base y los ficheros
   deben coincidir.
5. Ejecutar `python manage.py migrate` y `python manage.py check`.
6. Iniciar el servidor y verificar páginas/Admin antes de reabrir edición.

Ensayar la recuperación periódicamente; una copia no verificada no garantiza
que el servicio pueda restaurarse.

Para comprobar la copia, revisar `PRAGMA integrity_check` y seguir el
procedimiento de [copias y recuperación](../seguridad/copias_seguridad.md).
La prueba sintética local no sustituye un ensayo de recuperación del hosting y
los archivos productivos.
