# Identidad visual FORAJ

## Dirección adoptada

La página de inicio incorpora el paquete de diseños y recursos gráficos
proporcionado para FORAJ en `foraj-assets.zip`. La composición mezcla formas
geométricas propias, el logotipo del paquete y texto HTML real en seis secciones:
principal, quiénes somos, origen, misión, objetivo y valores.

Los dos lemas se mantienen:

- De jóvenes para jóvenes.
- Hablamos el mismo idioma, construimos el mismo futuro.

Las imágenes de diseños completos y los textos exportados como imagen se usan
solo como referencia; no se muestran como fondo ni sustituyen contenido legible.

## Paleta de la propuesta

| Token | HEX | Uso |
| --- | --- | --- |
| Amarillo | `#FFC72C` | Portada, objetivo y valores |
| Amarillo claro | `#FFDF8A` | Origen |
| Naranja | `#FF6A13` | Detalles gráficos |
| Durazno | `#FFBE86` | Formas decorativas |
| Crema | `#FCF7F1` | Quiénes somos y fondo general |
| Blanco | `#FFFFFF` | Misión y chips de valores |
| Marrón | `#4A2512` | Texto y contraste |
| Naranja de títulos | `#DB5C0F` | Encabezados grandes en fondos claros |
| Naranja accesible | `#A94309` | Etiquetas pequeñas en fondos claros |

Esta paleta sustituye en la interfaz los colores digitales provisionales
anteriores. Es la paleta incluida en el paquete entregado; cualquier
correspondencia con un Manual o color institucional oficial debe confirmarse
con FORAJ antes de producción.

Para mantener contraste, los títulos sobre amarillo/amarillo claro y las
etiquetas sobre fondos amarillos usan marrón `#4A2512`. Las etiquetas pequeñas
en superficies claras usan `#A94309`, no el naranja original `#DB5C0F`, cuyo
contraste no es suficiente para texto pequeño. Los valores fueron contrastados
contra los fondos de estas secciones; esto no reemplaza una auditoría WCAG
completa.

## Tipografía

Poppins se sirve localmente desde `static/fonts/foraj/` en pesos 400, 600, 700
y 800, con `font-display: swap`. La interfaz ya no solicita Google Fonts ni
requiere hosts externos para tipografía. El paquete declara que Poppins está
bajo OFL; confirmar y conservar la licencia original en la distribución final.

## Logotipo y recursos

- `static/brand/foraj/logo-tarjeta.png`: logo centrado del hero.
- `static/brand/foraj/logo-principal.png`: logo en navegación, footer y favicon.
- `static/brand/foraj/decorations/`: formas PNG extraídas del paquete y colocadas
  con las coordenadas del manifiesto. Son decorativas, no tienen texto alternativo
  y se reducen en móvil.
- Los seis valores se presentan como texto HTML en chips CSS blancos para
  conservar lectura, selección y accesibilidad.

Los SVG conceptuales creados en la etapa anterior se conservan como archivos
históricos, pero ya no se usan en la interfaz.

## Componentes visuales

- Las secciones de identidad usan bordes geométricos recortados por su contenedor
  y mantienen el contenido por encima de las decoraciones.
- Las llamadas a la acción son redondeadas; las tarjetas y controles de las
  demás páginas conservan sus rutas y comportamiento.
- El contenido institucional suministrado se representa como HTML; los enlaces
  a Nosotros, Eventos y Voluntariado conservan las rutas Django actuales.
- El diseño incluye reducciones móviles y no anima automáticamente las formas.
