---
Title: Tu web es una carpeta.
Description: Escribe Markdown. Conserva tus archivos. Publica. Pico es un CMS pequeño e independiente, sin base de datos.
Language: es
Translations:
    en: index
    es: es
Template: home
Kicker: PUBLICACIÓN INDEPENDIENTE
Deck: Escribe en Markdown, publica tu web y llévate el contenido copiando la carpeta.
BridgeScores:
    - {label: Rendimiento, value: 100}
    - {label: Accesibilidad, value: 100}
    - {label: Buenas prácticas, value: 100}
    - {label: SEO, value: 100}
BridgeLinkLabel: PageSpeed en escritorio, 1 dic 2026
BridgeLink: https://pagespeed.web.dev/analysis/https-pico-gks-es/kp21jhftac8kzpum3iaynh?form_factor=desktop
Stats:
    - {value: '509 KiB', label: ZIP nativo}
    - {value: '.md', label: Contenido Markdown}
    - {value: '0', label: Bases de datos}
    - {value: 'MIT', label: Licencia de código abierto}
Links:
    - {page: instalar, label: Primeros pasos, description: De una carpeta a tu primera página.}
    - {page: manual-es, label: El manual, description: Aprende en la web que estás leyendo.}
    - {page: proyecto, label: El proyecto, description: Independiente. Código abierto. MIT.}
---

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Instala Pico en un comando</h2>

En Linux con Docker y Docker Compose ya instalados, ejecuta esto desde una carpeta vacía. Pico quedará disponible en `http://127.0.0.1:8132/` en ese equipo.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Requisitos, copias y recuperación](%base_url%?instalar#pico-one-command)
<!-- pico-one-command:end -->

<div class="home-sections" markdown="1">

<section markdown="1">

## El contenido marca el ritmo.

Un artículo, una referencia técnica, una imagen o una página sencilla: un
lenguaje visual con espacio para distintas formas de escribir. La
[muestra de tipografía y composición](%base_url%?specimen) prueba el mismo tema
con HTML real generado a partir de Markdown.

Pico conserva su historia, autoría original y licencia MIT. Esta es una
recuperación independiente y experimental. Comprueba el manifiesto de tu copia,
las instrucciones de instalación y su alcance antes de utilizarla.

</section>

<section markdown="1">

## Pequeño por diseño.

Pico convierte una carpeta de archivos Markdown en una web. Las palabras,
la estructura y los archivos son tuyos. Sin base de datos. Sin panel de
administración. Sin servicio externo para renderizar una página.

El manual está disponible en español e inglés. Empieza por tu primera página en Markdown y sigue con las plantillas, los plugins y el mantenimiento de tu web.

[Leer el manual →](%base_url%?manual-es)

</section>

</div>
