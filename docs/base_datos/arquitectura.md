# Arquitectura de datos — FORAJ Web v0.1-alpha

## Estado actual

La aplicación usa Django ORM y migraciones. En la estación Windows configurada,
Django usa PostgreSQL 19.0 en un clúster portable persistente limitado a
`127.0.0.1:55432`; la URL se guarda en
`%LOCALAPPDATA%\FORAJ\foraj.env`, fuera del repositorio. La instancia no está
registrada como servicio Windows y debe iniciarse manualmente después de un
reinicio. SQLite continúa disponible como valor predeterminado en instalaciones
sin `DATABASE_URL`.

El contenido de la copia SQLite local se trasladó a PostgreSQL y se compararon
claves primarias y valores de los modelos institucionales y de Debate. Las
migraciones, `check`, `makemigrations --check --dry-run` y 51 pruebas también
pasaron con la conexión PostgreSQL persistente. Esto no equivale a una
migración productiva ni a una prueba de respaldo/restauración de PostgreSQL.

Las entidades persistentes son `Event`, `VolunteerOpportunity`,
`VolunteerResource`, `FrequentlyAskedQuestion`, `InstitutionalContent`,
`TeamMember`, `DebateTopic`, `DebatePost` y `DebateReport`. Django aporta el
usuario estándar, grupos, permisos, sesiones y registro de cambios de Admin.
Django Axes registra intentos de autenticación para limitar intentos repetidos.

El catálogo de 193 miembros de la ONU es un dataset JSON versionado con
atribución/licencia documentada, no una tabla editable. Las noticias GDELT se
mantienen en caché temporal; no se persisten artículos. Los medios se guardan
fuera de la base: imágenes en `media/` y archivos privados de voluntariado en
`private_media/`.

## Decisiones de diseño

- Se conserva el usuario nativo de Django: no hay registro público ni perfil
  funcional que justifique un modelo de usuario personalizado.
- Se evitan por ahora inscripciones a eventos y solicitudes de voluntariado:
  no existe un flujo autenticado y faltan finalidad, campos mínimos, retención,
  aviso de privacidad y responsables aprobados.
- Los eventos mantienen una ubicación de texto; todavía no hay catálogo de
  ubicaciones, capacidad ni relaciones de inscripción.
- Las oportunidades no almacenan solicitudes ni categorías normalizadas.
- No se crea una tabla de noticias mientras el producto solo muestra
  metadatos de forma temporal y no se han definido los derechos de
  almacenamiento/retención del proveedor y de los medios originales.
- La lista de países permanece en el dataset con licencia; no se duplica en
  SQLite sin una necesidad de escritura o consulta relacional.
- Se conservan restricciones e índices existentes y se agregan migraciones
  aditivas. No se reescriben migraciones aplicadas.

## Evolución propuesta

La futura incorporación de inscripciones, solicitudes o noticias requiere
primero un diseño de propósito y permisos, campos mínimos, restricciones
únicas, retención y eliminación, trazabilidad y pruebas de restauración.
Cada entidad debe añadirse junto con su migración, validación, permisos y
pruebas; no se habilitará recolección de datos solo por crear una tabla.

Consulte [modelo entidad-relación](modelo_entidad_relacion.md),
[relaciones](relaciones.md), [diccionario de datos](diccionario_datos.md) y
[optimización](optimizacion.md).
