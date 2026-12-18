# Explorador de países de la ONU

## Conjunto de Estados

El explorador incluye **193 Estados miembros**. La lista se deriva del campo
`unMember` de `mledoze/countries`. Esa fuente marca también `VA` (Ciudad del
Vaticano/Santa Sede) como miembro; se excluye expresamente porque no aparece en
la lista oficial de miembros, cuyo total es 193:

- Lista oficial ONU: <https://www.un.org/en/about-us/member-states>.
- Datos utilizados: <https://github.com/mledoze/countries>.
- Licencia de la base de datos: Open Database License 1.0 (ODbL), copia en
  `apps/debate/data/ODbL-1.0.txt`.
- Banderas SVG: <https://github.com/lipis/flag-icons>, licencia MIT, copia en
  `static/flags/LICENSE.txt`.
- Fecha de descarga de esta versión: 18/12/2026.

El archivo derivado está en `apps/debate/data/onu_members.json`; conserva los
nombres de origen, los datos geográficos y el aviso de procedencia. Se
redistribuye bajo ODbL 1.0 y mantiene el vínculo a la fuente original. Las
obligaciones de la licencia deben conservarse si se modifica o redistribuye la
base derivada.

No se incluyen los Estados observadores como miembros. En particular, la Santa
Sede y el Estado de Palestina no aparecen en la cuadrícula de los 193 Estados.
No se crea una categoría de observadores en esta versión.

## Campos y presentación

Los datos disponibles por país comprenden código ISO alpha-2, nombres común y
oficial, capital, región y subregión, idiomas recogidos por la fuente, monedas,
superficie, coordenadas y fronteras terrestres. La fuente no aporta población.
El campo de idiomas se rotula **“Idiomas registrados”**: el dataset no garantiza
que cada idioma listado sea jurídicamente oficial.

Las banderas SVG se sirven desde archivos locales de `lipis/flag-icons`,
seleccionados por código ISO alpha-2; se conserva el aviso MIT. La cuadrícula
está ordenada alfabéticamente por nombre en español, con búsqueda de nombre
español/inglés y filtro por región.

## Actualización y límites

El JSON es una copia local versionada; no se consulta una API en cada visita.
Para actualizarlo, descargar una versión nueva de la fuente, revisar la
licencia, confirmar el total y los miembros contra la página oficial de la ONU,
regenerar el archivo y ejecutar las pruebas de `apps.debate`.

Los datos pueden diferir en transliteración, nombres oficiales o fronteras
respecto de fuentes gubernamentales. La ficha advierte que puede
haber datos incompletos o desactualizados. Para decisiones oficiales se deben
consultar las autoridades correspondientes.
