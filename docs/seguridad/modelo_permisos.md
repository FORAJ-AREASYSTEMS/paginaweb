# Modelo de permisos

El control de contenido utiliza grupos Django y permisos por modelo. Tener un
grupo no otorga por sí solo acceso al Admin: la cuenta también debe tener
`is_staff=True`. Un superusuario conserva los permisos globales de Django.

| Rol | Permisos sobre contenido | Límites |
| --- | --- | --- |
| Administrador | Crear, ver, cambiar y eliminar modelos de contenido y Debate | No obtiene gestión de usuarios/grupos Django por el grupo; para ello se requiere superusuario |
| Editor institucional | Crear, ver y cambiar contenido institucional y temas de Debate | No puede borrar ni administrar aportes/reportes |
| Moderador | Ver FAQ/temas; ver y cambiar aportes y reportes | No puede crear temas, borrar registros ni gestionar cuentas |
| Usuario público | Lectura de contenido publicado; enviar aportes pendientes y reportes | Anónimo; no obtiene cuenta ni permisos de Admin |

Los grupos `Administrador`, `Editor institucional` y `Moderador` se crean y
sincronizan en `post_migrate`, incluyendo permisos de `apps.debate`. Las asignaciones de grupos a cuentas son
deliberadas y deben hacerse por un superusuario en Django Admin. No se crea
automáticamente ninguna cuenta ni se marca un usuario como staff.

El acceso a login está limitado por Django Axes: cinco fallos desde la misma
dirección IP en 15 minutos causan una respuesta 429. Los intentos exitosos
reinician el contador. Este límite no reemplaza el rate limiting del proxy y
debe probarse con la IP que realmente recibe Django en el hosting.

## Principio de mínimo privilegio

- Para editar contenido, asignar `is_staff` y el grupo Editor institucional.
- Asignar Moderador a personal responsable de revisar aportes y reportes; la
  cuenta debe ser `is_staff=True` para ingresar al Admin.
- Reservar la eliminación y la gestión de usuarios a administradores
  autorizados.
- Las contribuciones anónimas no equivalen a publicación anónima inmediata:
  cada aporte queda pendiente hasta la aprobación de moderación.
- Revisar usuarios y grupos periódicamente; retirar `is_staff` y grupos cuando
  termine la responsabilidad.

Los permisos de contenido no reemplazan la protección HTTPS, CSRF ni las
medidas operativas de seguridad.
