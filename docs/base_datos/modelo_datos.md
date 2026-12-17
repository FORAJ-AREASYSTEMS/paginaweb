# Modelo de datos inicial

## Alcance

La app Django `apps.content` mantiene el contenido institucional en SQLite para
desarrollo. Se usa ORM y migraciones estándar para facilitar PostgreSQL
posteriormente. Los modelos no almacenan datos personales.

## Entidades

```text
Event
VolunteerOpportunity
FrequentlyAskedQuestion
InstitutionalContent
```

Son entidades independientes porque en este alcance no existe una relación
funcional que requiera clave foránea. No se inventan relaciones entre eventos,
zonas, personas o publicaciones.

| Modelo | Tabla por defecto | Propósito |
| --- | --- | --- |
| `Event` | `content_event` | Actividad, fecha, ubicación, estado e imagen opcional |
| `VolunteerOpportunity` | `content_volunteeropportunity` | Convocatoria y estado de inscripción |
| `FrequentlyAskedQuestion` | `content_frequentlyaskedquestion` | Pregunta, respuesta y categoría |
| `InstitutionalContent` | `content_institutionalcontent` | Contenido editorial con estado de publicación |

El detalle de campos y reglas está en [Diccionario de datos](diccionario_datos.md).

## Reglas de publicación

- Los eventos y las oportunidades solo se publican si `is_published=True`.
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
- Los archivos se guardan bajo `MEDIA_ROOT/event_images/AAAA/MM/`. La ruta de
  medios de Django se añade solo en `DEBUG`; producción debe servirlos desde una
  ubicación aislada sin ejecución de scripts.

## Migraciones

- `0001_initial`: crea las cuatro tablas, índices y restricciones.
- `0002_alter_volunteeropportunity_published_at`: agrega una fecha de publicación
  predeterminada a nuevas convocatorias.
- `post_migrate` crea/actualiza los grupos de permisos de contenido.

Comandos:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py showmigrations content
```

Los datos ficticios se usan en pruebas automatizadas; no se cargan registros de
ejemplo en la base local/producción automáticamente.

## Evolución a PostgreSQL

La configuración cambia por `DATABASE_URL`; las entidades usan tipos y
restricciones portables de Django. Antes de migrar datos reales, hacer una copia,
probar `migrate` en una instancia de ensayo y verificar la transferencia de
archivos almacenados: las migraciones de esquema no copian medios.
