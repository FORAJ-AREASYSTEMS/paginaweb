# Checklist de producción

## Configuración

- [ ] `DJANGO_DEBUG=false`; no habilitar depuración en un host público.
- [ ] `DJANGO_SECRET_KEY` nueva, aleatoria, exclusiva y gestionada fuera del
  repositorio; configurar rotación.
- [ ] `DJANGO_ALLOWED_HOSTS` exacta y `DJANGO_CSRF_TRUSTED_ORIGINS` limitada a
  orígenes HTTPS usados.
- [ ] TLS probado de extremo a extremo; `SECURE_SSL_REDIRECT` y cookies Secure
  activos.
- [ ] HSTS gradual, después de verificar dominio y subdominios. No activar
  preload sin revisar su efecto operativo.
- [ ] Si existe proxy, asegurar que limpia/sobrescribe cabeceras; no confiar
  directamente en `X-Forwarded-For` ni `X-Forwarded-Proto`.
- [ ] Revisar CSP y cabeceras con una respuesta real del host.
- [ ] Definir y configurar la base de producción, credenciales, cifrado, ACL y
  monitoreo. PostgreSQL 19.0 pasó migraciones, transferencia de contenido y
  pruebas en esta estación local; esto no configura ni endurece una base
  productiva.

## Acceso y datos

- [ ] Crear cuentas individuales; revisar `is_staff`, grupos y superusuarios.
- [ ] Verificar Axes, su ventana/umbral y la IP real que ve la aplicación.
- [ ] Programar `python manage.py purge_expired_login_attempts` al menos cada
      hora; comprobar ejecución y salida en el hosting.
- [ ] Agregar rate limiting y mitigación DDoS en el borde.
- [ ] Asignar responsable de privacidad y aprobar finalidad/retención para
  cualquier nuevo formulario.
- [ ] Aislar `media/` y `private_media/`, deshabilitar ejecución y limitar
  cargas en proxy.
- [ ] Definir respaldos cifrados, frecuencia, retención, RPO/RTO y demostrar una
  restauración completa.

## Validación antes de release

```powershell
python manage.py check
python manage.py check --deploy
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python manage.py test apps.content apps.debate apps.security apps.site
python -m pip check
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

Ejecutar los comandos con las variables reales de una configuración de
staging/producción, sin imprimir secretos. Investigar cada advertencia; no
silenciar checks para conseguir un resultado verde. Registrar dominio, motor,
versiones, resultados, responsable y fecha. No marcar producción lista con
casillas pendientes.
