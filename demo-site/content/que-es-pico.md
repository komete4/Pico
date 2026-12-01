---
Title: Qué es Pico
Description: Qué hace un CMS de archivos, cuándo encaja Pico y qué tareas tendrás que resolver por otros medios.
Nav: Qué es
Language: es
Translations:
    en: en/what-is-pico
    es: que-es-pico
---

# Una carpeta puede ser una web.

Pico es un gestor de contenidos, o CMS, basado en archivos. El contenido vive en
texto legible, dentro de `content/`. El motor está escrito en PHP; lee esos
archivos, interpreta sus metadatos y genera HTML mediante una plantilla Twig.
No requiere una base de datos ni incluye una pantalla de administración.

## Qué ocurre en una visita

Al abrir una dirección, el servidor ejecuta `index.php`. Pico encuentra el
archivo de contenido correspondiente, separa la cabecera YAML del texto, aplica
Markdown y entrega el resultado al tema. El navegador recibe HTML y CSS. Los
archivos Markdown no deberían descargarse directamente: el servidor debe
proteger las fuentes, la configuración y las bibliotecas.

No es un generador estático: con la instalación descrita aquí, PHP participa en
cada petición de página. Tampoco es un editor colaborativo. Si dos personas
sobrescriben el mismo archivo al subirlo, Pico no resuelve ese conflicto.

## Tres piezas que puedes reconocer

| Pieza | Ejemplo | Qué decide |
| --- | --- | --- |
| Contenido | `content/hola.md` | Qué dices y qué metadatos tiene la página |
| Configuración | `config/config.yml` | Dirección del sitio, tema y opciones del motor |
| Presentación | `themes/lab/index.twig` | HTML, navegación, fechas y etiquetas SEO |

Las imágenes y los documentos públicos van en `assets/`. Las bibliotecas
incluidas en `vendor/` permiten interpretar Markdown, YAML y Twig. Publicar una
página no requiere editarlas. Un plugin es código PHP opcional: amplía el motor
y merece una revisión distinta de la que hacemos a una frase o una imagen.

## Para quién puede resultar útil

Encaja con un manual, una web de proyecto, un sitio personal o una colección
moderada de páginas que mantienes con un editor. Puedes copiar el sitio,
conservar versiones y trabajar sin conexión en tus textos. Un equipo también
puede usar Git para revisar cambios, aunque Git no es un requisito para empezar.

El coste de esa sencillez es conocer unas pocas convenciones: guardar como
UTF-8, respetar la sangría YAML, elegir direcciones y subir los archivos a un
alojamiento preparado. El contenido es portable, pero una plantilla Twig o un
plugin antiguo no se vuelven compatibles sólo por copiar sus carpetas.

## Lo que tendrás que resolver aparte

El paquete no trae cuentas, permisos editoriales, comercio electrónico,
formularios con envío, búsqueda de texto completo, estadísticas, comentarios,
programación de publicaciones ni subida de imágenes desde el navegador. Poner
una fecha futura no programa una publicación. Tampoco incluye IA: una persona
o un agente externo pueden escribir archivos, y Pico mostrará el resultado.

Estas funciones podrían requerir un tema, un plugin o un servicio externo.
Antes de añadirlos, valora su mantenimiento y privacidad. Para un catálogo
transaccional o un equipo que necesita permisos y edición simultánea quizá
convenga otro producto. No hay una comparación de velocidad o capacidad que
sirva para todos los sitios.

## Pico y Grav, como modelos de trabajo

Ambos pertenecen a la familia de CMS de archivos. Grav tiene su propio modelo
de configuración, temas y extensiones; su administración es un componente
opcional de su ecosistema. Pico propone aquí un recorrido reducido: editar
texto, usar un tema y publicar archivos. No medimos Grav en estas pruebas y no
afirmamos que Pico sea más rápido, más seguro ni más pequeño que una instalación
actual concreta. Para comparar tu caso, construye la misma web con las funciones
que necesitas y mide también el tiempo de mantenerla. La
[documentación oficial de Grav](https://learn.getgrav.org/2/basics/what-is-grav)
describe su enfoque.

Continúa con [instalar](%base_url%?instalar), o ve directamente a
[la estructura de archivos](%base_url%?aprender/archivos-y-rutas).
