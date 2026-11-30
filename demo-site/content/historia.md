---
Title: Historia
Description: Origen de Pico, sus ramas históricas, el aviso de fin de desarrollo y la recuperación independiente de komete4/Pico.
Language: es
Translations:
  en: "en/history"
  es: "historia"
---

# Conservar el trabajo anterior.

Pico fue creado por **Gilbert Pellegrom**. **Daniel Rudolf** figura como
desarrollador principal, junto con la comunidad y los demás colaboradores en
los créditos del proyecto. No atribuimos su trabajo a esta recuperación.
La [licencia MIT original](https://github.com/picocms/Pico/blob/master/LICENSE.md)
permite usar, modificar y redistribuir el código conservando sus avisos. Las
bibliotecas incluidas mantienen sus propias licencias.

## Una idea sencilla

El proyecto propuso gestionar una web con archivos de texto: contenido Markdown,
metadatos YAML, presentación Twig y extensiones PHP. Separar esos archivos permite
leerlos y copiarlos sin una base de datos. Es una elección de alcance, no una
garantía de rendimiento ni una promesa de que todos los sitios sean fáciles de
mantener. La [explicación original de Pico](https://picocms.org/about/) describe
esa filosofía. Esta web la aplica con un tema de laboratorio propio.

## Las ramas 2.x y 3.0

El [changelog histórico](https://github.com/picocms/Pico/blob/master/CHANGELOG.md)
recoge Pico 2.0.0 el 1 de julio de 2018 y 2.1.4 el 29 de agosto de 2020. La línea
2.1 introdujo, entre otras cosas, la API 3 y descriptores para temas. Esa
documentación explica instalaciones históricas, cuyos requisitos no son los
del candidato actual.

Pico 3.0 tuvo versiones preliminares. La
[3.0.0-alpha.2](https://github.com/picocms/Pico/releases/tag/v3.0.0-alpha.2)
se identifica como **pre-release**, no como versión final. La rama `pico-3.0`
es el punto de partida de la recuperación, fijado en
`da78ecc3177e9435191ff100a63aa298ad27c22d`. No renombramos una alpha histórica
como versión estable nueva.

## El aviso de fin de desarrollo

El [README upstream](https://github.com/picocms/Pico#readme) conserva un aviso
de fin de desarrollo: sus responsables explican que ya no mantienen Pico y
desaconsejan usar aquella línea para sitios nuevos. También invitan a quienes
quieran asumir su continuidad a contactarles. El aviso permanece en el
historial original. Su antigua afirmación sobre problemas de seguridad conocidos
no constituye una auditoría de este fork ni una garantía vigente.

## Una recuperación independiente

`komete4/Pico`, rama `revival`, conserva las ramas históricas y documenta una
recuperación experimental separada. **No existe aquí una afirmación de relevo
oficial, propiedad de la marca o representación del equipo original.**

- **M001:** revisión del núcleo, correcciones reproducidas, dependencias fijadas
  y un instalable con tema nativo API 4. Integración de referencia: `e21d750`.
- **M002:** estabilización, migración explícita de fechas, bienvenida, tema y
  publicación con archivos. Integración de referencia: `b920cec`.
- **M003:** corrección de una regresión de fechas y preparación de beta, demo,
  prueba humana y contexto aislado, integrada por las PR #5 y #6 como `b506788`.

El [cuaderno](%base_url%?cuaderno) enlaza los registros de esas misiones y los
límites de sus pruebas. Ampliar este manual no crea una nueva versión del motor.

## Qué conservas al reutilizarlo

Puedes adaptar el texto y el tema del manual bajo la licencia MIT del
repositorio. Conserva `LICENSE.md`, los avisos originales y las licencias de
`vendor/`; no presentes autores históricos como responsables de tus cambios.
Las imágenes de ejemplo de este manual son locales. Si añades fotografías o
contenido ajeno, revisa su permiso por separado.

Para saber qué queda por decidir, usa la
[hoja de ruta única](https://github.com/komete4/Pico/blob/revival/ROADMAP.md),
y para colaborar consulta [Proyecto](%base_url%?proyecto).
