# Diccionario de datos

Los nombres físicos usan el prefijo Django `content_`. Los campos no indicados
como opcionales son obligatorios. Los perfiles de `TeamMember` contienen
nombres, cargos, citas, fotos y cuentas públicas de Instagram de integrantes
directivos autorizados para esta sección; no se recopilan datos personales de
visitantes.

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
| `category` | CharField(12) | Historia, misión, visión, valores, directiva, Manual u otro; CHECK |
| `publication_status` | CharField(9) | `draft` o `published`; CHECK; por defecto `draft` |
| `updated_at` | DateTimeField | Se actualiza al guardar |

Índice: (`publication_status`, `category`).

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
