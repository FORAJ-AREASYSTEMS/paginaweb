# Política de seguridad — FORAJ Web v0.1-alpha

**Estado:** controles preventivos iniciales. No es una certificación ni una
garantía de ausencia de vulnerabilidades. El entorno de producción todavía no
está definido ni verificado.

## Acceso y autenticación

- Django Admin requiere autenticación, `is_staff` y los permisos del modelo.
- Se utiliza el usuario nativo Django; no existe registro público.
- Django Axes limita el login: 5 intentos fallidos desde una IP dentro de una
  ventana móvil de 15 minutos; bloquea temporalmente con HTTP 429. Un login
  correcto reinicia los fallos. El almacenamiento registra datos operativos
  necesarios para este control.
- Las sesiones vencen a las 8 horas. Cookies Secure y HTTPS redirect quedan
  activos por defecto al deshabilitar DEBUG.
- Grupos de mínimo privilegio se sincronizan en `post_migrate`; revisar
  `docs/seguridad/control_accesos.md`.

## Aplicación y datos

- Middleware CSRF habilitado; páginas de lectura aceptan GET/HEAD. Los POST de
  Debate requieren CSRF y aportes pasan por moderación humana.
- Templates mantienen autoescape; no se inserta HTML recibido como contenido
  confiable. Consultas de aplicación usan ORM, no SQL dinámico.
- Los formularios aplican tipos, longitudes y validaciones de archivo. Las
  invariantes críticas también tienen constraints. `save()` no ejecuta
  `full_clean()` automáticamente.
- CSP restrictiva, `X-Content-Type-Options`, `Referrer-Policy` y
  `X-Frame-Options: DENY` están configurados para contenido local.
- Las relaciones de Debate usan `PROTECT` para evitar pérdida accidental de
  publicaciones, respuestas y reportes.
- No se recopilan campos de identidad/contacto en Debate. Axes almacena
  datos operativos de intentos fallidos; el comando de purga elimina filas
  expiradas y debe programarse cada hora. La política institucional global de
  retención sigue pendiente.

## Archivos e integraciones

- SQLite, variantes de base de datos, `.env`, medios y `staticfiles/` están
  excluidos de Git.
- Las imágenes se limitan a 5 MiB y 40 MP y se verifican con Pillow. PDFs se
  limitan a 10 MiB y se comprueba su firma básica; esto no es análisis
  antimalware.
- El Manual usa `PrivateVolunteerStorage`, fuera de `MEDIA_ROOT`; la descarga
  requiere que el recurso esté publicado. En producción, aislar también los
  medios y deshabilitar la ejecución.
- GDELT se consulta en backend por HTTPS con timeout, tamaño y cantidad
  acotados, validación, caché temporal y atribución derivada del host del
  enlace. Nunca se ejecuta HTML externo.

## Configuración e infraestructura

- `DEBUG=False` es el predeterminado. Sin DEBUG se exigen clave larga y
  `ALLOWED_HOSTS` explícitos; el entorno local conserva su `.env`.
- HTTPS redirect y cookies Secure se habilitan por defecto sin DEBUG. HSTS se
  mantiene desactivado hasta validar dominio, TLS y subdominios.
- No se confía en cabeceras de proxy salvo que un proxy confiable las
  sobrescriba. El host real debe definir rate limiting de borde, mitigación
  DDoS, TLS, respaldos cifrados y monitoreo.
- WhiteNoise sirve estáticos recolectados, no medios.

## Verificación y límites

- `manage.py check`, pruebas de modelos, permisos, CSRF, moderación, archivos y
  noticias, `pip check` y `pip-audit` se ejecutan según el checklist.
- La revisión no incluye pentest, revisión externa, carga, hosting real,
  cumplimiento legal ni restauración de una copia de producción.
- No existe política aprobada de retención, eliminación, apelación o respuesta
  de incidentes. Tampoco se habilitan inscripciones ni solicitudes propias
  hasta que se definan sus necesidades de privacidad.
- Axes por IP puede afectar usuarios detrás de NAT; no sustituye un WAF ni MFA.
- Revisar dependencias y configuración antes de cada despliegue. Los resultados
  de herramientas corresponden a una fecha y no predicen avisos futuros.
