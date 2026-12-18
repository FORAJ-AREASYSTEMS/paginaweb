# Control de accesos

## Cuentas

Se conserva el usuario estándar de Django. No hay creación pública de cuentas
ni perfiles de miembros; no se asignan permisos desde el navegador público.
Las cuentas de operación deben ser individuales, tener contraseñas fuertes y
ser desactivadas cuando dejen de ser necesarias.

## Roles de contenido

| Grupo | Alcance |
| --- | --- |
| Administrador | CRUD de modelos de contenido y Debate; no administra usuarios/grupos por el solo hecho de pertenecer a este grupo |
| Editor institucional | Crea y modifica contenido y temas; no borra, publica aportes ni accede a reportes |
| Moderador | Revisa y cambia estado de aportes/reportes; no gestiona cuentas |
| Superusuario | Permisos globales de Django; acceso excepcional, limitado y revisado |

Todo acceso al Admin requiere `is_staff=True` además del permiso sobre el
modelo. Los grupos se sincronizan en `post_migrate`; no se crean cuentas
automáticamente.

## Protección de autenticación

Django Axes cuenta fallos por dirección IP, sin bloquear globalmente un nombre
de usuario que un tercero pueda atacar para provocar denegación de servicio.
Con cinco fallos dentro de 15 minutos devuelve HTTP 429; los intentos exitosos
reinician el contador. La ventana es móvil. La sesión web tiene máximo ocho
horas; no se fuerza cierre al cerrar el navegador.
No se conserva un historial separado de logins exitosos; los fallos se guardan
solo con los datos que Axes necesita para aplicar la ventana temporal.
Las filas vencidas se eliminan mediante
`python manage.py purge_expired_login_attempts`; programar el comando al menos
cada hora en producción. `--dry-run` permite revisar el recuento antes de
eliminar.

El IP registrado es información operativa de seguridad. No se confía en
`X-Forwarded-For` automáticamente. En producción, el servidor/proxy debe
reemplazar de manera confiable la dirección remota; si no, los clientes pueden
compartir la IP del proxy y competir por el umbral. Mantener también rate
limiting de borde y revisar la conveniencia de MFA para operadores.

## Revisión periódica

- Revisar usuarios `is_staff`, grupos y superusuarios.
- Retirar accesos inmediatamente ante salida o cambio de función.
- Confirmar que editores/moderadores solo ven sus modelos autorizados.
- Revisar acceso a intentos de login, respaldos y archivos privados.
- No compartir cuentas ni guardar credenciales en el repositorio.
