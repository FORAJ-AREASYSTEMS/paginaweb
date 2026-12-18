# Política e historial de migraciones

## Reglas operativas

1. No borrar, editar ni reordenar migraciones ya aplicadas.
2. Crear migraciones nuevas y aditivas; revisar `sqlmigrate`/`migrate --plan`
   antes de aplicarlas a datos compartidos.
3. Hacer copia verificable de base y archivos antes de cambios de esquema.
4. Probar migración y reversibilidad en una base aislada. Una migración
   reversible por Django aún puede borrar o alterar datos al revertir.
5. Hacer respaldos antes de ejecutar migraciones en producción; no usar
   `flush` ni `migrate <app> zero` sobre datos reales.

## Historial relevante

- `content.0001`–`0006`: contenido inicial, recursos de voluntariado y perfiles
  institucionales. La reversa de `0006` elimina perfiles semilla por su nombre
  de usuario de Instagram; los registros modificados que coincidan también se
  eliminarían.
- `content.0007` añade categoría institucional `objective`.
- `content.0008` inserta contenido institucional confirmado. Su reversa no
  elimina las filas.
- `content.0009` corrige misión/objetivo solo cuando aún coinciden exactamente
  con el texto anterior; su función reversa es específica.
- `debate.0001` crea temas, aportes y reportes; `debate.0002` carga dos temas.
  La reversa de `0002` elimina temas con slugs semilla. `PROTECT` bloquea esa
  eliminación si el tema ya tiene aportes.
- `debate.0003` cambia las relaciones de Debate a `PROTECT` para evitar
  cascadas que borren publicaciones, respuestas o reportes.
- `axes.*` crea y actualiza las tablas de registro de intentos de autenticación.

Las migraciones históricas reflejan decisiones de versiones anteriores; no
deben usarse como mecanismo para borrar contenido. En producción, tomar un
respaldo y ensayar la secuencia completa sobre una copia.

## Comandos

```powershell
python manage.py showmigrations
python manage.py migrate --plan
python manage.py makemigrations --check --dry-run
python manage.py migrate
```

El esquema y las migraciones se ejecutaron en SQLite y PostgreSQL 19.0. En la
estación Windows se migró además el contenido de la copia SQLite verificada:
coincidieron las claves primarias y los valores concretos de los modelos
institucionales y de Debate. No había cuentas de usuario en el origen. No se
trasladaron sesiones ni registros operativos de autenticación o administración.
Con la conexión PostgreSQL persistente pasaron `check`,
`makemigrations --check --dry-run` y 51 pruebas Django. Esto no valida
respaldos/restauración de PostgreSQL, ACL del hosting ni una migración
productiva.
