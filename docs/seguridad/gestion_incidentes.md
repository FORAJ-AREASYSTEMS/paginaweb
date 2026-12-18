# Gestión inicial de incidentes

Este procedimiento es operativo y debe asignarse a responsables reales antes
de producción. No reemplaza asesoramiento legal ni el plan institucional de
notificación de incidentes.

## 1. Detectar y clasificar

Registrar hora y zona, servicio afectado, síntoma, alcance conocido y persona
responsable. Clasificar como mínimo: acceso no autorizado, exposición de
datos, abuso de Debate, archivo sospechoso, indisponibilidad o pérdida de
integridad. No incluir contraseñas, tokens, contenido privado innecesario ni
copias de datos en tickets abiertos.

## 2. Contener

- Revocar o desactivar las cuentas involucradas y rotar secretos expuestos.
- Restringir temporalmente el acceso al endpoint o recurso afectado en el
  proxy/hosting.
- Conservar evidencia mínima protegida antes de limpiar; no borrar logs ni
  ejecutar pruebas destructivas sobre la base original.
- Si se compromete un archivo, quitar su publicación y aislarlo fuera de la
  ruta servida.

## 3. Recuperar

Identificar un respaldo conocido y verificar fecha/integridad. Restaurar en
entorno aislado primero, ejecutar `migrate --check`, `check` y pruebas
pertinentes; después aprobar cambio controlado. Reconciliar por separado los
archivos almacenados con sus rutas de base de datos.

## 4. Cerrar y aprender

Documentar causa probable, servicios/datos afectados, mitigación, decisiones,
evidencias y acciones preventivas. Determinar con responsables institucionales
si hay obligaciones de comunicación. Revisar permisos, secretos, dependencias,
backups y controles que fallaron. No publicar detalles explotables ni datos
personales en la bitácora general.

## Contactos

Completar antes de producción: responsable técnico, responsable institucional
de privacidad, hosting/proveedor y autoridad de escalamiento. No hay contactos
de incidente configurados en este repositorio.
