---
Title: Rendimiento y tamaño
Description: Qué contiene el paquete mínimo, cómo interpretar sus medidas y qué límites tienen las comparaciones con otros CMS.
Language: es
Translations:
  en: "en/reference/performance"
  es: "referencia/rendimiento"
---

# Medir algo concreto.

Pico publica sin base de datos, pero ejecuta PHP, descubre archivos, analiza
metadatos y genera HTML. Una instalación pequeña no garantiza un tiempo de
respuesta concreto en cualquier alojamiento. Importan el número de páginas,
los discos, PHP, las plantillas y los complementos, además del tamaño del ZIP.

## Qué se ha contado

La evidencia histórica de M003 compara el paquete nativo limpio `0393634` con
M002 `b920cec`, usando el mismo entorno Windows. El nativo M003 tenía siete
librerías, 379 archivos y **1.640.706 bytes extraídos**; su ZIP medía 520.237
bytes. Es una composición fijada, no una medida del manual ampliado ni una
promesa para todo candidato futuro. El manifiesto y los hashes de cada nueva
construcción identifican sus bytes reales.

La [comparación conservada](https://github.com/komete4/Pico/blob/revival/docs/revival/metrics/mission003/distribution-comparison.json)
registra un incremento de 155 bytes extraídos respecto a M002 y nueve avisos o
licencias preservados. La demo con este manual añade sus propios artículos,
tema y recursos en un paquete separado. No debe atribuirse su tamaño al motor
mínimo ni ocultarse al evaluar el sitio completo.

Un contenedor incluye también PHP, servidor web y sistema base. Su tamaño no
es comparable directamente al ZIP de la aplicación, del mismo modo que una
instantánea de RAM tras una petición no es un pico de memoria bajo carga.

## La mejora medida

M002 encontró un coste en la ordenación Twig con muchos valores repetidos.
En WIN11-WORK, PHP 8.4.28, con una plantilla fija de 5.000 páginas y autores
empatados, la mediana de renderizado completo pasó aproximadamente de
1.095 a 576 ms. El HTML y el orden conservaron sus hashes; el pico del
asignador de ese render se mantuvo en 22 MiB.

El [perfil y sus condiciones](https://github.com/komete4/Pico/blob/revival/docs/revival/STABILIZATION.md)
incluyen ejecuciones nuevas y calientes, cachés y muestras. El tema sencillo
no mostró una mejora general equivalente: a esos tamaños dominaba descubrir
páginas. Este resultado justifica aquella corrección, no una afirmación de
que cualquier web sea el doble de rápida.

## Cuidar una web pequeña

Empieza comprimiendo y dimensionando las imágenes antes de subirlas. Mantén
en `content` sólo páginas publicables: un almacén de miles de borradores puede
afectar a la exploración aunque el menú los oculte. Revisa bucles de plantilla
que ordenen o inserten mucho contenido repetidamente y evita añadir plugins
sin una necesidad comprobada.

La caché de Twig guarda plantillas compiladas; no es una caché de páginas ni
elimina todo el trabajo del núcleo. OPcache y la caché HTTP pertenecen al
entorno de PHP o del servidor. Si las configuras, comprueba cómo se invalida
el contenido al guardar un `.md` y después de cambiar de versión. Conserva
una prueba sin caché para distinguir una actualización de una copia antigua.

Para evaluar tu sitio usa las mismas URLs, contenido y entorno antes y después,
toma varias muestras y verifica que el HTML siga siendo correcto. Anota por
separado servidor, red y navegador. No conviertas una observación local en
un compromiso de capacidad pública.

## Pico y Grav, por concepto

Ambos publican contenido basado en archivos y usan Markdown, YAML y Twig.
Grav documenta una arquitectura extensible con más componentes y mecanismos
propios; consulta su [descripción oficial](https://learn.getgrav.org/2/basics/what-is-grav).
Pico revival mantiene como objetivo editar archivos con pocas piezas obligatorias.
La elección depende de las funciones y del trabajo de mantenimiento que necesite
tu web. Aquí no hay una comparación equivalente de tiempos, consumo, paquetes
o facilidad de uso; no se afirma que uno gane esas medidas.
