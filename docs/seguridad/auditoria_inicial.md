# Auditoría inicial — 18 de diciembre de 2026

## Alcance y método

Revisión de la configuración Django, modelos y relaciones, migraciones,
formularios, vistas, Admin, archivos, permisos, dependencias, consultas y
documentación. Se ejecutaron comprobaciones Django, pruebas específicas y
`pip-audit`. Esto es una revisión defensiva del repositorio, no un pentest,
certificación ni garantía de ausencia de vulnerabilidades.

## Hallazgos iniciales y resolución

| Gravedad | Hallazgo | Estado |
| --- | --- | --- |
| Alto | `DEBUG` predeterminado era `True`; una variable omitida podía iniciar con configuración de depuración | Corregido: ahora el predeterminado es `False`; se requieren clave y hosts explícitos. En desarrollo, una clave ausente se genera al iniciar y no es una clave persistente |
| Alto | Login de Admin no limitaba intentos fallidos | Corregido: Django Axes bloquea por IP tras 5 fallos durante una ventana móvil de 15 minutos; respuesta 429 |
| Medio | Sesiones conservaban el valor predeterminado de Django (dos semanas) | Corregido: expiración máxima de ocho horas |
| Medio | Borrar tema/aporte podía borrar por cascada aportes, respuestas y reportes | Corregido: relaciones de Debate usan `PROTECT`; migración `debate.0003` |
| Medio | Se confiaba en el campo `domain` de una respuesta de noticias aunque el enlace podía apuntar a otro host | Corregido: la atribución visible se deriva del host de la URL HTTPS validada |
| Bajo | Enlaces HTTPS institucionales aceptaban credenciales embebidas o puertos inválidos | Corregido: se rechazan credenciales, host ausente y puertos mal formados |
| Bajo | `.gitignore` cubría el archivo SQLite local principal pero no todas las variantes SQLite/WAL | Corregido: se ignoran `*.sqlite3*` y `*.db*`; no se encontraron bases de datos rastreadas por Git |

## Estado verificado

- Django 6.1.4 y Python 3.14. En la estación Windows, Django usa PostgreSQL
  19.0 persistente en localhost, con credenciales en `%LOCALAPPDATA%` y acceso
  restringido; no es un servicio Windows ni un despliegue productivo. SQLite
  sigue disponible en otros entornos mediante la configuración predeterminada.
- El contenido institucional y de Debate de la copia SQLite verificada se
  migró a PostgreSQL y se comparó por clave primaria y valores. No había
  usuarios en el origen; sesiones y registros operativos no se trasladaron.
- Los modelos actuales cubren contenido institucional y Debate. Se utiliza el
  usuario nativo de Django; no hay perfiles ni registro público.
- CSRF middleware, autenticación nativa, validadores de contraseña,
  restricciones de base, CSP, `X-Frame-Options`, `nosniff` y `Referrer-Policy`
  están habilitados.
- Las imágenes se validan por extensión, formato real, tamaño y dimensiones.
  El PDF privado se almacena fuera de `MEDIA_ROOT` y se sirve como adjunto solo
  si está publicado.
- Las páginas institucionales son de solo lectura; aportes y reportes de
  Debate usan POST con CSRF, límites de longitud y moderación previa.
- Las noticias se consultan desde backend con timeout, tamaño máximo, caché y
  validación de URL. No se evalúa HTML recibido ni se descargan imágenes de
  noticias.
- `manage.py check`, `makemigrations --check --dry-run` y las 51 pruebas de
  `apps.content`, `apps.debate`, `apps.security` y `apps.site` pasaron tanto
  con SQLite como en PostgreSQL local. `pip check` también pasó.
  `pip-audit` no encontró avisos conocidos el 18/12/2026. Volver a consultar
  advisories antes de cada despliegue. El `check --deploy` con el `.env` local
  informa advertencias propias de desarrollo; con valores temporales tipo
  producción solo informó W004. HSTS permanece desactivado porque no se han
  confirmado dominio, TLS y subdominios.

## Riesgos pendientes

1. No existe política aprobada de retención, solicitud de borrado, apelación de
   moderación o respuesta a incidentes.
2. Axes conserva datos operativos de fallos de login (incluida IP) para
   limitar abuso. El comando de purga y su prueba existen; falta programarlo y
   verificarlo en el hosting, y configurar el proxy para no identificar toda
   la plataforma con una IP compartida.
3. El límite Axes por IP puede afectar usuarios detrás de NAT; no sustituye un
   limitador de borde/WAF, MFA ni monitoreo.
4. No hay tablas ni flujos para inscripción a eventos, solicitudes de
   voluntariado, perfiles de usuarios, noticias o países. No se deben recopilar
   esos datos hasta acordar propósito, minimización y retención.
5. No existe registro de auditoría transversal para cambios hechos fuera de
   Django Admin. `LogEntry` no cubre escrituras directas por ORM o SQL.
6. La copia/restauración se probó primero en una base sintética y después en la
   base SQLite local actual con sus archivos locales de `media/` y
   `private_media/`; la integridad fue `ok`, los hashes de los archivos
   coincidieron y Django pudo abrir el esquema restaurado. No se ha ensayado la
   recuperación de una base del hosting ni sus ACL/permisos.
7. Listas públicas de Eventos, FAQ, oportunidades y respuestas no están
   paginadas. Sin mediciones de volumen no se agregan índices especulativos.
8. No se ha probado respaldo/restauración PostgreSQL, instancia productiva,
   carga, proxy/TLS real ni revisión externa. El traslado probado corresponde
   solo a los datos locales de contenido; los registros operativos y la
   recuperación de producción requieren evaluación separada.

## Clasificación residual

No se identificó un hallazgo crítico confirmado en el código revisado. La
configuración de producción sigue siendo un riesgo alto si se despliega sin
configurar secretos, hosts, HTTPS, proxy y respaldos. Este diagnóstico debe
actualizarse con la configuración y evidencia reales del hosting antes de
publicar.
