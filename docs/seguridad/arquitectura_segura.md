# Arquitectura segura por capas

## Componentes y límites de confianza

- **Navegador:** recibe páginas con escape Django y CSP local; no recibe
  secretos ni claves API.
- **Aplicación Django:** valida entradas y permisos, aplica CSRF, usa ORM,
  entrega archivos privados con una vista controlada y consulta GDELT por
  HTTPS desde el backend.
- **Base de datos:** en la estación Windows configurada, PostgreSQL 19.0
  persistente en `127.0.0.1:55432`; `DATABASE_URL` vive en un archivo privado
  bajo `%LOCALAPPDATA%` con ACL restringida al usuario, SYSTEM y
  Administradores. El clúster portable no es un servicio Windows y requiere
  inicio manual. SQLite sigue disponible para otras instalaciones. Se migró y
  verificó el contenido institucional y de Debate, y pasaron 51 pruebas; no se
  ha probado recuperación PostgreSQL ni producción. `.env` y archivos de BD
  están excluidos de Git.
- **Archivos:** imágenes en `media/`, manual en `private_media/`; la carpeta
  privada no tiene URL pública. En producción el servidor de archivos debe
  impedir ejecución.
- **Proveedor externo:** las respuestas GDELT son no confiables. Se valida el
  esquema, host, fecha, tamaño, cantidad y estructura; se muestra atribución
  derivada del host HTTPS y no se interpreta HTML.
- **Proxy/hosting:** no hay dominio ni proxy de producción confirmados. Solo
  confiar en cabeceras que el proxy sustituya y limitar solicitudes/cargas en
  el borde.

## Controles

1. **Configuración:** `DEBUG=False` por defecto; al desactivar depuración se
   exigen `DJANGO_SECRET_KEY` de longitud/entropía suficiente y hosts
   explícitos. En desarrollo, si la clave falta, Django genera una clave
   aleatoria de proceso; HTTPS redirect y cookies Secure quedan activos por
   defecto fuera de DEBUG.
2. **Autenticación:** backend estándar Django más Django Axes. Cinco fallos
   desde una IP en 15 minutos causan bloqueo temporal con código 429. La
   sesión expira a las ocho horas.
3. **Autorización:** roles Django por modelo; ser `is_staff` y tener los
   permisos adecuados son condiciones distintas. El Moderador no administra
   cuentas.
4. **Aplicación:** CSRF, validación de servidor, límites de entrada, ORM,
   escape de plantillas y CSP restrictiva.
5. **Datos:** restricciones e índices justificados; debate no almacena IP,
   email ni identidad legal del participante. Relaciones críticas usan
   `PROTECT`.
6. **Archivos:** validación de imagen/PDF, tamaño máximo, almacenamiento privado
   y descarga adjunta controlada.
7. **Operación:** respaldos cifrados y de acceso restringido, pruebas de
   restauración, revisión continua de dependencias y respuesta documentada a
   incidentes.

El comando `python manage.py purge_expired_login_attempts` elimina datos Axes
ya vencidos; se prueba con registros sintéticos y debe programarse al menos
cada hora en el hosting. La aplicación no incluye un scheduler.

La arquitectura reduce riesgos pero no los elimina. HSTS, proxy seguro,
monitoreo, cifrado de backups y disponibilidad deben configurarse en el
entorno real y verificarse allí.
