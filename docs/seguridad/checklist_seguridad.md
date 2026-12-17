# Checklist de seguridad y despliegue

## Antes de desplegar

- [ ] Crear una clave nueva, larga y aleatoria; guardarla fuera del repositorio.
- [ ] Configurar `DJANGO_DEBUG=false` y `DJANGO_ALLOWED_HOSTS` con hosts exactos.
- [ ] Configurar `DJANGO_SECURE_SSL_REDIRECT=true` y cookies Secure.
- [ ] Verificar TLS en el proxy. Solo configurar
      `DJANGO_SECURE_PROXY_SSL_HEADER` si el proxy limpia la cabecera externa.
- [ ] Configurar `DJANGO_CSRF_TRUSTED_ORIGINS` solo para orígenes HTTPS usados.
- [ ] Mantener HSTS en cero hasta verificar que todo el dominio funciona por
      HTTPS; después decidir `DJANGO_SECURE_HSTS_SECONDS`. No activar
      subdominios/preload sin revisar todos los subdominios.
- [ ] Verificar que la CSP permita solo orígenes necesarios; no añadir
      `unsafe-inline`, `unsafe-eval` ni comodines.
- [ ] Ejecutar `collectstatic`; servir `media/` desde almacenamiento aislado,
      sin ejecución y con límite de carga en proxy de 6 MiB o menor.
- [ ] Configurar rate limiting para `/admin/login/` en el proxy/WAF.
- [ ] Crear usuarios staff individualizados y asignar grupo de mínimo
      privilegio; no compartir cuentas.
- [ ] Preparar copia de SQLite/medios y comprobar restauración en entorno de
      ensayo.
- [ ] Ejecutar migraciones, pruebas y checks de producción.
- [ ] Auditar dependencias de nuevo y registrar la fecha/fuente.

## Comandos

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python manage.py test apps.content apps.site
python manage.py check --deploy
python -m pip check
.\.venv\Scripts\pip-audit.exe -r requirements.txt
```

`check --deploy` inspecciona el settings del proceso actual. La configuración
por defecto de desarrollo no es válida para despliegue y generará advertencias.
Configurar variables temporales de producción en el entorno de la consola antes
de ejecutarlo.

En la comprobación realizada con `DEBUG=false`, hosts y clave temporales y un
año de HSTS, solo quedaron W005 y W021 porque no se activaron inclusión de
subdominios ni preload. Se dejan pendientes a propósito. Si HSTS está en cero,
W004 también es esperado; no habilitar HSTS hasta que HTTPS esté probado.

## Advertencias HSTS esperadas

Con HSTS habilitado pero sin `SECURE_HSTS_INCLUDE_SUBDOMAINS` ni
`SECURE_HSTS_PRELOAD`, Django puede señalar W005/W021. Se dejan intencionalmente
sin activar: ambos requieren confirmar la disponibilidad HTTPS de todos los
subdominios y revisar el compromiso de preload. No silenciar estos checks a
ciegas.
