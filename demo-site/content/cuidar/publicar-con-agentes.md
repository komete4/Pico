---
Title: Publicar con humanos y agentes
Description: Un flujo de revisión de Markdown para personas y agentes externos, con Git opcional y sin servicios de IA dentro de Pico.
Language: es
Translations:
  en: "en/maintain/publish-with-agents"
  es: "cuidar/publicar-con-agentes"
---

# El archivo es la entrega.

Una persona, un editor visual o un agente externo pueden producir el mismo
Markdown. Pico no llama a un modelo, no recibe una clave de IA y no sabe quién
escribió el artículo. El resultado se publica cuando el archivo aprobado entra
en el `content/` que el servidor está leyendo.

La herramienta de escritura y el motor tienen trabajos distintos. Puedes
usar un agente para proponer una guía y seguir publicando a mano por SFTP.
También puedes escribir sin agentes y versionar los archivos con Git. Ninguna
de esas decisiones exige añadir un servicio al CMS.

## Un ciclo pequeño

1. Define tema, público, archivo de destino y fuentes verificables.
2. Escribe en una carpeta de trabajo fuera de la instalación publicada.
3. Revisa hechos, tono, licencia y cualquier dato que no deba hacerse público.
4. Comprueba YAML, enlaces, imágenes, encabezados y el HTML resultante en una copia.
5. Guarda el original y copia sólo los archivos aceptados al sitio.
6. Abre la URL real y restaura la copia si algo falla.

No trates una carpeta `_borradores` dentro de `content` como almacén secreto.
Un artículo puede incluir HTML; revisa también etiquetas y destinos de enlaces,
no sólo lo que parece texto al abrirlo en un editor.

## Una petición acotada

Este encargo se puede adaptar y copiar:

> Escribe una página de Pico sobre el cuidado de una pequeña web. Entrega sólo
> `content/cuidado-basico.md` como UTF-8, con Title, Description y un encabezado
> principal. Usa ejemplos comprobables y enlaces portables de Pico. Conserva
> los metadatos existentes si editas un archivo. No incluyas datos privados.
> Trabaja en una copia y muestra el cambio y su previsualización antes de
> sustituir el original. No cambies configuración, tema, PHP ni dependencias.
> No envíes, despliegues ni publiques fuera de esa copia.

Ajusta el alcance cuando sí necesites imágenes u otros archivos. Una revisión
humana puede rechazar una frase correcta técnicamente que no encaje con el
público, además de detectar errores. Las fuentes que propone una IA necesitan
la misma comprobación que las de cualquier borrador.

## Git es opcional

Para un primer ejercicio basta una copia identificada del archivo. Git añade
historial, comparación y una forma de revisar cambios antes de integrarlos;
no es un requisito del alojamiento ni un botón de publicar del núcleo.

En una copia local que ya uses con Git, este comando permite revisar contenido:

```sh
git diff -- content/ assets/
```

Un commit guarda una versión en tu repositorio; un push la envía al remoto.
Ninguno implica por sí solo despliegue: depende de la automatización que hayas
configurado aparte. No copies `.git/`, claves ni archivos internos al directorio
público. Si automatizas la publicación, define exactamente qué rutas puede
cambiar el proceso y cómo volver al estado anterior.

## Publicar varios cambios

Cuando una página y su imagen cambian juntas, prepara ambas antes de ponerlas
en la web. Para un conjunto grande usa una carpeta de versión aceptada y un
cambio controlado de raíz; el flujo de
[copias y migración](%base_url%?cuidar/copias-y-migracion) explica sus límites.
Pico no resuelve conflictos de varios editores ni aporta bloqueo editorial,
cuentas, aprobación o programación de publicaciones.

En la prueba manual registra qué editaste, qué herramienta usaste y qué ayuda
necesitaste. Saber de sistemas no equivale a haber usado Pico; tampoco convierte
automáticamente esa sesión en una prueba con una persona sin experiencia
técnica. Las observaciones concretas sirven para mejorar el manual sin
atribuirle resultados que aún no existen.
