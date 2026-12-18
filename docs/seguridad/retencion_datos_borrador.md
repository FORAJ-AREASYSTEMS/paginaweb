# Borrador de retención y privacidad

**Estado:** propuesta para revisión y aprobación institucional. No es una
política vigente, asesoramiento legal ni autorización para borrar registros.
No se ejecutan eliminaciones automáticas de aportes, reportes, solicitudes o
copias con este documento.

## Propuesta inicial

| Categoría | Situación actual | Plazo propuesto para aprobación | Acción técnica |
| --- | --- | --- | --- |
| Intentos fallidos de Admin | Axes registra datos operativos para bloquear por IP | Expiran a los 15 minutos; purga al menos cada hora | El comando existe; la programación en hosting está pendiente |
| Aportes pendientes de Debate | Alias y texto; pueden incluir datos personales no solicitados | Revisar en 30 días; borrar si quedan sin resolver por 90 días | Sin borrado automático; eliminar manualmente solo tras aprobación |
| Aportes rechazados | Texto y alias conservados para moderación | 180 días tras la decisión y luego eliminación, salvo retención justificada | No implementar hasta aprobar la política |
| Aportes publicados | Contenido público con alias | Mientras siga vigente y publicado; revisión anual y atención de solicitudes válidas | Moderación/despublicación manual; las relaciones `PROTECT` evitan cascadas |
| Reportes de Debate | Motivo y relación al aporte; sin identidad del reportante | 12 meses tras resolución; ampliar solo por incidente documentado | No hay tarea de purga; requiere flujo aprobado |
| Solicitudes de voluntariado/eventos | La aplicación no las recibe | No recopilar hasta aprobar campos, finalidad y requisitos para menores; propuesta de eliminación 90 días después del cierre | No existen modelos ni formularios propios |
| Archivos privados | Manual guardado en `private_media/` | Mantener mientras el recurso esté autorizado; revisar permisos y necesidad anualmente | Retiro manual controlado; no borrar el archivo original sin confirmar dependencias |
| Copias de seguridad | No hay calendario de producción configurado | Ventana móvil propuesta de 30 días, con cifrado y acceso restringido | No hay scheduler ni almacenamiento de producción configurados |
| Logs del hosting/WAF | Proveedor todavía no configurado | Acordar plazo mínimo operativo y máximo aceptable con el proveedor | Pendiente de dominio, contrato y plan Cloudflare |

## Reglas antes de aprobar

1. Nombrar responsables de privacidad, seguridad y moderación.
2. Confirmar si todos los participantes incluyen menores de 18 años. FORAJ ya
   confirmó que pueden participar menores; no habilitar nuevos campos de
   contacto, identidad o ubicación hasta que se revisen consentimiento,
   supervisión adulta y obligaciones aplicables.
3. Definir qué información se informa a participantes, cómo pedir acceso,
   corrección o eliminación y quién responde.
4. Confirmar si una obligación legal, de seguridad o una investigación activa
   requiere conservar un registro por más tiempo; registrar la razón y limitar
   el acceso.
5. Incluir los respaldos: eliminar un registro de la base principal no quita
   copias antiguas hasta que venza su ciclo. No prometer borrado inmediato de
   todos los medios de respaldo.
6. Aprobar plazos explícitamente y verificar el procedimiento en una copia de
   ensayo antes de automatizar borrados.

## Decisión actual del producto

Por indicación del usuario, FORAJ Web no añadirá formularios propios ni
recopilará datos personales nuevos por ahora; el formulario oficial continuará
externo. Este borrador no cambia esa decisión, no crea modelos y no ejecuta
ningún borrado de contenido o reportes.
