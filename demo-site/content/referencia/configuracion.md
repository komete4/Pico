---
Title: Configuración
Description: Configura la URL, el tema, las fechas, el contenido y Twig con opciones reales del núcleo revival.
Language: es
Translations:
  en: "en/reference/configuration"
  es: "referencia/configuracion"
---

# Un archivo para el sitio.

`config/config.yml` contiene decisiones que afectan a todas las páginas. Los
metadatos de un artículo describen ese artículo; cambiar `Title` en un Markdown
no cambia el nombre global del sitio. Guarda ambos como texto UTF-8 y conserva
una copia del archivo que funciona.

## Una base pequeña

En una instalación nueva con el tema nativo, un ejemplo completo es:

```yaml
site_title: Mi cuaderno
base_url: https://example.org/
rewrite_url: false
debug: false
timezone: Europe/Madrid
language: es
date_format: 'php:d/m/Y'
theme: default
twig_config:
    autoescape: html
    debug: false
    cache: false
```

Sustituye la dirección por la real, con barra final y cualquier subcarpeta.
`rewrite_url: false` genera enlaces como `?hola`. Usa `true` cuando hayas
comprobado la reescritura del servidor; esa opción no instala reglas Apache o
Nginx. Las protecciones de archivos privados son necesarias en ambos casos.
`base_url` explícita también evita depender de las cabeceras de dirección
enviadas por el visitante o un proxy.

Para esta demo se usa `theme: lab`, que requiere `themes/lab/` y conserva
`themes/default/style.css`. `language` es una opción que leen estos temas para
el atributo HTML `lang`; no traduce artículos ni crea versiones por idioma.
`timezone` afecta a las fechas. `locale` existe, pero no traduce los nombres
ingleses del formateador DateTime: consulta
[metadatos y fechas](%base_url%?aprender/metadatos-y-fechas).

## Contenido y orden

Estas opciones son del núcleo:

```yaml
content_dir: content/
content_ext: .md
assets_dir: assets/
pages_order_by: alpha
pages_order: asc
content_config:
    extra: true
    breaks: false
    escape: false
    auto_urls: true
```

Normalmente puedes omitir las rutas. `content_ext` cambia qué extensión se busca;
no convierte documentos Word. El orden admite `alpha`, `date` o `meta`, y
`asc` o `desc`. Para ordenar por un metadato propio:

```yaml
pages_order_by: meta
pages_order_by_meta: orden
pages_order: asc
```

Añade entonces `orden: 10`, `orden: 20`… al front matter de las páginas.
El tema decide qué páginas muestra y cómo agrupa el menú; ordenar `pages` no
crea por sí solo una navegación por niveles.

`extra` activa Markdown Extra. `breaks` controla saltos de línea; `auto_urls`,
enlaces automáticos. `escape` escapa HTML del artículo, pero no convierte el
motor en un filtro seguro para publicaciones anónimas.

## Twig y ajustes propios

`twig_config.strict_variables: true` ayuda a detectar variables ausentes durante
el desarrollo. Puede descubrir supuestos de un tema que antes quedaban vacíos;
pruébalo en una copia. Una caché Twig requiere una ruta privada escribible fuera
del directorio publicado, por ejemplo una ruta absoluta que haya preparado el
administrador. La caché compila plantillas; no evita leer todas las páginas.
Para empezar, `cache: false` mantiene la instalación sin escrituras del servidor.

Una clave propia como `lema: Tus palabras. Tus archivos.` queda disponible en
Twig como `config.lema`; el núcleo no le atribuye una función especial. No
guardes contraseñas aquí: el tema recibe la configuración.

## Cómo se combinan archivos

El núcleo carga `config.yml` y después otros `config/*.yml`, conservando los
valores ya definidos. Un `setConfig()` desde PHP tiene prioridad anterior.
La combinación de estas opciones es superficial: un mapa no se fusiona
recursivamente con otro archivo. Para una primera web, mantén una sola
definición de cada clave y edita un único `config.yml`.

La [plantilla comentada del repositorio](https://github.com/komete4/Pico/blob/revival/config/config.yml.template)
amplía la lista. Después de cada ajuste comprueba portada, una página anidada,
una fecha y una URL inexistente. Si falla, restaura el archivo anterior y sigue
el [diagnóstico](%base_url%?cuidar/diagnostico).
