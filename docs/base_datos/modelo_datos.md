# Modelo de datos inicial

## Alcance

La app Django `apps.content` mantiene el contenido institucional en SQLite para
desarrollo. Se usa ORM y migraciones estándar para facilitar PostgreSQL
posteriormente. No se almacenan datos personales de visitantes; `TeamMember`
incluye datos públicos de integrantes directivos proporcionados para su
publicación institucional.

## Entidades

```text
Event
VolunteerOpportunity
VolunteerResource
FrequentlyAskedQuestion
InstitutionalContent
TeamMember
```

Son entidades independientes porque en este alcance no existe una relación
funcional que requiera clave foránea. No se inventan relaciones entre eventos,
zonas o publicaciones. `TeamMember` conserva únicamente la información pública
de los integrantes directivos proporcionada para esta sección; no guarda datos
de visitantes.

| Modelo | Tabla por defecto | Propósito |
| --- | --- | --- |
| `Event` | `content_event` | Actividad, fecha, ubicación, estado e imagen opcional |
| `VolunteerOpportunity` | `content_volunteeropportunity` | Convocatoria y estado de inscripción |
| `VolunteerResource` | `content_volunteerresource` | Manuales y enlaces oficiales de voluntariado |
| `FrequentlyAskedQuestion` | `content_frequentlyaskedquestion` | Pregunta, respuesta y categoría |
| `InstitutionalContent` | `content_institutionalcontent` | Contenido editorial con estado de publicación |
| `TeamMember` | `content_teammember` | Perfil publicado de integrantes del equipo directivo |

El detalle de campos y reglas está en [Diccionario de datos](diccionario_datos.md).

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
- Las páginas públicas consultan los modelos mediante QuerySets ORM y aceptan
  únicamente GET/HEAD. No hay endpoints públicos de creación o edición.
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
