# Diccionario de datos

Los nombres físicos usan el prefijo Django `content_`. Los campos no indicados
como opcionales son obligatorios. Ninguna entidad contiene nombre, correo,
teléfono, cuenta o identificador personal de visitantes.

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
