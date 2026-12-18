# Protección de datos y privacidad

## Datos actuales

| Datos | Finalidad | Exposición / minimización |
| --- | --- | --- |
| Contenido institucional y eventos | Información pública | Solo se muestra si está publicado |
| Perfiles directivos | Presentación institucional | Nombres, cargos, citas, foto y cuenta pública entregados para difusión |
| Aportes de Debate | Participación moderada | Seudónimo y texto; pendiente hasta moderación; sin email/IP de participante |
| Reportes | Moderación | Post, motivo y estado; no se guarda identidad del reportante |
| Accesos de Admin | Autenticación y control de abuso | Django mantiene usuarios/sesiones y Axes guarda datos de intentos; acceso restringido y ventana de conteo de 15 minutos |
| Archivos | Publicar material autorizado | Manual fuera de `MEDIA_ROOT`; imágenes de eventos validadas |

La aplicación no promete anonimato frente a proveedor de hosting, proxy,
registros de infraestructura o contenido que el propio usuario escriba. Los
moderadores deben revisar aportes en busca de datos personales antes de
publicarlos.

## Datos que no se recopilan todavía

No hay formulario propio de inscripción a eventos ni solicitud de
voluntariado, cuenta de visitante, perfil de usuario o registro de país. El
enlace oficial a Google Forms es externo y no envía sus respuestas a esta
aplicación. Antes de integrar esos flujos se deben aprobar: finalidad, campos
mínimos, responsable, aviso de privacidad, consentimiento/base legal,
destinatarios, plazo de retención y proceso de acceso/corrección/eliminación.

## Retención y derechos

No existe una política institucional aprobada de retención o atención de
solicitudes de titulares. No anunciar plazos ni garantizar borrado automático
de todos los datos hasta acordarlos. Las filas Axes vencidas se purgan con
`purge_expired_login_attempts`; el hosting debe ejecutar el comando al menos
cada hora. Los reportes y publicaciones se preservan mediante
`PROTECT`; una futura eliminación justificada debe pasar por un procedimiento
controlado, registrar la decisión sin conservar más datos personales de los
necesarios y verificar copias de respaldo conforme a política.

Los backups contienen la misma sensibilidad que la base y los medios. Limitar
el acceso, cifrarlos cuando salgan del dispositivo, definir vencimiento y
registrar restauraciones.
