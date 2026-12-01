---
Title: Inicio
Description: Publica Markdown con un pequeño CMS de código abierto. Aprende Pico, conserva tus archivos y participa en su recuperación experimental independiente.
Language: es
Translations: {en: index, es: es}
---

# Tus palabras. Tus archivos.

Tu web es una carpeta. Pico convierte archivos Markdown en páginas en tu propio
alojamiento PHP, sin base de datos, panel de administración ni servicio externo
obligatorio. Escribe con un editor, guarda y refresca. Las personas y los agentes
externos trabajan con los mismos archivos; Pico no llama a un modelo de IA.

**[Qué es Pico](%base_url%?que-es-pico)** ·
**[Instala una copia preparada](%base_url%?instalar)** ·
**[Publica tu primera página](%base_url%?publicar)**

## Aprende a tu ritmo

Este manual está construido con Pico. Su Markdown, YAML, Twig e imágenes locales
son ejemplos editables del producto que explican.

1. **[Aprender](%base_url%?aprender):** archivos, rutas, Markdown, YAML,
   metadatos y una primera página, con ejemplos de entrada y resultado.
2. **[Referencia](%base_url%?referencia):** configuración, temas, plugins
   opcionales, SEO y rendimiento medido.
3. **[Cuidar el sitio](%base_url%?cuidar):** seguridad, copias, migración,
   diagnóstico y colaboración con agentes externos.
4. **[Ejemplos editables](%base_url%?ejemplos):** proyecto, diario y recursos
   locales. Copia y adapta sus archivos.

Usa **EN / ES** para leer el mismo capítulo en el otro idioma. Los capítulos
españoles mantienen sus direcciones; esta portada española tiene su URL `?es`.

## Una carpeta, una web

Cada página es un archivo `.md`. La cabecera YAML aporta los metadatos y un tema
Twig presenta el contenido. Conserva tus archivos, haz copias y muévelos cuando
cambies de alojamiento. Git es opcional.

![Un archivo Markdown pasa por Pico y Twig y se convierte en HTML](%assets_url%/manual/archivo.svg)

La instalación nativa preparada incluye sus siete librerías. El alojamiento no
necesita Composer ni herramientas de construcción. El manual completo y CabrOS
opcional se empaquetan por separado; todavía no hay una descarga pública de una
release de recuperación. La [guía de instalación](%base_url%?instalar) distingue
los artefactos reales y los requisitos de PHP y del servidor.

## Un proyecto con historia

Pico fue creado por **Gilbert Pellegrom** y desarrollado por **Daniel Rudolf y
la comunidad de Pico**. Conservamos su autoría, historia, licencia MIT y las
licencias de las librerías utilizadas.

Esta es una **continuación independiente y experimental**, sin sucesión oficial
ni versión estable anunciada. Lee la [historia](%base_url%?historia), el
[proyecto](%base_url%?proyecto) y el [cuaderno](%base_url%?cuaderno).

## Participa en la comunidad

Consulta el [código y el roadmap](https://github.com/komete4/Pico/tree/revival),
prueba una copia, mejora una explicación o comunica un problema reproducible.
La [guía de contribución](https://github.com/komete4/Pico/blob/revival/CONTRIBUTING.md)
y los [formularios](https://github.com/komete4/Pico/issues/new/choose) explican cómo.
Las posibles vulnerabilidades van por el
[canal privado](https://github.com/komete4/Pico/security/advisories/new) del fork.

El [manual público español actual](https://pico.gks.es/) es una instalación real
de Pico. Este candidato bilingüe se prepara para revisión; una instalación
pública no demuestra una versión estable ni una prueba principiante completada.

## Qué estamos comprobando

- Instalar, publicar y restaurar mediante archivos e instrucciones comprensibles.
- Navegar, leer en móvil y usar el teclado sin JavaScript del producto.
- Compatibilidad, paquetes reproducibles, protección de archivos y rollback.

Las pruebas automáticas no sustituyen la observación de una persona, el zoom
real o la tecnología asistiva. Evalúa cambios en una copia separada y conserva
los borradores privados fuera del directorio publicado.
