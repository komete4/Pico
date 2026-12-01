---
Title: Aprender Pico
Description: Un recorrido por archivos, Markdown, YAML, rutas y fechas para publicar tu primera web con Pico.
Language: es
Translations:
    en: en/learn/index
    es: aprender/index
---

# Aprende publicando.

Pico convierte archivos de texto en páginas web. Tú escribes el contenido;
el servidor PHP lo lee y un tema decide cómo presentarlo. No necesitas aprender
PHP para escribir una página. Sí necesitas saber dónde guardar los archivos y
qué partes de la instalación son públicas.

Este recorrido parte de una copia de laboratorio. Si aún no tienes una,
empieza por la [instalación manual](%base_url%?instalar). Trabaja en una carpeta
nueva, conserva el original y comprueba cada cambio en el navegador.

## Un orden que puedes seguir

1. [Tu primera página](%base_url%?aprender/primera-pagina): crea un archivo,
   cambia una frase y retíralo de nuevo.
2. [Archivos y rutas](%base_url%?aprender/archivos-y-rutas): organiza secciones,
   enlaza páginas y distingue una página oculta de información privada.
3. [Markdown](%base_url%?aprender/markdown): escribe títulos, listas, enlaces,
   imágenes, tablas y ejemplos de código.
4. [YAML](%base_url%?aprender/yaml): comprende el bloque que describe la página
   y aprende a corregir sus errores habituales.
5. [Metadatos y fechas](%base_url%?aprender/metadatos-y-fechas): elige qué título,
   descripción, autor y fecha recibirá el tema.

Cada lección incluye ejemplos que puedes copiar. Las páginas de
[ejemplos editables](%base_url%?ejemplos) completan el recorrido con una ficha de
proyecto, una entrada de diario y una página de recursos. Son contenido real de
esta web; puedes abrir sus archivos `.md` y ver cómo están hechos.

## Las tres piezas de una página

**El nombre del archivo** decide su identificador y su ruta. **El bloque YAML**
contiene datos como el título y la descripción. **El cuerpo Markdown** contiene
lo que el lector ve dentro del artículo. El tema combina esas piezas con la
navegación y el diseño compartidos.

Cambiar `Title` no cambia la dirección. Cambiar el nombre del archivo sí puede
cambiarla. Esta distinción evita enlaces rotos cuando empiezas a organizar una
web de verdad.

Al terminar, deberías poder explicar qué archivo has modificado, qué dirección
le corresponde y cómo restaurarlo. Si necesitas ayuda, apunta el paso concreto
que te ha bloqueado. Esa observación resulta más útil que afirmar que toda la
instalación ha sido fácil o difícil.
