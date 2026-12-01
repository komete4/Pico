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

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Instala Pico en un comando</h2>

En Linux con Docker y Docker Compose ya instalados, ejecuta esto desde una carpeta vacía. Pico quedará disponible en `http://127.0.0.1:8132/` en ese equipo.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Requisitos, copias y recuperación](%base_url%?instalar#pico-one-command)
<!-- pico-one-command:end -->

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
opcional se empaquetan por separado. La [guía de instalación](%base_url%?instalar)
indica dónde encontrar los artefactos preparados y sus hashes, y los requisitos
de PHP y del servidor para tu copia.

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

La [web de demostración](https://pico.gks.es/) muestra Pico en uso. Evalúa cada
paquete mediante su manifiesto y alcance documentado; una instalación pública
no demuestra una versión estable ni una prueba principiante completada.

## Qué estamos comprobando

- Instalar, publicar y restaurar mediante archivos e instrucciones comprensibles.
- Navegar, leer en móvil y usar el teclado sin JavaScript del producto.
- Compatibilidad, paquetes reproducibles, protección de archivos y rollback.

Las pruebas automáticas no sustituyen la observación de una persona, el zoom
real o la tecnología asistiva. Evalúa cambios en una copia separada y conserva
los borradores privados fuera del directorio publicado.
