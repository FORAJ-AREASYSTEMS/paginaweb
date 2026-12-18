# Relaciones, integridad y eliminación

## Relaciones actuales

| Relación | Cardinalidad | Política de eliminación |
| --- | --- | --- |
| `DebateTopic` → `DebatePost` | Uno a muchos | `PROTECT`: impide borrar un tema con aportes |
| `DebatePost` → `DebatePost.parent` | Uno a muchos autorreferenciada | `PROTECT`: impide borrar una raíz con respuestas |
| `DebatePost` → `DebateReport` | Uno a muchos | `PROTECT`: conserva el aporte mientras existan reportes |
| `AUTH_USER` ↔ `AUTH_GROUP` | Muchos a muchos | Administrada por Django |
| `AUTH_GROUP` ↔ `AUTH_PERMISSION` | Muchos a muchos | Administrada por Django |
| `AUTH_USER` → `DJANGO_ADMIN_LOG` | Uno a muchos | Registro nativo de cambios de Admin |

Las entidades editoriales restantes no tienen claves foráneas. El PDF del
Manual y las imágenes se encuentran en almacenamiento, no como BLOB en la
base.

## Integridad

- Los slugs de recursos y temas y el usuario de Instagram del equipo son
  únicos.
- `CheckConstraint` restringe estados, categorías y tipos seleccionados en la
  base de datos, además de las validaciones de los formularios.
- Las publicaciones de Debate validan que una respuesta pertenezca al mismo
  tema y permiten un único nivel de respuestas.
- La eliminación ordinaria de registros con trazabilidad relacionada se
  bloquea con `PROTECT`. La moderación debe usar estados (`rejected`,
  `reviewed`) y no borrado físico.
- Django no llama `full_clean()` automáticamente desde `save()`. Toda futura
  escritura ORM que no use ModelForm debe validar explícitamente y contar con
  restricciones de base para invariantes críticas.

## Relaciones que deliberadamente no existen todavía

No hay relación de inscripción con eventos, solicitudes con oportunidades,
noticias con países ni perfiles con cuentas. No deben agregarse hasta definir
el flujo, los permisos, los datos necesarios y las reglas de retención. Las
solicitudes deberán impedir duplicados con una restricción de base y una
operación transaccional; no basta con validar solo en el formulario.
