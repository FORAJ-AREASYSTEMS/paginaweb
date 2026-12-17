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
  css/
  js/
media/                    (local uploads; ignored by Git)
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
- `apps/content/`: persistencia ORM de eventos, convocatorias, FAQ y contenido
  institucional; registro de Django Admin, validación de imágenes, roles,
  migraciones y pruebas.
- `templates/base.html`: documento HTML compartido, procesado por Django y
  extendido desde las plantillas de página.
- `templates/includes/`: navegación, pie, hero y títulos reutilizables.
- `templates/site/`: presentación de páginas y de contenido publicado.
- `static/css/`: variables, base, layout, componentes y reglas responsive.
- `static/js/`: interacciones de navegación y filtrado local del buscador.
- `media/`: raíz local de medios cargados por personal autorizado; no es una
  carpeta de código ejecutable ni se sirve por Django en producción.

Las páginas públicas y los modelos se mantienen en apps separadas: `site`
presenta datos y `content` define el dominio editorial. No se crean apps vacías
para usuarios o foro porque no hay cuentas públicas ni moderación operativa.

## Rutas y datos

Las páginas `/`, `/nosotros/`, `/eventos/`, `/voluntariado/`, `/debate/`,
`/preguntas/` y `/buscar/` son de solo lectura. Eventos, oportunidades, FAQ y
contenido institucional solo se consultan públicamente cuando están publicados.
La edición se realiza por Django Admin en `/admin/`.

SQLite es el motor local predeterminado. `DATABASE_URL` permite configurar
PostgreSQL sin cambiar los modelos; las migraciones y restricciones se gestionan
con Django ORM. Las imágenes de evento son opcionales y se almacenan bajo
`media/event_images/YYYY/MM/`.

## Seguridad de configuración

- `.env` está ignorado por Git; `.env.example` solo contiene valores locales.
- En producción `DEBUG=false`, `DJANGO_SECRET_KEY` larga y
  `DJANGO_ALLOWED_HOSTS` explícita son requisitos.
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
4. No incorporar datos personales hasta definir finalidad, minimización,
   consentimiento, retención y responsables.
5. Migrar a PostgreSQL mediante `DATABASE_URL` y migraciones, y verificar
   compatibilidad antes del despliegue.
