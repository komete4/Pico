---
Title: Ejemplos editables
Description: Páginas completas que puedes abrir, copiar y adaptar para practicar con una instalación real de Pico.
Language: es
Translations:
  en: "en/examples/index"
  es: "ejemplos/index"
---

# Contenido que puedes abrir y cambiar.

Estas páginas no son capturas ni fragmentos de una plantilla. Son archivos
Markdown que Pico está sirviendo dentro de la misma web. Abre sus fuentes en
`content/ejemplos/` para comparar lo que escribimos con lo que ves en pantalla.
Si has instalado el paquete Lab, están dentro de tu propia copia.

## Tres formas de empezar

- [Ficha de proyecto](%base_url%?ejemplos/proyecto): un objetivo, un alcance,
  tareas próximas y un dato personalizado que se imprime dentro del artículo.
- [Entrada de diario](%base_url%?ejemplos/diario): una fecha de ejemplo, un resumen
  y una observación que puede convertirse en una nota real de tu prueba.
- [Página de recursos](%base_url%?ejemplos/recursos): una imagen local,
  enlaces internos y una lista de comprobación reutilizable.

No contienen formularios, usuarios, filtros ni automatizaciones. Una lista
escrita en Markdown sigue siendo una lista; una ficha de proyecto sigue siendo
una página. Si necesitas estado compartido, permisos o edición simultánea,
tendrás que decidir una herramienta o integración adicional.

## Copiar sin romper la referencia

1. Copia `content/ejemplos/proyecto.md` a `content/mi-proyecto.md`.
2. Cambia `Title`, `Description`, el encabezado principal y los párrafos.
3. Revisa los enlaces: una copia mantiene los destinos de la página original.
4. Abre `?mi-proyecto`, o `mi-proyecto` con reescritura comprobada, desde la raíz
   de tu instalación.
5. Retira la prueba moviendo el archivo fuera del directorio publicado.

Puedes conservar la estructura y sustituir el contenido por una guía de GKS,
una ficha de servicio o un pequeño cuaderno técnico. Antes de publicar información
real, elimina datos privados y revisa que las imágenes y sus licencias te
permiten compartirlas. Los ejemplos de esta web siguen la licencia MIT del
repositorio; conserva los avisos de los componentes que redistribuyas.

[Repasar Markdown](%base_url%?aprender/markdown) ·
[Repasar YAML](%base_url%?aprender/yaml)
