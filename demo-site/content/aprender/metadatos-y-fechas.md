---
Title: Metadatos y fechas
Description: Usa las claves reales del front matter de Pico y migra las fechas a formatos PHP explícitos con php:.
Language: es
Translations:
    en: en/learn/metadata-and-dates
    es: aprender/metadatos-y-fechas
---

# Los datos que acompañan al texto.

Un artículo tiene palabras y también información sobre ellas: título,
descripción, autor o fecha. Pico lee esos datos del bloque YAML inicial. El
número de claves que puedes escribir no equivale al número de funciones del
producto: el núcleo interpreta algunas y el tema decide qué mostrar.

## Claves reconocidas

| Clave del archivo | Variable en Twig | Para qué sirve |
| --- | --- | --- |
| `Title` | `meta.title` | Título; Lab lo usa en pestaña y navegación. |
| `Description` | `meta.description` | Resumen; Lab lo lleva a la etiqueta de descripción. |
| `Author` | `meta.author` | Autor; Lab lo muestra junto a una fecha presente. |
| `Date` | `meta.date` | Fecha textual o entero; alimenta el instante y la fecha formateada. |
| `Time` | `meta.time` | Instante Unix entero, en segundos. |
| `Formatted Date` | `meta.date_formatted` | Texto de fecha que puede sustituir el formato automático. |
| `Robots` | `meta.robots` | Directiva que Lab incluye en una etiqueta `meta`. |
| `Template` | `meta.template` | Selecciona una plantilla del tema, sin la extensión `.twig`. |
| `Hidden` | `meta.hidden` | Señal de ocultación para la navegación; no es autenticación. |

No pongas un `Template` inventado: debe existir en el tema. `Robots: noindex`
solicita no indexar a los buscadores que lo respeten; tampoco hace privada
una página. Otros campos, como `Categoria`, se conservan como `meta.Categoria`,
pero no generan automáticamente etiquetas, archivos de categoría ni filtros.

## Una fecha editorial clara

```markdown
---
Title: Mi primera entrada
Description: Un ejemplo para practicar fechas.
Author: Redacción del sitio
Date: '2026-11-30 10:00:00 Europe/Madrid'
Formatted Date: '30 de noviembre de 2026'
---

# Una entrada de ejemplo.
```

Es una fecha de ejemplo, no el registro de una publicación o prueba real.
`Formatted Date` elige las palabras visibles. El instante sigue procediendo
de `Date`; el tema puede emplearlo en el atributo `datetime` y la ordenación.
Escribir sólo una fecha bonita no sustituye la comprobación de ese instante.

## El formato automático de revival

En `config/config.yml`, una configuración sencilla es:

```yaml
timezone: Europe/Madrid
date_format: 'php:d/m/Y'
```

Con ese formato, el día del ejemplo se muestra como `30/11/2026` si no existe
un `Formatted Date` no vacío. El prefijo **`php:` es obligatorio** en esta línea
de recuperación; selecciona el formato nativo de PHP DateTime. `d` es día,
`m` mes, `Y` año y `H:i` hora y minutos. Los nombres textuales de meses y días
de PHP son ingleses: configurar `locale` no los traduce en este formateador.

Si vienes de una versión que usaba `strftime`, convierte expresamente
`'%d/%m/%Y'` en `'php:d/m/Y'`. No copies las letras de un sistema al otro:
algunos formatos no tienen equivalencia exacta. Para conservar una redacción
española, utiliza `Formatted Date` por página o una implementación opcional
de localización que hayas probado.

## Tipos, zona horaria y errores

`Time: 0` es el instante Unix cero, no una fecha ausente. `Time: '0'` es texto
y se rechaza. Un `Date` entero tiene prioridad sobre `Time`; con `Date` textual,
un `Time` explícito se usa para formatear. Evita combinarlos si no necesitas
controlar esa distinción. Una fecha con zona identifica un instante; la salida
automática utiliza la zona PHP efectiva, incluida `timezone` al cargar Pico.

PHP acepta fechas con bastante flexibilidad. Que una cadena se interprete no
es una validación estricta del calendario que has escrito. Comprueba el resultado
visible. Un formato antiguo o una fecha inválida en otra página también puede
fallar al construir la navegación, aunque no estés visitando ese artículo.

La [guía técnica de fechas](https://github.com/komete4/Pico/blob/revival/docs/revival/DATES.md)
contiene las conversiones, prioridades y límites completos. Al migrar, prueba
todas las páginas fechadas, no sólo la portada.

[Practica con una entrada de diario →](%base_url%?ejemplos/diario)
