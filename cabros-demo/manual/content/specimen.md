---
Title: Una página para leer y probar
Description: Tipografía, imagen, citas, código y tablas reales para evaluar el tema CabrOS.
Author: Pico demo
Date: 2026-11-30
Language: es
Translations:
    en: en/specimen
    es: specimen
---

# Una página para leer y probar.

Esta página combina formatos reales de Markdown. Es una muestra pública y
ficticia de contenido, sin datos personales ni referencias a operaciones privadas.

## Del texto al documento

Una buena página empieza por una idea clara. Los encabezados dan estructura;
los párrafos dejan espacio para pensar. **La jerarquía importa** tanto como la
escala de letra. Una nota puede incluir *énfasis*, un [enlace interno](%base_url%?aprender/markdown)
o un fragmento como `content/index.md`.

> Publicar debería parecerse a guardar un archivo. El diseño ayuda a encontrar
> la información y después deja paso a las palabras.

![Un archivo Markdown pasa por Pico y Twig y se convierte en HTML](%assets_url%/manual/archivo.svg)

### Un recorrido corto

1. Escribe un título que explique el contenido.
2. Organiza el texto en párrafos y secciones.
3. Comprueba los enlaces y la lectura en una pantalla estrecha.

## Código con espacio propio

```yaml
site_title: Mi cuaderno
theme: cabros
language: es
timezone: Europe/Madrid
date_format: 'php:d/m/Y'
```

```twig
{% for page in pages %}
    {% if not page.hidden %}
        <a href="{{ page.url }}">{{ page.title }}</a>
    {% endif %}
{% endfor %}
```

Una línea larga se ajusta dentro del bloque sin ensanchar toda la página:

```text
content/referencia/una-ruta-larga-que-prueba-el-desplazamiento-horizontal-del-bloque-de-codigo-sin-romper-la-lectura-en-el-resto-del-documento.md
```

## Tabla de referencia

| Pieza | Archivo o ubicación | Función | Dependencias nuevas | Publicación |
|:--|:--|:--|--:|:--|
| Contenido | `content/index.md` | Texto y metadatos del documento | 0 | La próxima petición |
| Tema | `themes/cabros/index.twig` | Estructura semántica y navegación | 0 | Configuración normal |
| Diseño | `themes/cabros/style.css` | Tipografía, retícula, claros y oscuros | 0 | Archivo CSS local |
| Ajustes | `config/config.yml` | Dirección, idioma y selección de tema | 0 | Configuración del sitio |

La tabla conserva todas sus columnas. En una pantalla estrecha se puede
desplazar horizontalmente dentro de su propio espacio.

## Más niveles, la misma orientación

La [nota dentro de una sección anidada](%base_url%?specimens/notes/nested)
comprueba la navegación a más de dos niveles. Ninguna de estas páginas necesita
JavaScript para poder leerse o recorrerse.
