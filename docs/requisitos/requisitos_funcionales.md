# Requisitos funcionales FORAJ Web

## Alcance actual — v0.1-alpha

- Servir las páginas públicas desde Django.
- Mantener una estructura compartida mediante herencia de plantillas.
- Navegar entre Inicio, Conócenos, Eventos, Voluntariado, Debate, Preguntas y
  Buscar.
- Administrar eventos, oportunidades de voluntariado, FAQ, contenido
  institucional y perfiles del equipo directivo con Django ORM y Admin.
- Mostrar públicamente solo registros marcados como publicados.
- Filtrar localmente los enlaces del buscador por categoría.
- Mantener las rutas públicas en modo lectura; el sitio no recopila datos
  personales de visitantes ni recibe las respuestas del formulario externo.
- Ofrecer Django Admin en `/admin/`, con autenticación integrada.
- Aplicar grupos de permisos de contenido y restricciones de publicación.

## Requisitos de contenido

- Inicio: lemas, próximo evento, agenda regional, accesos, presentación y
  participación.
- Conócenos: historia, misión, visión, valores, directiva, perfiles y Manual.
- Los perfiles directivos publican nombre, cargo, cita, retrato y enlace al
  usuario de Instagram aportados por FORAJ.
- Eventos: calendario/listado, actividades y estado.
- Voluntariado: información, requisitos, inscripción y estado de convocatoria.
- Debate: temas, publicaciones y participación.
- Preguntas: respuestas organizadas y contacto.
- Buscador: resultados por categorías y acceso global.

El contenido institucional no confirmado debe permanecer pendiente hasta que el
equipo lo valide.

## Fuera de alcance de v0.1-alpha

- PostgreSQL como base activa (queda previsto por `DATABASE_URL`).
- Registro de personas o envío/almacenamiento de inscripciones.
- Foro real, cuentas públicas, anonimato, moderación operativa y publicaciones.
- Flujos de alta de contenido fuera del Django Admin.
- Buscador indexado de base de datos/documentos.

## Dependencias para versiones siguientes

- v0.2-alpha: contenido final, diseño responsive, buscador inicial probado y
  datos confirmados.
- v0.8-beta: PostgreSQL, formularios con finalidad definida y gestión
  administrativa ampliada.
- v0.9-rc: usuarios, debate, moderación, privacidad y pruebas integrales.
- v1.0: optimización, medios autorizados, documentación y despliegue.
