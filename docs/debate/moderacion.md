# Moderación y participación juvenil

## Reglas visibles para participantes

Se solicita dialogar con respeto y argumentos. No se permiten insultos, acoso,
discriminación ni difusión de información personal. El formulario recomienda
usar un seudónimo y no solicita correo, nombre legal o contacto.

Un aporte no se publica al enviarse: queda pendiente hasta revisión humana. Se
puede responder a aportes publicados con un único nivel de anidación. Los
temas cerrados permanecen visibles, pero no aceptan nuevos aportes. Cualquier
persona puede reportar un aporte publicado por un motivo predefinido:

- spam o contenido fuera de tema;
- insulto, acoso o discriminación;
- información personal;
- información dudosa o engañosa;
- otro motivo.

El reporte no solicita nombre, correo, IP ni explicación libre. Los reportes
quedan pendientes para el equipo moderador.

## Flujo administrativo

1. Una persona participante envía el formulario protegido por CSRF.
2. Django valida el seudónimo, el texto, el límite de longitud, la pertenencia
   del comentario al tema y el nivel de respuesta.
3. `DebatePost.status` se guarda como `pending`; visitantes no lo pueden leer.
4. Una cuenta `is_staff` con grupo **Moderador** puede revisar y cambiar el
   estado del aporte o reporte en Django Admin. El moderador no puede borrar
   registros ni gestionar usuarios.
5. Solo el estado `published` es público. Los reportes conservan estado
   pendiente, revisado o desestimado. Las claves foráneas `PROTECT` evitan que
   borrar tema o aporte elimine el historial relacionado.

El Editor institucional administra consignas, pero no puede alterar aportes ni
reportes. Administrador tiene permisos de modelo; `PROTECT` impide eliminar
registros con hijos/reportes, pero los permisos no sustituyen una política
institucional de retención.

## Controles actuales y riesgos

- POST protegido por el middleware CSRF de Django.
- Validación de campos y máximo de 2.000 caracteres para aportes; el seudónimo
  tiene un máximo de 40 caracteres.
- Campo honeypot y separación mínima de 30 segundos entre envíos por sesión.
- Respuestas limitadas a un nivel.
- Sin cuenta de usuario, dirección IP, correo ni identificador de contacto
  almacenado en los modelos de participación.
- El contenido se representa con autoescape de Django; no se permite HTML
  enriquecido.
- Los estados públicos se consultan explícitamente; el contenido pendiente no
  aparece en portada, tema ni ficha.

El límite de sesión para aportes se puede evadir creando otra sesión y no
sustituye protección antispam o moderación operativa. Antes de abrir el sitio a
gran escala, FORAJ debe asignar responsables, validar el protocolo de respuesta
ante acoso o divulgación de datos, definir retención y eliminación de
aportes/reportes, agregar límites en proxy/WAF y probar recuperación de la base.
No se debe prometer respuesta inmediata ni anonimato frente a la infraestructura
de alojamiento; el diseño solo evita pedir o guardar identificadores de
participantes en estos modelos.
