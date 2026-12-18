# Diccionario de datos

Los modelos institucionales usan el prefijo Django `content_`; los modelos de
participación usan `debate_`. Django también mantiene sus tablas de usuarios,
grupos, permisos, sesiones y acciones administrativas. Django Axes registra
intentos de autenticación para limitar abuso. Los campos no indicados como
opcionales son obligatorios. Los perfiles de `TeamMember` contienen
nombres, cargos, citas, fotos y cuentas públicas de Instagram de integrantes
directivos autorizados para esta sección. Los modelos de Debate no guardan
correo, nombre legal ni IP de participantes, pero sí el seudónimo y los textos
enviados; deben revisarse por si contienen información personal.

## `content_event` — `Event`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `name` | CharField(180) | Obligatorio |
| `description` | TextField | Obligatorio; máximo 10.000 caracteres |
| `event_date` | DateTimeField | Obligatorio; fecha y hora con zona horaria |
| `location` | CharField(240) | Obligatorio |
| `status` | CharField(12) | `upcoming`, `finished` o `cancelled`; CHECK |
| `image` | ImageField | Opcional; JPG/PNG/WebP validado, hasta 5 MiB |
| `is_published` | BooleanField | Por defecto `false` |

Índice: (`is_published`, `event_date`).

## `content_volunteeropportunity` — `VolunteerOpportunity`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `name` | CharField(180) | Obligatorio |
| `description` | TextField | Obligatorio; máximo 10.000 caracteres |
| `requirements` | TextField | Obligatorio; máximo 5.000 caracteres |
| `registration_status` | CharField(6) | `open` o `closed`; CHECK; por defecto `closed` |
| `published_at` | DateTimeField | Fecha editable; por defecto, hora actual |
| `is_published` | BooleanField | Por defecto `false` |

Índice: (`is_published`, `published_at`). No guarda solicitudes ni datos de
personas interesadas.

## `content_volunteerresource` — `VolunteerResource`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `slug` | SlugField(80) | Identificador único |
| `title` | CharField(180) | Obligatorio |
| `description` | CharField(500) | Opcional |
| `resource_type` | CharField(12) | `manual` o `registration`; CHECK |
| `external_url` | URLField(200) | Opcional; solo HTTPS |
| `file` | FileField | Opcional; PDF hasta 10 MiB; ruta en almacenamiento de medios |
| `publication_status` | CharField(9) | `draft` o `published`; CHECK |
| `updated_at` | DateTimeField | Se actualiza al guardar |

Debe existir un enlace externo, un archivo o ambos (CHECK). El Manual y el
formulario están publicados con aprobación institucional. El PDF se sirve como
adjunto a través de una vista que solo admite recursos publicados; el archivo
no tiene URL directa de almacenamiento. El formulario es externo y no envía
datos a esta aplicación. La base guarda la ruta del archivo, no el binario.
`private_media/` está ignorado por Git y debe respaldarse protegido junto con
la base.

## `content_frequentlyaskedquestion` — `FrequentlyAskedQuestion`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `question` | CharField(500) | Obligatorio |
| `answer` | TextField | Obligatorio; máximo 10.000 caracteres |
| `category` | CharField(16) | `participation`, `events`, `volunteering` u `other`; CHECK |
| `created_at` | DateTimeField | Se genera al crear |
| `is_published` | BooleanField | Por defecto `false` |

Índice: (`is_published`, `category`). No representa publicaciones recibidas de
visitantes ni preguntas personales.

## `content_institutionalcontent` — `InstitutionalContent`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `title` | CharField(180) | Obligatorio |
| `description` | TextField | Obligatorio; máximo 20.000 caracteres |
| `category` | CharField(12) | Historia, misión, objetivo, visión, valores, directiva, Manual u otro; CHECK |
| `publication_status` | CharField(9) | `draft` o `published`; CHECK; por defecto `draft` |
| `updated_at` | DateTimeField | Se actualiza al guardar |

Índice: (`publication_status`, `category`).

