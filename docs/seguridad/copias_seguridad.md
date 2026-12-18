# Copias de seguridad y recuperación

## Alcance

Para SQLite respaldar la base, `media/` y `private_media/` como un conjunto
coherente. El PDF y las fotos privadas no están dentro del archivo SQLite. La
base incluye usuarios/roles, publicaciones y datos operativos de Django Axes.
Para PostgreSQL se deberá documentar `pg_dump`/restauración y respaldos del
almacenamiento de archivos por separado. Aunque migraciones y pruebas Django
pasaron en un clúster temporal, no se ha ensayado respaldo/restauración
PostgreSQL.

## Procedimiento SQLite

La API `sqlite3.Connection.backup()` permite una copia consistente mientras la
aplicación está activa. Usar destino fuera del repositorio, con ACL de acceso
restringido y cifrado si sale del equipo. No guardar claves de cifrado junto
con la copia.

```powershell
$backupName = "foraj-backup-" + (Get-Date -Format "yyyyMMdd-HHmmss")
$backupRoot = Join-Path $env:USERPROFILE $backupName
New-Item -ItemType Directory -Path $backupRoot | Out-Null
$env:FORAJ_DB_BACKUP = Join-Path $backupRoot "db.sqlite3"
python -c "import os,sqlite3; source=sqlite3.connect('db.sqlite3'); target=sqlite3.connect(os.environ['FORAJ_DB_BACKUP']); source.backup(target); target.close(); source.close()"
python -c "import os,sqlite3; db=sqlite3.connect(os.environ['FORAJ_DB_BACKUP']); print(db.execute('PRAGMA integrity_check').fetchone()[0]); db.close()"
if (Test-Path .\media) { Copy-Item .\media (Join-Path $backupRoot "media") -Recurse }
if (Test-Path .\private_media) { Copy-Item .\private_media (Join-Path $backupRoot "private_media") -Recurse }
```

Continuar solo si `integrity_check` imprime `ok`. Proteger también la consola y
la carpeta de destino; verificar que la copia de archivos no omita el Manual.
No se configura una frecuencia automática: el responsable de operación debe
definir frecuencia, retención, almacenamiento fuera del equipo y monitoreo.

## Restauración

1. Aislar el servicio y conservar la base actual para análisis.
2. Copiar la base respaldada a un destino temporal; ejecutar
   `PRAGMA integrity_check`.
3. Restaurar la base en entorno aislado, aplicar `migrate --check`, ejecutar
   `manage.py check` y pruebas.
4. Restaurar `media/` y `private_media/` del mismo punto de respaldo y verificar
   manualmente los recursos publicados.
5. Obtener aprobación para la restauración productiva y documentar el resultado.

## Evidencia y estado

El 18/12/2026 se ejecutó el ciclo en dos contextos locales: una base Django
sintética temporal y la base SQLite local actual con sus archivos reales de
`media/` y `private_media/`. En el ensayo real se generó una copia SQLite, se
restauró a otro archivo, `PRAGMA integrity_check` devolvió `ok`, coincidieron
los hashes de los archivos copiados y Django pasó `migrate --check` y `check`.
El conjunto temporal (incluidos los archivos privados) se eliminó al terminar.

Esta prueba no usó un servidor de producción ni verificó ACL/permisos,
cifrado, medios del hosting o RPO/RTO. La restauración integral de producción
sigue pendiente.

## PostgreSQL local — estado del 18/12/2026

Se conservó la copia previa a la migración en
`%LOCALAPPDATA%\FORAJ\backups\pre-postgresql-cutover-20261218-144748`; la base
SQLite original no se modificó ni eliminó. Se migró desde esa copia a la
instancia PostgreSQL local y se verificaron los registros de contenido y
Debate. La configuración privada de conexión está en
`%LOCALAPPDATA%\FORAJ\foraj.env`; su ACL está protegida para el usuario actual,
SYSTEM y Administradores.

No se ha probado `pg_dump` seguido de una restauración PostgreSQL, ni una copia
integral de los archivos locales junto con una restauración PostgreSQL. No
considerar la recuperación PostgreSQL, el almacenamiento externo, el cifrado,
la programación de respaldos o la recuperación de producción como completados.
