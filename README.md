# FORAJ Web

Plataforma institucional del Frente de Oratoria y Argumentación Juvenil.

**Estado:** v0.1-alpha. Django sirve las páginas públicas y mantiene una base
SQLite de desarrollo para contenido institucional. No existe registro público,
envío de inscripciones, foro ni almacenamiento de datos personales de visitantes.

## Requisitos

- Python 3.14.11 (entorno verificado).
- Dependencias fijadas en `requirements.txt` (Django 6.1.4).
- SQLite para desarrollo; PostgreSQL queda preparado por `DATABASE_URL`.

## Ejecución local en Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python manage.py migrate
python manage.py runserver
```

Abrí `http://127.0.0.1:8000/`. **No abras `templates/base.html` directamente
con `file://`**: es una plantilla Django; el navegador mostrará literalmente
las etiquetas `{% ... %}` porque no hay un motor Django procesándolas.

Para validar cambios:

```powershell
python manage.py check
python manage.py test apps.content apps.site
python manage.py makemigrations --check --dry-run
```

`python manage.py check --deploy` requiere configuración de producción; las
advertencias HSTS se mantienen hasta confirmar que HTTPS y todos los subdominios
están preparados.

## Rutas

- `/` — Inicio, con próximo evento publicado cuando exista.
- `/nosotros/` — Contenido institucional publicado.
- `/eventos/` — Eventos publicados.
- `/voluntariado/` — Convocatorias publicadas; no solicita datos personales.
- `/debate/` — Presentación del espacio futuro; no admite publicaciones.
- `/preguntas/` — Preguntas publicadas.
- `/buscar/` — Buscador inicial de secciones locales.
- `/admin/` — Django Admin autenticado para administrar contenido.

El contenido nuevo permanece como borrador/no publicado hasta que una persona
autorizada lo publique en Admin.

## Configuración segura

`.env.example` sirve como plantilla local y no contiene secretos. `.env`,
SQLite, medios y `staticfiles/` están excluidos de Git.

Variables principales:

- `DJANGO_DEBUG`: `true` para desarrollo; en producción debe ser `false`.
- `DJANGO_SECRET_KEY`: necesaria en producción; se exige una clave larga y
  aleatoria.
- `DJANGO_ALLOWED_HOSTS`: obligatoria cuando `DEBUG=false`.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: solo los orígenes HTTPS de confianza que
  realmente se utilicen.
- `DATABASE_URL`: por defecto, SQLite en `db.sqlite3`; puede apuntar a
  PostgreSQL.
- Variables `DJANGO_SECURE_*`: redirección HTTPS, cookies seguras y HSTS.

La configuración de HTTPS depende también del reverse proxy o servidor. No
actives HSTS ni `SECURE_PROXY_SSL_HEADER` hasta verificar el dominio, el proxy y
sus cabeceras.

## Estructura

- `config/`: settings, rutas, middleware y configuración de seguridad.
- `apps/site/`: páginas públicas de solo lectura.
- `apps/content/`: cuatro modelos, validadores de imagen, permisos, Admin,
  migraciones y pruebas.
- `templates/`: base heredada, componentes y plantillas de páginas.
- `static/`: CSS, JavaScript, logotipo y formas del paquete FORAJ, más Poppins
  local para evitar solicitudes de fuentes a terceros.
- `media/`: imágenes de eventos cargadas desde Admin en desarrollo.
- `docs/`: arquitectura, diseño, requisitos, seguridad, base de datos,
  instalación y bitácora.

## Documentación

- [Arquitectura](docs/arquitectura/arquitectura.md)
- [Modelo de datos](docs/base_datos/modelo_datos.md)
- [Diccionario de datos](docs/base_datos/diccionario_datos.md)
- [Política de seguridad](docs/seguridad/politica_seguridad.md)
- [Modelo de permisos](docs/seguridad/modelo_permisos.md)
- [Checklist de seguridad](docs/seguridad/checklist_seguridad.md)
- [Identidad visual](docs/diseno/identidad_visual.md)
- [Diseño UI/UX](docs/diseno/diseno_ui_ux.md)
- [Requisitos funcionales](docs/requisitos/requisitos_funcionales.md)
- [Instalación, respaldo y recuperación](docs/manuales/instalacion.md)
- [Especificaciones y briefs](docs/Especificaciones_FORAJ_Web.txt)
- [Bitácora](docs/Bitacora_UIUX_2026-12-16.txt)

La portada usa el paquete visual suministrado por FORAJ. Los SVG de marca
conceptuales de una etapa anterior permanecen sin uso; la paleta y el contenido
institucional del paquete deben cotejarse con el Manual antes de producción.
