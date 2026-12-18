# Preparación de borde Cloudflare

**Estado:** proveedor de borde seleccionado por FORAJ; no configurado. No hay
dominio ni origen de producción definidos. No se modificaron DNS, certificados,
WAF ni reglas de tráfico.

## Requisitos para configurar

- Dominio y zona Cloudflare activa; acceso administrativo controlado por FORAJ.
- Dirección de origen, proveedor/plan del hosting, puertos y método de
  despliegue. No compartir tokens, contraseñas ni secretos en el repositorio o
  el chat.
- Una ruta para acceder al origen solo desde Cloudflare o una VPN/allowlist
  administrativa; evitar que el servidor quede accesible directamente.
- Certificado TLS vigente entre visitantes y Cloudflare y entre Cloudflare y
  el origen. Usar modo **Full (strict)**; no usar Flexible.
- Revisar DNS, IPv4/IPv6, subdominios y cualquier servicio que no vaya a pasar
  por el proxy antes de activar HSTS.

## IP real, Django Axes y cabeceras

Django Axes identifica el cliente por la dirección remota del servidor. Si el
origen solo ve las IP de Cloudflare, el umbral de cinco fallos podría
compartirse entre visitantes. Configurar el reverse proxy del origen para
aceptar `CF-Connecting-IP` únicamente en solicitudes cuyo origen pertenezca a
los rangos oficiales actualizados de Cloudflare, y reescribir `REMOTE_ADDR`.
Bloquear el acceso directo al origen; de lo contrario, un cliente podría
suplantar cabeceras reenviadas. No confiar en `X-Forwarded-For` ni en cabeceras
Cloudflare desde cualquier dirección.

`SECURE_PROXY_SSL_HEADER` solo debe configurarse si el proxy local limpia y
reescribe la cabecera usada por Django para indicar HTTPS. Hacerlo sin esa
garantía puede permitir falsificar el estado de transporte seguro.

## TLS y cabeceras HTTP

1. Instalar y verificar certificado de origen y cadena TLS desde un entorno
   externo.
2. Confirmar que el origen rechaza tráfico directo no autorizado y HTTP claro.
3. Validar `SECURE_SSL_REDIRECT`, cookies Secure, CSRF y `ALLOWED_HOSTS` con el
   hostname real.
4. Mantener HSTS en cero durante pruebas; aumentarlo gradualmente solo tras
   confirmar todo el dominio y subdominios.
5. Revisar CSP y cabeceras de seguridad desde la respuesta del sitio real.

## WAF y limitación de solicitudes

- Activar primero reglas administradas compatibles con el plan, en modo de
  observación cuando esté disponible; revisar falsos positivos antes de
  bloquear.
- Configurar límites específicos para login y endpoints POST públicos, en
  coordinación con Django Axes y el intervalo de Debate. No usar una regla
  global que bloquee navegación legítima.
- Mantener logs mínimos; confirmar quién puede consultarlos y qué retención
  permite el plan contratado.
- Probar login, Admin, formularios, estáticos y descargas con reglas activas;
  documentar excepciones y mecanismo de reversa.

## Estado y tareas pendientes

Sin dominio y origen de hosting no es posible validar TLS, DNS, reglas WAF,
restricción de origen, comportamiento de IP o métricas. Estas tareas se
mantienen bloqueadas hasta disponer de un entorno de staging y aprobación del
responsable de FORAJ. Cloudflare no programa el comando Django de limpieza de
intentos; usar el scheduler del hosting para ejecutar
`python manage.py purge_expired_login_attempts` al menos cada hora.
