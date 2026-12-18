# Diseño UI/UX FORAJ

## Navegación compartida

Todas las páginas públicas extienden `templates/base.html` y usan los mismos
includes de navegación y pie. En escritorio, el menú se presenta en línea con
texto fluido de 14 a 16 px y objetivos de 44 px de alto. Hasta 860 px se
convierte en un menú desplegable con controles de 48 px, operable por teclado.
El viewport CSS también cambia al ampliar el zoom del navegador, por lo que la
misma media query adapta la navegación sin JavaScript de detección de zoom.

Opciones: Inicio, Conócenos, Eventos, Voluntariado, Debate, Preguntas
frecuentes y Buscar. Buscar permanece disponible desde todas las páginas.

## Páginas

- **Inicio:** hero con el logotipo suministrado, seguido de las secciones de
  identidad Quiénes somos, Nuestro origen, Misión, Objetivo y Valores; luego
  próximo evento, actividades regionales, accesos rápidos y participación.
- **Conócenos:** historia, misión, visión, valores, tarjetas del equipo
  directivo con citas, retratos y enlaces individuales a Instagram; acceso al
  Manual de voluntariado.
- **Eventos:** calendario, actividades y detalles, actualmente como
  próximamente/pendientes.
- **Voluntariado:** estado de convocatoria, requisitos, tiempo de respuesta y
  vista previa del formulario.
- **Debate:** áreas previstas para temas y publicaciones, moderación y aviso de
  privacidad. Participación desactivada en alpha.
- **Preguntas frecuentes:** respuestas agrupadas por Participación y Eventos,
  más canal de contacto pendiente.
- **Buscar:** campo disponible globalmente y resultados agrupados por
  Organización, Actividades, Participación y Ayuda.

## Comportamientos en alpha

- El menú móvil actualiza `aria-expanded`, cierra al navegar y se cierra con
  Escape.
- La portada funciona como una presentación: muestra una sola sección a la
  vez y los controles flotantes permiten avanzar o retroceder. Respetan el
  movimiento reducido, anuncian el paso actual a tecnologías asistivas y se
  reorganizan en una fila en pantallas pequeñas. Si el contenido de una
  sección excede la altura disponible, se puede desplazar dentro de ella.
- El buscador filtra localmente los enlaces disponibles, sin distinción de
  mayúsculas ni acentos. No consulta base de datos.
- Eventos, convocatorias, FAQ, contenido institucional y perfiles del equipo
  se leen desde SQLite con el ORM; las páginas públicas omiten registros no
  publicados.
- La inscripción se enlaza al formulario externo oficial; el sitio no recibe
  ni almacena sus respuestas.
- Preguntas frecuentes usan `details/summary`.
- Los datos institucionales ausentes aparecen como pendientes, no se inventan.

## Accesibilidad y responsive

- HTML semántico, enlace para saltar al contenido, navegación y foco visibles.
- Etiquetas asociadas a campos, mensajes de estado con `aria-live` y textos
  alternativos para las imágenes de marca y los retratos del equipo.
- CSS Grid/Flexbox y media queries reorganizan las seis secciones de identidad,
  tarjetas, formularios, navegación y búsqueda. Las formas decorativas usan el
  manifiesto del paquete y reducen su tamaño en móvil.
- La tipografía Poppins y los elementos gráficos seleccionados se sirven como
  recursos estáticos locales; las formas decorativas se excluyen del árbol
  accesible.
- Verificación inicial realizada en viewports pequeños y de escritorio; falta
  auditoría formal con lector de pantalla y dispositivos reales.

## Pendientes de contenido

Revisar misión/visión/valores, eventos, zonas, requisitos y fechas de
inscripción. Los textos provisionales deben validarse antes de su publicación.
Los perfiles directivos, sus cuentas de Instagram y el Manual fueron
proporcionados y confirmados por el usuario.
