# Modelo de permisos

El control de contenido utiliza grupos Django y permisos por modelo. Tener un
grupo no otorga por sí solo acceso al Admin: la cuenta también debe tener
`is_staff=True`. Un superusuario conserva los permisos globales de Django.

| Rol | Permisos sobre contenido | Límites |
| --- | --- | --- |
| Administrador | Crear, ver, cambiar y eliminar los cuatro modelos de contenido | No obtiene gestión de usuarios/grupos Django por el grupo; para ello se requiere superusuario |
| Editor institucional | Crear, ver y cambiar eventos, convocatorias, FAQ y contenido institucional | No puede eliminar registros |
| Moderador | Ver FAQ | No puede crear/modificar contenido; el flujo de moderación pública aún no existe |
| Usuario público | Lectura de registros publicados mediante páginas públicas | Anónimo; no tiene cuenta, grupo ni permisos de escritura |

Los grupos `Administrador`, `Editor institucional` y `Moderador` se crean y
sincronizan en `post_migrate`. Las asignaciones de grupos a cuentas son
deliberadas y deben hacerse por un superusuario en Django Admin. No se crea
automáticamente ninguna cuenta ni se marca un usuario como staff.

## Principio de mínimo privilegio

- Para editar contenido, asignar `is_staff` y el grupo Editor institucional.
- Asignar Moderador únicamente cuando exista una tarea de lectura de FAQ.
- Reservar la eliminación y la gestión de usuarios a administradores
  autorizados.
- No crear cuentas públicas hasta definir autenticación, privacidad y casos de
  uso.
- Revisar usuarios y grupos periódicamente; retirar `is_staff` y grupos cuando
  termine la responsabilidad.

Los permisos de contenido no reemplazan la protección HTTPS, CSRF ni las
medidas operativas de seguridad.
