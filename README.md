# FORAJ Web

Plataforma institucional del Frente de Oratoria y Argumentación Juvenil.

**Estado:** v0.1-alpha. En la estación Windows configurada, Django usa un
clúster PostgreSQL 19.0 persistente y local para contenido institucional y
Debate; el perfil de conexión está fuera del repositorio. SQLite sigue siendo
el motor de respaldo para otras instalaciones sin `DATABASE_URL`. El clúster
portable escucha solo en `127.0.0.1:55432`; no está registrado como servicio ni
tiene inicio automático. La migración local fue comprobada, pero no es un
despliegue productivo. No existe registro público ni inscripción propia. El
control de intentos fallidos del Admin registra datos operativos de
autenticación con Django Axes.

## Requisitos

- Python 3.14.11 (entorno verificado).
- Dependencias fijadas en `requirements.txt` (Django 6.1.4).
- PostgreSQL local en la estación configurada; SQLite como alternativa.

## Ejecución local en Windows

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
python manage.py migrate
python manage.py runserver
```

En esta estación, el clúster PostgreSQL debe estar iniciado antes de ejecutar
Django; ver [instalación y operación](docs/manuales/instalacion.md). Abrí
`http://127.0.0.1:8000/`. **No abras `templates/base.html` directamente
con `file://`**: es una plantilla Django; el navegador mostrará literalmente
las etiquetas `{% ... %}` porque no hay un motor Django procesándolas.

Para validar cambios:

```powershell
python manage.py check
python manage.py test apps.content apps.debate apps.security apps.site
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
- `/debate/` — Noticias, catálogo ONU y temas participativos con moderación.
- `/preguntas/` — Preguntas publicadas.
- `/buscar/` — Buscador inicial de secciones locales.
- `/admin/` — Django Admin autenticado para administrar contenido.

El contenido nuevo permanece como borrador/no publicado hasta que una persona
autorizada lo publique en Admin.

## Configuración segura

`.env.example` sirve como plantilla local y no contiene secretos. `.env`,
SQLite, medios y `staticfiles/` están excluidos de Git.
En Windows, Django también lee `%LOCALAPPDATA%\FORAJ\foraj.env` antes del
`.env` del repositorio. Guardá allí las credenciales locales para que no se
sincronicen junto con el proyecto; las variables del proceso tienen prioridad.

Variables principales:

- `DJANGO_DEBUG`: `true` para desarrollo; en producción debe ser `false`.
- `DJANGO_SECRET_KEY`: necesaria en producción; se exige una clave larga y
  aleatoria. Si está vacía en desarrollo, se genera una clave efímera al
  iniciar; las sesiones locales pueden invalidarse al reiniciar.
- `DJANGO_ALLOWED_HOSTS`: obligatoria cuando `DEBUG=false`.
- `DJANGO_CSRF_TRUSTED_ORIGINS`: solo los orígenes HTTPS de confianza que
  realmente se utilicen.
- `DATABASE_URL`: por defecto, SQLite en `db.sqlite3`; puede apuntar a
  PostgreSQL. En esta estación Windows se lee desde
  `%LOCALAPPDATA%\FORAJ\foraj.env`.
- Variables `DJANGO_SECURE_*`: redirección HTTPS, cookies seguras y HSTS.

La configuración de HTTPS depende también del reverse proxy o servidor. No
actives HSTS ni `SECURE_PROXY_SSL_HEADER` hasta verificar el dominio, el proxy y
sus cabeceras.

## Estructura

- `config/`: settings, rutas, middleware y configuración de seguridad.
- `apps/site/`: páginas públicas de solo lectura.
- `apps/content/`: seis modelos, validadores de imagen/PDF, permisos, Admin,
  migraciones y pruebas.
- `apps/security/`: comando operativo para purgar intentos de login expirados.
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
- [Arquitectura de datos](docs/base_datos/arquitectura.md)
- [Modelo entidad-relación](docs/base_datos/modelo_entidad_relacion.md)
- [Relaciones](docs/base_datos/relaciones.md)
- [Optimización](docs/base_datos/optimizacion.md)
- [Política de migraciones](docs/base_datos/migraciones.md)
- [Política de seguridad](docs/seguridad/politica_seguridad.md)
- [Auditoría inicial](docs/seguridad/auditoria_inicial.md)
- [Arquitectura segura](docs/seguridad/arquitectura_segura.md)
- [Control de accesos](docs/seguridad/control_accesos.md)
- [Protección de datos](docs/seguridad/proteccion_datos.md)
- [Borrador de retención](docs/seguridad/retencion_datos_borrador.md)
- [Gestión de incidentes](docs/seguridad/gestion_incidentes.md)
- [Copias y recuperación](docs/seguridad/copias_seguridad.md)
- [Preparación Cloudflare](docs/seguridad/despliegue_cloudflare.md)
- [Checklist de producción](docs/seguridad/checklist_produccion.md)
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
