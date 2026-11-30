---
Title: Copias, migración y rollback
Description: Guarda el sitio completo, prueba las actualizaciones en otra carpeta y conserva un regreso real a la versión anterior.
Language: es
Translations:
  en: "en/maintain/backups-and-migration"
  es: "cuidar/copias-y-migracion"
---

# Una copia que puedas restaurar.

Guardar sólo `content/` conserva los artículos, pero no todo el sitio. También
necesitas configuración, imágenes, temas, plugins y el motor con sus
dependencias para reproducir exactamente la versión que funcionaba. Una copia
sirve cuando sabes restaurarla, no sólo cuando existe un archivo ZIP.

## Antes de editar

Para cambiar una frase basta con copiar el archivo a un lugar fuera de la
instalación. Para preparar una instalación o actualización, conserva el
directorio completo con sus archivos ocultos, incluido `.htaccess`. Anota
también la URL pública, el document root, PHP y las reglas particulares del
alojamiento. Esas reglas pueden estar fuera de la carpeta de Pico.

Evita que la copia de seguridad sea descargable como `/copia.zip` o
`/index.md.bak`. Guárdala fuera del directorio publicado, con un nombre que
identifique su versión y un hash. Protege especialmente la configuración
si tu propia instalación guarda datos sensibles, aunque este manual recomienda
no entregarlos al tema.

Prueba a restaurar la copia en una carpeta de evaluación. Abre portada, una
página anidada y una imagen. Comprueba su título, sus acentos y su fecha.
Sin esa restauración no sabes todavía si la copia está completa.

## Actualizar el motor

1. Pausa las ediciones y conserva intacta la carpeta que funciona.
2. Verifica el hash del nuevo archivo e instala su `pico/` en otra carpeta.
3. Conserva el nuevo `index.php`, `lib/`, `vendor/` y `.htaccess`.
4. Sustituye el contenido de ejemplo por tus directorios completos de contenido,
   configuración, recursos y temas propios. Conserva los recursos que un tema
   reutilice; `lab` necesita también el CSS de `themes/default/`.
5. Aplica los cambios de configuración necesarios, en especial las fechas.
6. Prueba y acepta la carpeta nueva antes de cambiar la raíz publicada.

No mezcles un `vendor/` antiguo con un motor nuevo ni pegues una actualización
encima de un sitio en uso. Copiar sólo por encima del contenido de ejemplo
puede dejar páginas que nunca quisiste publicar. Los plugins y temas propios
requieren su propia revisión de compatibilidad.

## Fechas y sitios antiguos

En revival, `date_format` usa el prefijo `php:`. Por ejemplo,
`%Y-%m-%d` pasa a `php:Y-m-d`. Esa conversión concreta no traduce todos los
formatos regionales. Los nombres de meses y días de DateTime son ingleses;
elige salida numérica o un `Formatted Date` editorial si necesitas conservar
texto español. Consulta [metadatos y fechas](%base_url%?aprender/metadatos-y-fechas).

La [migración representativa](https://github.com/komete4/Pico/blob/revival/docs/revival/MIGRATION.md)
probó un sitio sintético con el tema histórico API 3, adaptador y contenido
anidado. No garantiza todos los sitios antiguos. Los cambios del analizador
Markdown pueden afectar a listas o HTML ambiguos: compara páginas reales de
tu sitio, además de comprobar que PHP no dé errores.

## Volver atrás

Si falla la aceptación, vuelve a apuntar el alojamiento a la carpeta anterior
intacta. El administrador debe considerar las cachés y OPcache de ese entorno.
Comprueba de nuevo las páginas clave y que el contenido fuente permanezca
protegido. No reconstruyas deprisa una versión vieja mezclando partes de ambas.

Si hubo ediciones después del cambio, guárdalas y reconcilia sus archivos antes
de volver a una fotografía anterior. La prueba automatizada de directorios
`old → new → old` cubrió un sitio sin ediciones concurrentes; no demuestra
publicación sin interrupciones ni con varios autores trabajando a la vez.

Para la primera sesión, ensaya una vuelta pequeña: cambia una frase, mírala
en el navegador y restaura el archivo original. Registra qué hiciste y cualquier
ayuda necesaria. Esa experiencia es más útil que marcar una casilla sin prueba.
