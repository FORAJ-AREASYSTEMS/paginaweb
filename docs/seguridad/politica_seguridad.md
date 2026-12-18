# Política de seguridad inicial

**Estado:** controles iniciales para v0.1-alpha; no es una certificación ni una
garantía de ausencia de vulnerabilidades.

## Capa 1 — Acceso

- Django Admin requiere autenticación y `is_staff`; cada modelo además usa sus
  permisos estándar.
- Grupos con permisos mínimos se crean al migrar.
- Las páginas públicas solo aceptan GET/HEAD y no modifican contenido.
- No hay cuentas públicas, carga pública de archivos ni formulario de
  inscripción operativo.

## Capa 2 — Aplicación

- CSRF middleware sigue habilitado; el Admin usa formularios POST protegidos.
- El motor Django escapa variables de plantilla. Se evitan `safe` y concatenar
  HTML con datos no confiables.
- Las consultas de lectura usan Django ORM; no se construye SQL con cadenas.
- Los ModelForms del Admin aplican tipos, longitudes, opciones e imágenes del
  lado del servidor. Los modelos declaran validators y restricciones CHECK;
  cualquier escritura ORM programática futura debe llamar `full_clean()`
  antes de guardar, porque Django no lo ejecuta automáticamente en `save()`.
- CSP restrictiva bloquea scripts inline, objetos y framing; permite recursos
  locales y las dos fuentes remotas usadas por la interfaz.
- No se habilita un endpoint público de escritura hasta definir propósito,
  datos mínimos, validación, privacidad y límites de abuso.

## Capa 3 — Datos y archivos

- SQLite local se excluye de Git; secretos, medios y `staticfiles/` también.
- No se recopilan datos personales de visitantes. `TeamMember` contiene solo
  nombres, roles, citas, retratos y cuentas públicas de Instagram de
  integrantes directivos que el usuario indicó publicar; las filas públicas
  pasan por el campo `is_published`.
- La imagen de evento es opcional, solo se carga desde Admin, se limita a 5 MiB
  y se verifica como JPG/JPEG, PNG o WebP mediante Pillow.
- Se rechazan archivos con extensión no permitida, formato real no permitido,
  extensión/formato discordante o dimensiones por encima del máximo.
- En producción, aplicar límite de cuerpo en el proxy y servir medios desde una
  ubicación aislada con ejecución deshabilitada y `nosniff`.
- Las copias deben incluir SQLite y `private_media/`; los retratos del equipo
  forman parte de los estáticos versionados. Consulte el manual de instalación.

## Capa 4 — Infraestructura HTTP

- Con `DEBUG=false`, se requieren una clave larga/aleatoria y `ALLOWED_HOSTS`.
- HTTPS redirect y cookies Secure se activan por defecto fuera de DEBUG.
- HSTS se deja desactivado hasta comprobar TLS, dominios y subdominios; luego
  se puede habilitar gradualmente.
- Se configuran CSP, `X-Content-Type-Options`, política de referencia y
  `X-Frame-Options: DENY`.
- `SECURE_PROXY_SSL_HEADER` solo se configura detrás de un proxy confiable que
  sobrescriba la cabecera enviada por el cliente.
- WhiteNoise sirve estáticos recolectados; no sirve medios en producción.

## Capa 5 — Supervisión

- Las pruebas verifican acceso, roles, CSRF, validación de imagen, publicación,
  escape HTML y cabeceras.
- El logger `django.security` registra advertencias en consola; no se registran
  contraseñas ni cuerpos de formularios.
- Dependencias directas fijadas: Django 6.1.4, django-environ 0.14.0, Pillow
  13.0.0, psycopg[binary] 3.3.10 y WhiteNoise 6.12.0. Se retiraron
  python-dotenv y los paquetes Crispy Forms, no utilizados por el código.
- El 17/12/2026, pip-audit 2.10.1 con `-r requirements.txt` no encontró
  vulnerabilidades conocidas; `pip check` tampoco reportó dependencias rotas.
- Revisar alertas y dependencias nuevamente antes de cada despliegue.

## Límites y riesgos pendientes

- No hay limitador de tasa propio para Django Admin. Configurar rate limiting en
  el reverse proxy/WAF antes de exponer el login públicamente.
- No hay foro, contenido público enviado por visitantes ni flujo de
  moderación. No aceptar publicaciones hasta implementar controles adecuados.
- No se configuran HSTS/preload ni el dominio de producción porque aún no hay
  dominio, TLS o topología de proxy confirmados.
- No se ha hecho pentest, revisión externa, auditoría formal de privacidad ni
  prueba de restauración en un entorno de producción.
- El resultado de pip-audit solo refleja el advisory database consultado en la
  fecha documentada; no garantiza que no aparezcan avisos nuevos.
