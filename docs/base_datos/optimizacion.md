# Optimización y rendimiento de datos

## Medidas existentes

- Los filtros públicos usan QuerySets del ORM; no se construye SQL con cadenas
  ni se usa `raw()`/`extra()`.
- Los índices se limitan a filtros y ordenamientos existentes:
  (`is_published`, `event_date`) para eventos,
  (`is_published`, `published_at`) para oportunidades,
  (`is_published`, `category`) para FAQ y contenido, y combinaciones de tema,
  estado y fecha para Debate.
- Django Admin pagina sus listados en lotes de 50.
- Las respuestas de Debate se cargan con `Prefetch`, evitando consultas por
  respuesta.
- El servicio GDELT impone timeout de 8 segundos, máximo de 1 MB por respuesta,
  máximo de 50 noticias, deduplicación por URL y caché de 15 minutos. Los
  errores se cachean cinco minutos; el caché actual es local al proceso.
- El catálogo de 193 países es pequeño, está ordenado y se carga desde un
  archivo versionado.

## Límites actuales

- Listados de eventos, preguntas, oportunidades y respuestas de Debate no
  tienen paginación pública; el volumen actual es pequeño, pero el crecimiento
  debe medirse y paginarse antes de una campaña de participación amplia.
- La búsqueda de noticias solicita un feed remoto en la primera consulta de
  cada proceso y tema. En varias instancias, el caché local no coordina
  solicitudes; considerar caché compartido cuando exista infraestructura.
- No se dispone de métricas de producción, cardinalidades reales o planes de
  consulta PostgreSQL; no se agregan índices especulativos.
- SQLite es apropiado para desarrollo, no se ha validado concurrencia de
  escritura bajo carga.

## Verificación y criterios

Antes de añadir un índice, comparar el filtro/ordenamiento con un conjunto
representativo y revisar `QuerySet.explain()` en el motor destino. Usar
`select_related` para relaciones FK y `prefetch_related` para relaciones
múltiples. Medir recuentos de consultas con tests y evitar cargar columnas
grandes si no se muestran. Cualquier paginación debe conservar filtros y
accesibilidad.

No se declara rendimiento de producción probado: todavía no hay entorno,
volumen de carga ni objetivo cuantitativo acordado.
