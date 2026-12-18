# Arquitectura FORAJ Web — v0.1-alpha

## Estructura actual

```text
config/
  settings.py
  urls.py
  asgi.py
  wsgi.py
apps/
  content/
    admin.py
    apps.py
    models.py
    roles.py
    validators.py
    migrations/
    tests.py
  debate/
    admin.py
    apps.py
    countries.py
    forms.py
    models.py
    news.py
    migrations/
    tests.py
    views.py
  security/
    management/commands/purge_expired_login_attempts.py
    tests.py
  site/
    apps.py
    urls.py
    views.py
    tests.py
templates/
  base.html
  includes/
  site/
static/
  brand/
    foraj/team/            (approved director portraits)
  css/
  js/
media/                    (event images; ignored by Git)
private_media/            (private volunteer files; ignored by Git)
docs/
  arquitectura/
  base_datos/
  diseno/
  seguridad/
  requisitos/
  manuales/
```

## Responsabilidades

- `config/`: configuración global, base de datos, rutas, seguridad y archivos
  estáticos.
- `apps/site/`: páginas públicas GET/HEAD. No realiza escrituras ni acepta
  formularios públicos.
- `apps/content/`: persistencia ORM de eventos, convocatorias, recursos de
  voluntariado, FAQ, contenido institucional y perfiles del equipo directivo;
  registro de Django Admin, validación de archivos, roles, migraciones y pruebas.
- `apps/debate/`: temas, aportes y reportes moderados; consulta backend de
  noticias GDELT; datos locales de países ONU; filtros, fichas, formularios,
  administración y pruebas.
- `apps/security/`: mantenimiento operativo de intentos fallidos expirados de
  Django Axes.
- `templates/base.html`: documento HTML compartido, procesado por Django y
  extendido desde las plantillas de página.
- `templates/includes/`: navegación, pie, hero y títulos reutilizables.
- `templates/site/`: presentación de páginas y de contenido publicado.
- `templates/debate/`: portada, noticias, explorador, fichas y conversaciones.
- `static/brand/foraj/team/`: retratos entregados por FORAJ para los perfiles
  institucionales.
- `static/flags/`: SVG locales de banderas de `lipis/flag-icons`, con aviso MIT.
- `static/css/`: variables, base, layout, componentes y reglas responsive.
- `static/css/debate.css`: presentación responsive del apartado Debate.
- `static/js/`: interacciones de navegación y filtrado local del buscador.
- `media/`: raíz local de medios cargados por personal autorizado; no es una
  carpeta de código ejecutable ni se sirve por Django en producción.

Las páginas públicas y los modelos se mantienen en apps separadas: `site`
presenta datos, `content` define el dominio editorial y `debate` gestiona las
conversaciones y la consulta de fuentes internacionales.

## Rutas y datos

Las páginas institucionales `/`, `/nosotros/`, `/eventos/`, `/voluntariado/`,
`/preguntas/` y `/buscar/` son de solo lectura. Debate permite POST protegido
por CSRF para aportar y reportar; el contenido de visitantes queda pendiente y
no se publica automáticamente. Eventos, oportunidades, FAQ, recursos de
voluntariado y contenido institucional solo se consultan públicamente cuando
están publicados. La edición y moderación se realiza por Django Admin en
`/admin/`.

El explorador usa un dataset local de 193 Estados miembros ONU. Las consultas
de GDELT se realizan desde el servidor y se cachean por 15 minutos. No se
reproducen imágenes ni resúmenes de medios. Ver `docs/debate/` para límites y
atribuciones.

El PDF del Manual se conserva fuera de `MEDIA_ROOT` y no tiene URL de
almacenamiento. Solo se entrega como descarga adjunta mediante una vista Django
cuando el registro está publicado.

SQLite es el motor local predeterminado. `DATABASE_URL` permite configurar
PostgreSQL sin cambiar los modelos; las migraciones y restricciones se gestionan
con Django ORM. Las imágenes de evento son opcionales y se almacenan bajo
`media/event_images/YYYY/MM/`. Los documentos de voluntariado se almacenan
bajo `private_media/private/volunteer_resources/`, mediante almacenamiento
sin URL pública y fuera de `MEDIA_ROOT`.

## Seguridad de configuración

- `.env` está ignorado por Git; `.env.example` solo contiene valores locales.
- En producción `DEBUG=false`, `DJANGO_SECRET_KEY` larga y
  `DJANGO_ALLOWED_HOSTS` explícita son requisitos.
- Django Axes limita fallos del login administrativo; cinco fallos por IP en
  15 minutos provocan HTTP 429. La sesión expira a las ocho horas.
- HTTPS y cookies Secure se activan por defecto fuera de DEBUG.
- HSTS queda en cero por defecto hasta validar HTTPS; consultar el checklist.
- Se aplica CSP estricta, protección CSRF, X-Content-Type-Options, política de
  referencia y `X-Frame-Options: DENY`.
- WhiteNoise solo se habilita con DEBUG desactivado, para archivos recolectados.
- `SECURE_PROXY_SSL_HEADER` solo debe fijarse si un proxy confiable elimina y
  sobrescribe la cabecera externa.

## Convenciones para crecer

1. Añadir persistencia y endpoints solo con un propósito funcional y permisos
   definidos.
2. No permitir que visitantes cambien contenido institucional.
3. Mantener validación del lado del servidor y no confiar en JavaScript.
4. No recopilar datos personales de visitantes sin finalidad, minimización,
   consentimiento, retención y responsables definidos. Los aportes de Debate
   no solicitan correo ni identidad legal y requieren moderación previa. Los
   datos públicos de integrantes solo se muestran con autorización
   institucional explícita.
5. Migrar a PostgreSQL mediante `DATABASE_URL` y migraciones, y verificar
   compatibilidad antes del despliegue.
