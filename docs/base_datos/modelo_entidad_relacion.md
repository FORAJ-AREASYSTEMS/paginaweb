# Modelo entidad-relación actual

El siguiente diagrama representa las relaciones persistidas. `auth_user`,
`auth_group` y `auth_permission` son modelos nativos de Django; no se ha creado
un modelo personalizado de cuenta.

```mermaid
erDiagram
    AUTH_USER }o--o{ AUTH_GROUP : membership
    AUTH_GROUP }o--o{ AUTH_PERMISSION : grants
    AUTH_USER ||--o{ DJANGO_ADMIN_LOG : performs
    AXES_ACCESS_ATTEMPT ||--o| AXES_ATTEMPT_EXPIRATION : expires
    DEBATE_TOPIC ||--o{ DEBATE_POST : contains
    DEBATE_POST ||--o{ DEBATE_POST : replies
    DEBATE_POST ||--o{ DEBATE_REPORT : reported_by

    EVENT {
        bigint id PK
        string name
        datetime event_date
        string location
        string status
        boolean is_published
    }
    VOLUNTEER_OPPORTUNITY {
        bigint id PK
        string name
        string registration_status
        boolean is_published
    }
    VOLUNTEER_RESOURCE {
        bigint id PK
        string slug UK
        string resource_type
        string publication_status
        string external_url
        string private_file_path
    }
    FAQ {
        bigint id PK
        string category
        boolean is_published
    }
    INSTITUTIONAL_CONTENT {
        bigint id PK
        string category
        string publication_status
    }
    TEAM_MEMBER {
        bigint id PK
        string instagram_handle UK
        boolean is_published
    }
    DEBATE_TOPIC {
        bigint id PK
        string slug UK
        string category
        string status
    }
    DEBATE_POST {
        bigint id PK
        bigint topic_id FK
        bigint parent_id FK
        string author_alias
        string status
    }
    DEBATE_REPORT {
        bigint id PK
        bigint post_id FK
        string reason
        string status
    }
    AXES_ACCESS_ATTEMPT {
        bigint id PK
        string username
        ip_address ip_address
        datetime attempt_time
        int failures_since_start
    }
    AXES_ATTEMPT_EXPIRATION {
        bigint access_attempt_id PK, FK
        datetime expires_at
    }
```

Los modelos editoriales no relacionados son independientes intencionalmente:
no hay aún inscripciones, solicitudes de voluntariado, perfiles de visitantes,
categorías normalizadas para eventos ni noticias almacenadas.

Fuera de las tablas ORM están el catálogo de países ONU en JSON, el caché
temporal de noticias y los archivos en `media/` y `private_media/`.
Axes no crea una clave foránea con `AUTH_USER`; conserva identificadores
operativos de login necesarios para bloquear por IP.
