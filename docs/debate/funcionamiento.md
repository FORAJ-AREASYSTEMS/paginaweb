# Funcionamiento del apartado Debate

## Alcance implementado

El apartado está dividido en una portada, noticias, explorador de países y
debates participativos:

- `/debate/`: presentación, enlaces de acceso, últimos titulares disponibles y
  temas abiertos.
- `/debate/noticias/`: titulares externos, filtros por temática, región y país
  de origen del medio, fecha, fuente y enlace al artículo original.
- `/debate/paises/`: buscador y filtros regionales para los 193 Estados miembros
  de la ONU.
- `/debate/paises/<código ISO-3166-1 alpha-2>/`: ficha con nombre oficial,
  bandera, capital, región, idiomas registrados, monedas, superficie,
  coordenadas y fronteras terrestres cuando la fuente los contiene.
- `/debate/temas/<slug>/`: consigna, aportes publicados, respuestas de un nivel,
  formulario de aporte y reporte.

Las banderas se sirven como SVG locales desde `static/flags/`; no se solicitan
imágenes de banderas a servidores externos desde el navegador.

## Noticias

La aplicación consulta GDELT desde el servidor Django. El navegador no se
conecta directamente al proveedor. La respuesta se limita a titulares,
dominio, país de origen del medio, fecha y URL HTTPS original. No se guardan ni
se presentan imágenes, resúmenes o texto de artículos.

La consulta se conserva 15 minutos en la caché local de Django. Cuando vence,
la próxima visita que requiera esa temática vuelve a consultar el servicio.
No hay un proceso en segundo plano: sin visitas no se hacen consultas. Se
limitan las solicitudes a 8 segundos, la respuesta a 1 MB y cada respuesta a
50 resultados. Los títulos repetidos por URL se descartan.
Los errores del proveedor se guardan como estado explícito durante cinco
minutos. Para HTTP 429 se respeta `Retry-After` (con tope de una hora y mínimo
de quince minutos) para evitar recargas repetidas durante una limitación. Una
copia de la última respuesta exitosa por temática se conserva hasta 24 horas;
si GDELT no está disponible, se muestra esa copia con un aviso y su fecha
original. Sin una respuesta previa real, la interfaz muestra el error y no
inventa titulares.

Las categorías se implementan como búsquedas de términos en GDELT; no son una
clasificación editorial verificada. Los filtros geográficos usan el campo
`sourcecountry` de GDELT: identifican la ubicación del medio, no necesariamente
el lugar del hecho ni el país del que trata la noticia. La ficha de un país
repite esta limitación para no presentar esa asociación como verificada.

Ante una respuesta inválida, límite del proveedor, timeout o falta de conexión,
la interfaz muestra un estado explícito y no inventa titulares. La
disponibilidad depende del proveedor.

## Debates y participación

Los temas iniciales son consignas abiertas, no afirmaciones institucionales.
Personal con permisos editoriales puede crear temas, abrirlos, cerrarlos o
dejarlos como borrador desde Django Admin.

Visitantes pueden enviar un aporte con seudónimo y texto. No se solicita cuenta,
correo, nombre legal ni dirección IP. Los aportes, incluso las respuestas,
comienzan como `pending`; no se muestran hasta que una persona moderadora
autoriza su publicación. Se aceptan respuestas a aportes publicados con un solo
nivel de profundidad. Un tema cerrado solo permite lectura y reportes.

El endpoint usa POST con CSRF, validación de longitud, un campo honeypot y un
intervalo mínimo de 30 segundos por sesión entre envíos. Ese límite se puede
evadir creando otra sesión; antes de una exposición amplia se debe agregar
limitación en proxy/WAF.

El inicio de sesión de Django Admin usa Django Axes: cinco fallos desde una IP
en una ventana móvil de 15 minutos provocan un bloqueo temporal HTTP 429. La
aplicación no confía en cabeceras de IP reenviadas salvo configuración segura
del proxy.

## Migraciones y administración

```powershell
python manage.py migrate
python manage.py test apps.debate apps.content apps.security apps.site
```

`debate.0001_initial` crea temas, aportes y reportes.
`debate.0002_seed_open_topics` carga dos consignas iniciales sin aportes de
ejemplo. La administración de temas está en `Debates`; aportes y reportes se
revisan en sus modelos correspondientes en Django Admin. Los grupos se
sincronizan en `post_migrate`; asignar `is_staff` y el grupo a una cuenta sigue
siendo responsabilidad de un superusuario.

## Límites pendientes

- La renovación de noticias es por vencimiento de caché al recibir una visita,
  no una tarea de fondo.
- GDELT no entrega una síntesis editorial autorizada por este proyecto; no hay
  resúmenes ni imágenes.
- Los filtros geográficos son por procedencia de la fuente periodística, no por
  geolocalización del acontecimiento.
- La clasificación temática corresponde a términos de búsqueda; un resultado
  puede no ser pertinente y debe leerse en su medio original.
- No existe inicio de sesión público, verificación de identidad, antispam
  robusto, flujo de apelación ni política de retención aprobada.
- El contenido de usuarios requiere moderación humana y responsables
  institucionales antes de operar a escala.
