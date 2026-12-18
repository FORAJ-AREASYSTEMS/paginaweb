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

- **Inicio:** hero con el logotipo suministrado; Quiénes somos con Nuestro
  origen; Misión con Objetivo; Valores; agenda con participación; y accesos
  rápidos. Los temas relacionados se presentan juntos para evitar pasos breves.
- **Conócenos:** historia, misión, objetivo general, valores y ejes
  estratégicos del Manual en dos grillas equilibradas; el equipo se presenta
  en grupos de dos perfiles con citas, retratos y enlaces individuales a
  Instagram; el acceso al Manual y la invitación a las comisiones acompañan al
  último grupo.
- **Eventos:** calendario y tarjetas de actividades en una misma vista,
  actualmente con información de próximamente/pendiente.
- **Voluntariado:** estado de convocatoria, requisitos, recursos y formulario
  oficial reunidos en una grilla.
- **Debate:** presentación, temas, publicaciones, moderación y aviso de
  privacidad en una sola vista. Participación desactivada en alpha.
- **Preguntas frecuentes:** respuestas agrupadas por categoría y contacto
  institucional en una misma vista.
- **Buscar:** campo, ayuda y resultados agrupados por Organización,
  Actividades, Participación y Ayuda permanecen juntos para mantener el filtro
  dinámico sincronizado.

## Comportamientos en alpha

- El menú móvil actualiza `aria-expanded`, cierra al navegar y se cierra con
  Escape.
- Todas las páginas públicas funcionan como presentaciones por pasos: cada
  paso agrupa contenido relacionado en vez de asignar una pantalla a cada
  tarjeta o párrafo. Los controles flotantes permiten avanzar o retroceder,
  también hasta el pie institucional. Los botones se deshabilitan
  al llegar al primer o último bloque, respetan el movimiento reducido,
  anuncian el paso actual a tecnologías asistivas y se reorganizan en una fila
  en pantallas pequeñas. El desplazamiento normal no cambia de sección; si un
  bloque tiene más contenido que el alto disponible, se puede desplazar dentro
  de ese bloque.
- La cantidad de pasos es intencionalmente menor que la cantidad de tarjetas:
  Inicio usa 7 pasos y Conócenos 7 con los registros actuales; Eventos,
  Voluntariado, Debate, Preguntas frecuentes y Buscar usan 2 cada uno,
  incluido el pie institucional. Los grupos se mantienen semánticos y pueden
  desplazarse internamente si aumenta el contenido.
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

Historia, misión, objetivo general, valores y ejes estratégicos se cargaron
desde el Manual oficial aprobado. La visión no aparece como declaración en el
documento y permanece indicada como pendiente, sin inventar su contenido.
También faltan confirmar eventos, zonas, requisitos y fechas de inscripción.
Los perfiles directivos y sus cuentas de Instagram proceden del ZIP entregado.