La migración `0008_seed_official_institutional_content` carga desde el Manual
aprobado Historia, Misión, Objetivo general, Valores y Ejes estratégicos. No
define Visión porque el documento no aporta una declaración identificada como
tal.

## `content_teammember` — `TeamMember`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `name` | CharField(120) | Nombre público |
| `nickname` | CharField(50) | Opcional |
| `role` | CharField(180) | Cargo institucional |
| `quote` | TextField | Cita proporcionada; máximo 4.000 caracteres |
| `photo_path` | CharField(180) | Ruta del retrato estático versionado |
| `instagram_handle` | CharField(30) | Usuario público sin `@`; único y validado |
| `display_order` | PositiveSmallIntegerField | Orden de presentación |
| `is_published` | BooleanField | Por defecto `false` |

La migración inicial carga los siete perfiles publicados confirmados por FORAJ.
Los retratos se sirven desde `static/brand/foraj/team/`; el usuario de
Instagram se enlaza bajo el dominio fijo `instagram.com`.

## `debate_debatetopic` — `DebateTopic`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `title` | CharField(180) | Título del tema |
| `slug` | SlugField(180) | Identificador único de URL |
| `prompt` | TextField | Pregunta abierta; máximo 2.000 caracteres |
| `category` | CharField(24) | Categoría temática; CHECK |
| `status` | CharField(6) | `draft`, `open` o `closed`; CHECK |
| `created_at` | DateTimeField | Fecha de creación |
| `published_at` | DateTimeField | Opcional; fecha de publicación |

El público solo accede a temas abiertos o cerrados; solo los temas abiertos
aceptan aportes. Editores institucionales pueden administrar temas desde Admin.

## `debate_debatepost` — `DebatePost`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `topic` | ForeignKey | Tema correspondiente; `PROTECT`, no se borra un tema con aportes |
| `parent` | ForeignKey(self) | Opcional; respuesta a una intervención raíz; `PROTECT` |
| `author_alias` | CharField(40) | Seudónimo requerido; no es una identidad verificada |
| `body` | TextField | Aporte; máximo 2.000 caracteres |
| `status` | CharField(9) | `pending`, `published` o `rejected`; CHECK |
| `created_at` | DateTimeField | Fecha de creación |
| `updated_at` | DateTimeField | Se actualiza al guardar |

Las publicaciones anónimas empiezan como `pending`. Solo personal Moderador
puede cambiar su estado en Admin. La validación del modelo limita respuestas al
mismo tema y un solo nivel. Índice: (`topic`, `status`, `created_at`).

## `debate_debatereport` — `DebateReport`

| Campo | Tipo | Regla |
| --- | --- | --- |
| `id` | BigAutoField | Clave primaria |
| `post` | ForeignKey | Aporte reportado; `PROTECT`, preserva reportes |
| `reason` | CharField(20) | Motivo predefinido; CHECK |
| `status` | CharField(9) | `open`, `reviewed` o `dismissed`; CHECK |
| `created_at` | DateTimeField | Fecha de envío |
| `reviewed_at` | DateTimeField | Opcional; fecha de revisión |

No registra cuenta, nombre, correo, IP ni texto libre del reportante. Índice:
(`status`, `created_at`).

## Tablas de autenticación y control de abuso

Django usa el modelo `AUTH_USER_MODEL` nativo, con credenciales, estado y
permisos estándar. Las tablas `auth_group`, `auth_permission` y sus tablas de
unión administran roles; `django_admin_log` registra operaciones de Admin.
Django Axes registra fallos necesarios para el límite temporal por IP. Esta
información no es contenido de Debate y su acceso/retención debe restringirse.
No se declara un modelo de perfil o de participantes.

## Dataset local de países ONU

`apps/debate/data/onu_members.json` es un archivo de datos, no una tabla ORM.
Contiene 193 Estados miembros y conserva atribución y licencia ODbL 1.0; los
observadores no se agregan como miembros. Consultar
`docs/debate/paises_onu.md` para los campos, fuentes y procedimiento de
actualización.
