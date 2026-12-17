# Diseño UI/UX FORAJ

## Navegación compartida

Todas las páginas públicas extienden `templates/base.html` y usan los mismos
includes de navegación y pie. En escritorio, el menú se presenta en línea; en
pantallas pequeñas se convierte en menú desplegable operable por teclado.

Opciones: Inicio, Conócenos, Eventos, Voluntariado, Debate, Preguntas
frecuentes y Buscar. Buscar permanece disponible desde todas las páginas.

## Páginas

- **Inicio:** hero con ambos lemas, próximo evento, actividades regionales,
  accesos rápidos, presentación y participación.
- **Conócenos:** historia, misión, visión, valores, directiva, equipo y Manual.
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
- El buscador filtra localmente los enlaces disponibles, sin distinción de
  mayúsculas ni acentos. No consulta base de datos.
- Eventos, convocatorias, FAQ y contenido institucional se leen desde SQLite
  con el ORM; las páginas públicas omiten registros no publicados.
- La inscripción no tiene formulario activo ni campos personales: se informará
  cuando exista una finalidad, proceso y política de tratamiento confirmados.
- Preguntas frecuentes usan `details/summary`.
- Los datos institucionales ausentes aparecen como pendientes, no se inventan.

## Accesibilidad y responsive

- HTML semántico, enlace para saltar al contenido, navegación y foco visibles.
- Etiquetas asociadas a campos, mensajes de estado con `aria-live` y texto
  alternativo para imágenes de marca.
- CSS Grid/Flexbox y media queries reorganizan hero, tarjetas, formularios,
  navegación y búsqueda.
- Verificación inicial realizada en viewports pequeños y de escritorio; falta
  auditoría formal con lector de pantalla y dispositivos reales.

## Pendientes de contenido

Confirmar Manual, misión/visión/valores, nombres de directiva, eventos, zonas,
requisitos, fechas de inscripción, contacto y enlaces sociales. Los textos
provisionales deben revisarse antes de publicación.
