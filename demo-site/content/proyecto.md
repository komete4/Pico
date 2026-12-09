---
Title: Proyecto
Description: Historia, licencia, límites y vías de participación de la recuperación independiente de Pico.
Language: es
Translations:
  en: "en/project"
  es: "proyecto"
---

# Pequeño por decisión.

Pico es un CMS basado en archivos. Queremos conservar un motor pequeño y
comprensible, que publique Markdown con pocas piezas alrededor.

Esta web funciona con **Pico Revival**, el fork independiente y experimental
que desarrollamos en [komete4/Pico](https://github.com/komete4/Pico). Queremos
comprobar si una web hecha con archivos corrientes sigue siendo útil para
publicar hoy. Pruébalo con una web personal, un cuaderno o la página de un
proyecto y cuéntanos qué funciona, qué resulta confuso y si lo seguirías usando.

**[Conoce el fork](https://github.com/komete4/Pico)** ·
**[Prueba la beta pública](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1)** ·
**[Cuéntanos tu experiencia](https://github.com/komete4/Pico/issues/new/choose)**

## Historia y autoría

Pico fue creado por **Gilbert Pellegrom** y desarrollado por **Daniel Rudolf**
y la comunidad de Pico. Sus contribuciones y su historial se conservan.
El código mantiene su licencia **MIT** y las librerías conservan las suyas.

El trabajo de `komete4/Pico` es una recuperación independiente. No somos los
sucesores oficiales ni reclamamos la titularidad del proyecto original.
El aviso histórico de fin de desarrollo upstream se conserva contextualizado
en el repositorio; no es una garantía de seguridad para esta recuperación.

## Qué forma parte del producto

- Archivos Markdown con metadatos YAML.
- Un motor PHP con siete librerías verificadas.
- Temas Twig y extensiones opcionales mediante las interfaces existentes.

No hay base de datos, administración obligatoria, cuentas ni servicios de IA.
Esta demostración tampoco añade un generador de sitios ni una aplicación cliente.

## Cómo participar

El [repositorio de recuperación](https://github.com/komete4/Pico/tree/revival)
contiene el roadmap, los cambios y las instrucciones para colaboradores.
La documentación pública principal está en inglés; este manual en español
sirve para aprender y evaluar una instalación real. Su
[historia](%base_url%?historia) separa las versiones originales del trabajo del fork.

Consulta [cómo contribuir](https://github.com/komete4/Pico/blob/revival/CONTRIBUTING.md)
antes de preparar un cambio. Las [incidencias públicas del fork](https://github.com/komete4/Pico/issues)
son el lugar para los problemas reproducibles de esta recuperación. Las PR se
dirigen a `revival`. Utiliza sus formularios y no envíes los problemas del fork
a los autores originales. El estado de mantenimiento y las decisiones del
repositorio se conservan en su documentación de estado.

Para posibles vulnerabilidades, sigue la
[política de seguridad de esta rama](https://github.com/komete4/Pico/blob/revival/SECURITY.md)
y su [canal privado del fork](https://github.com/komete4/Pico/security/advisories/new).
No publiques claves, datos personales ni información de un sitio real en una
reproducción. No prometemos un plazo de respuesta.

## Un informe que permita reproducir el fallo

Guarda el nombre del ZIP, su hash y el commit de su manifiesto. Anota PHP,
servidor, tema y plugins, la ruta solicitada, lo que esperabas y lo que viste.
Reduce el ejemplo a una página y una configuración sin datos privados. Incluye
el mensaje del registro privado si aporta información y lo has revisado.
El [diagnóstico](%base_url%?cuidar/diagnostico) ayuda a aislar configuración,
contenido y servidor antes de atribuir el problema al núcleo.

Para mejorar el manual, indica la página y la frase concreta. Si propones código,
prepara una rama desde `revival`, un cambio acotado y su comprobación. La rama
histórica `master` se conserva sin las correcciones de esta recuperación.
Contribuir no requiere adoptar un calendario de soporte ni autoriza despliegues.

## Probar la beta pública

[0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) incluye el paquete nativo, el de la web bilingüe y las sumas de comprobación de ambas descargas. La [guía de instalación](%base_url%?instalar) explica qué paquete elegir y cómo verificar su SHA-256. El [cuaderno](%base_url%?cuaderno) recoge las incorporaciones posteriores a la rama de desarrollo.

La [hoja de ruta única](https://github.com/komete4/Pico/blob/revival/ROADMAP.md)
y el [estado actual](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md)
recogen el trabajo y sus comprobaciones. La beta sirve para evaluar en una copia
separada; las pruebas automáticas no sustituyen las experiencias independientes
de instalación y publicación. Si algo falla, utiliza las indicaciones anteriores.
También nos interesan las primeras impresiones sobre el manual o la forma de publicar.

## Parte de GKS

En [GKS](https://gks.es/) probamos herramientas para publicar y conversar en
servicios propios: Pico para las webs, una BBS para las conversaciones que
permanecen y un IRC para charlar en directo. También exploramos clientes como
The Lounge. Queremos saber qué resulta útil hoy y qué podemos mantener con un
esfuerzo razonable.

Puedes [compartir un proyecto o tu experiencia en la BBS](https://bbs.gks.es/)
o [conversar por IRC](https://irc.gks.es/). Los fallos y resultados de pruebas de
Pico van en las incidencias de GitHub del fork, para conservarlos junto al código.

[Prueba la publicación](%base_url%?publicar) · [Consulta el cuaderno](%base_url%?cuaderno)
