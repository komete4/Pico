---
Title: Inicio
Description: Aprende Pico con una web real de archivos Markdown, desde la instalación manual hasta los temas, el SEO y las copias de seguridad.
---

# Tus palabras. Tus archivos.

Esta web está hecha con Pico y archivos Markdown. Sin base de datos, panel de
administración ni JavaScript. Lo que lees vive en una carpeta.

Pico Lab es un manual hecho con el producto que explica. Cada página es un archivo
que puedes abrir, cambiar y reutilizar. La cabecera YAML guarda sus metadatos;
un tema Twig decide cómo presentarlos.

Empieza por [qué es Pico](%base_url%?que-es-pico) y la
[instalación manual](%base_url%?instalar). Si ya tienes tu copia abierta,
[publica una página de prueba →](%base_url%?publicar)

## Aprende a tu ritmo

1. **[Aprender](%base_url%?aprender):** primera página, carpetas, direcciones,
   Markdown, YAML y fechas. Con ejemplos de entrada y resultado.
2. **[Referencia](%base_url%?referencia):** configuración, Twig, plugins,
   SEO y medidas de rendimiento. Explicamos qué hace cada pieza.
3. **[Cuidar el sitio](%base_url%?cuidar):** seguridad, copias, migración,
   diagnóstico y publicación con personas o agentes externos.
4. **[Ejemplos editables](%base_url%?ejemplos):** ficha de proyecto, diario
   y recursos. Son contenido real, no capturas.

Los desplegables del menú funcionan sin JavaScript. El bloque de la página
actual aparece abierto; las vistas generales proponen un recorrido de lectura.

## Una carpeta, una web

Cada página es un archivo `.md`. El título y la descripción van al principio;
el texto, después. Al guardar, Pico lo sirve en la siguiente visita.

![Un archivo Markdown pasa por Pico y Twig y se convierte en HTML](%assets_url%/manual/archivo.svg)

Este sitio usa el mismo motor y las mismas siete librerías del candidato
instalable. No necesita servicios de IA. Una persona o un agente pueden escribir
los archivos; el motor no distingue quién los ha creado.

## Un proyecto con historia

Conservamos el trabajo de los autores de Pico, su licencia MIT y su filosofía
de publicación sencilla. Esta recuperación es experimental e independiente;
no implica una sucesión oficial.

[Lee la historia](%base_url%?historia), [conoce el proyecto](%base_url%?proyecto)
o consulta el [cuaderno de trabajo](%base_url%?cuaderno). M003 se integró como
`b506788`; ampliar este manual no implica una versión nueva del motor.

## Qué estamos comprobando

- Que una persona pueda instalar, editar y publicar sin aprender PHP o Composer.
- Que el sitio se pueda leer y recorrer con teclado, móvil y ampliación de texto.
- Que una actualización conserve contenidos y permita volver a la versión anterior.

Para instalar esta misma web, prepara el **ZIP independiente del manual**.
El ZIP nativo mínimo conserva su bienvenida y su tamaño propio. Ambos incluyen
las siete bibliotecas del motor. La [guía de instalación](%base_url%?instalar)
explica qué carpeta publicar, cómo fijar su dirección y cómo comprobar las
protecciones. No hace falta Composer en el alojamiento.

La demostración se evalúa primero en local; no declara un servicio publicado.
La documentación principal del mantenedor está en inglés y este manual en
español sirve para aprender y evaluar el producto. La
[hoja de ruta única](https://github.com/komete4/Pico/blob/revival/ROADMAP.md)
conserva los pendientes humanos, de piloto y de mantenimiento.
