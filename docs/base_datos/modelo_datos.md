# Modelo de datos inicial

## Alcance

Las apps Django `apps.content` y `apps.debate` mantienen contenido institucional
y conversaciones moderadas en SQLite para desarrollo. Se usa ORM y migraciones
estándar para facilitar PostgreSQL posteriormente. Los formularios de Debate no
solicitan datos de contacto ni identidad legal; guardan el seudónimo y los
aportes enviados, que deben moderarse por si alguien incluye datos personales.
`TeamMember` incluye datos públicos de integrantes directivos proporcionados
para su publicación institucional.

## Entidades

```text
Event
VolunteerOpportunity
VolunteerResource
FrequentlyAskedQuestion
InstitutionalContent
TeamMember
DebateTopic
DebatePost
DebateReport
```

Los modelos editoriales son independientes porque no hay una relación
funcional confirmada entre ellos. Debate sí contiene relaciones explícitas
entre tema, aporte, respuesta y reporte. No se inventan relaciones entre
eventos, zonas o publicaciones. `TeamMember` conserva únicamente la información
pública de los integrantes directivos proporcionada para esta sección.

| Modelo | Tabla por defecto | Propósito |
| --- | --- | --- |
| `Event` | `content_event` | Actividad, fecha, ubicación, estado e imagen opcional |
| `VolunteerOpportunity` | `content_volunteeropportunity` | Convocatoria y estado de inscripción |
| `VolunteerResource` | `content_volunteerresource` | Manuales y enlaces oficiales de voluntariado |
| `FrequentlyAskedQuestion` | `content_frequentlyaskedquestion` | Pregunta, respuesta y categoría |
| `InstitutionalContent` | `content_institutionalcontent` | Contenido editorial con estado de publicación |
| `TeamMember` | `content_teammember` | Perfil publicado de integrantes del equipo directivo |
| `DebateTopic` | `debate_debatetopic` | Consigna temática con estado borrador/abierto/cerrado |
| `DebatePost` | `debate_debatepost` | Aporte o respuesta, pendiente hasta moderación |
| `DebateReport` | `debate_debatereport` | Reporte de un aporte publicado, sin datos del reportante |

El detalle de campos y reglas está en [Diccionario de datos](diccionario_datos.md).

La app `apps.debate` agrega `DebateTopic`, `DebatePost` y `DebateReport`.
El conjunto `apps/debate/data/onu_members.json` es un dataset ODbL versionado,
no una tabla modificable por visitantes. Consultar también
`docs/debate/paises_onu.md` para procedencia y licencia.

Django aporta además `User`, `Group`, `Permission`, sesiones y el registro de
cambios de Django Admin. Django Axes añade tablas de intentos de login que
contienen datos operativos de seguridad. No se creó perfil personalizado ni
usuario público.

## Reglas de publicación

- Los eventos y las oportunidades solo se publican si `is_published=True`.
- Los recursos de voluntariado solo se muestran si `publication_status=published`.
  El formulario y el Manual oficial están publicados; la descarga del PDF se
  entrega como adjunto mediante una vista Django que comprueba ese estado.
- Los perfiles del equipo solo se muestran con `is_published=True`. Las fotos
  se sirven como archivos estáticos versionados y las cuentas enlazan a los
  nombres de usuario de Instagram incluidos en el material entregado.
- Las FAQ solo se muestran si `is_published=True`.
- El contenido institucional solo se muestra con `publication_status=published`.
- Los temas solo se muestran en estado abierto o cerrado; los aportes solo son
  visibles en estado publicado. Aportes y reportes comienzan pendientes.
- Las páginas públicas usan QuerySets ORM. El resto del sitio acepta GET/HEAD;
  Debate agrega POST CSRF-protegido para aportar y reportar, sin publicación
  automática.
- El contenido creado en Django Admin comienza como no publicado/borrador.

## Validación y restricciones

- Los `choices` se validan en los ModelForms; `CheckConstraint` restringe
  también los estados/categorías válidos en la base.
- Los campos de texto definen máximos de longitud y son obligatorios en Admin.
  Los validators de Django se ejecutan con `full_clean()`/ModelForms, no de
  forma automática en cada `save()`; futuras escrituras ORM deben validar antes
  de persistir.
- Las imágenes son opcionales; se permiten JPG/JPEG, PNG y WebP raster, hasta
  5 MiB y 40 megapíxeles. Se valida extensión, formato detectado y decodificación
  con Pillow; SVG y extensiones discordantes se rechazan.
- Los recursos de voluntariado aceptan únicamente enlaces HTTPS y archivos PDF
  de hasta 10 MiB con firma `%PDF-`. El archivo del Manual se conserva bajo
  `private_media/private/volunteer_resources/`, fuera de los medios servidos.
  La validación de firma no sustituye un análisis antimalware ni garantiza que
  el documento esté libre de contenido activo.
- Los archivos se guardan bajo `MEDIA_ROOT/event_images/AAAA/MM/`. La ruta de
  medios de Django se añade solo en `DEBUG`; producción debe servirlos desde una
  ubicación aislada sin ejecución de scripts.

## Migraciones

- `0001_initial`: crea las cuatro tablas, índices y restricciones.
- `0002_alter_volunteeropportunity_published_at`: agrega una fecha de publicación
  predeterminada a nuevas convocatorias.
- `0003_volunteerresource`: crea el modelo y registra el Manual (borrador) y el
  formulario oficial (publicado). La migración guarda la ruta del PDF, pero no
  incorpora el binario; debe copiarse de forma segura a `private_media/`.
- `0004_publish_volunteer_manual`: refleja la aprobación del Manual y permite
  mostrar sus enlaces y descargar el PDF.
- `0005_teammember` y `0006_seed_team_members`: crean el modelo de perfiles y
  agregan los siete cargos, citas, cuentas de Instagram y rutas de fotografía
  suministrados en `foraj_web.zip`.
- `0007_remove_institutionalcontent_content_inst_valid_category_and_more`:
  agrega la categoría institucional `objective`.
- `0008_seed_official_institutional_content`: publica Historia, Misión,
  Objetivo general, Valores y Ejes estratégicos transcritos/adaptados del
  Manual oficial; no inventa una Visión.
- `debate.0001_initial`: crea temas, aportes y reportes con índices y estados
  restringidos.
- `debate.0002_seed_open_topics`: carga dos preguntas iniciales de conversación,
  sin publicar respuestas de ejemplo.
- `debate.0003`: cambia las claves foráneas de Debate a `PROTECT` para evitar
  borrar por cascada discusiones o reportes.
- `axes.*`: crea y actualiza el almacenamiento de intentos de login.
- `post_migrate` crea/actualiza los grupos de permisos de contenido.

Comandos:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations content
```

Los datos ficticios solo se usan en pruebas automatizadas. La migración
`0006_seed_team_members` carga los siete perfiles oficiales proporcionados;
no se cargan eventos, convocatorias ni preguntas de ejemplo.

## Evolución a PostgreSQL

La configuración cambia por `DATABASE_URL`; las entidades usan tipos y
restricciones portables de Django. Antes de migrar datos reales, hacer una copia,
probar `migrate` en una instancia de ensayo y verificar la transferencia de
archivos almacenados: las migraciones de esquema no copian medios.
