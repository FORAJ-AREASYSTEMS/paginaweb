# Fuentes y tratamiento de noticias

## Proveedor

- **Servicio:** GDELT DOC 2.0 API.
- **Endpoint consultado:** `https://api.gdeltproject.org/api/v2/doc/doc`.
- **Información del proyecto:** <https://www.gdeltproject.org/data.html>.
- **Acceso:** la documentación del proyecto describe su base como gratuita y
  abierta; la integración no requiere una clave API.
- **Frecuencia:** caché Django de 15 minutos por temática. Se actualiza al
  vencimiento en la siguiente visita; no hay polling desde el navegador ni
  tarea de fondo.

GDELT es un índice y una base de metadatos de cobertura informativa. Esto no
convierte los artículos, fotografías o resúmenes de los medios enlazados en
contenido de FORAJ ni concede automáticamente derechos de republicación.

## Campos usados

Se conservan únicamente los campos necesarios para atribución y navegación:

- `title`: titular devuelto por el índice.
- `url`: enlace HTTPS a la publicación original.
- `domain`: dominio de la fuente.
- `seendate`: fecha/hora informada por GDELT.
- `sourcecountry`: país de origen del medio según GDELT.

No se descargan ni se publican `socialimage`, cuerpo del artículo o extractos.
No se generan resúmenes con modelos ni se inventa contenido. Cada tarjeta
enlaza al medio original y presenta la fecha en hora local de Buenos Aires.

Los titulares se atribuyen al dominio de su fuente y se muestran como enlaces,
pero no se afirma que la API otorgue una licencia sobre las obras de terceros.
La reutilización de imágenes o extractos requerirá un proveedor y términos que
autoricen expresamente esa reproducción.

## Filtros y categorías

Las categorías se traducen a términos de consulta configurados en
`apps/debate/news.py`. GDELT no garantiza que cada resultado pertenezca
editorialmente a esa categoría. Región y país filtran `sourcecountry`, que se
refiere al medio y no necesariamente al lugar del hecho. La interfaz y
`funcionamiento.md` explican esta limitación.

Se ordenan los resultados por fecha descendente y se eliminan duplicados por
URL exacta. La implementación admite hasta 50 artículos por consulta y no
retiene una copia permanente de las noticias.

## Fallos y protección operativa

- Timeout de red: 8 segundos.
- Respuesta máxima leída: 1 MB.
- Ante fallos comunes se aplica una pausa compartida de cinco minutos; ante
  HTTP 429 se respeta `Retry-After` dentro de un límite de una hora y se aplica
  un mínimo de quince minutos.
- Tras una respuesta exitosa se conserva una copia por temática durante 24
  horas. Si el proveedor falla, se puede mostrar esa última respuesta con su
  fecha original y un aviso de que está desactualizada. No se generan titulares
  de reemplazo; si no hay una copia exitosa, se presenta el error.
- Respuestas HTTP fallidas, JSON no válido o servicio no disponible: se registra
  un aviso sin volcar datos personales y se presenta un mensaje de error.
- Las credenciales no aplican a este proveedor; no hay claves expuestas ni
  variables secretas de noticias.
- La caché actual es local al proceso Django. Para varios workers se recomienda
  configurar una caché compartida antes del despliegue.

GDELT devolvió HTTP 429 durante la comprobación del 18/12/2026. La interfaz
debe tratar ese límite como indisponibilidad temporal, no como una respuesta
vacía exitosa; el fallback solo sirve titulares previos realmente obtenidos.
