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
están activadas y `revival` es la rama predeterminada, según la comprobación del
30 de noviembre de 2026. Las PR de recuperación se dirigen a `revival`. No envíes
los problemas del fork a los autores originales. M005 verificó el selector de
formularios y el canal privado de seguridad; la protección de la rama sigue
siendo una propuesta.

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

## Antes de hablar de beta

Necesitamos pruebas verdes, un paquete reproducible, instrucciones claras,
una instalación observada y una vuelta atrás comprobada. El sitio se ha
observado accesible en `https://pico.gks.es/`; publicar una beta sigue siendo
una decisión explícita y distinta de esa observación.

El propietario editó `?hola`, pero su Markdown no está en este repositorio.
No conocemos por esa observación el commit, el hash del paquete ni el PHP
desplegado. Tampoco equivale a una sesión de principiante documentada ni cierra
R16; no inventamos el contenido ni su traducción.

La [hoja de ruta única](https://github.com/komete4/Pico/blob/revival/ROADMAP.md)
ordena el trabajo. El [estado actual](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md)
separa los resultados medidos de la prueba humana y los canales todavía pendientes.

R11 conserva el piloto real; R16, la prueba de principiante observada. R18 trata
los compromisos de compatibilidad y continuidad; R19, la decisión de publicación;
R20, una cadencia sostenible. Este resumen explica los temas, pero sus estados
se mantienen únicamente en el roadmap. Tu sesión técnica inicial se registrará
con su experiencia previa y no cerrará automáticamente esos requisitos.

[Prueba la publicación](%base_url%?publicar) · [Consulta el cuaderno](%base_url%?cuaderno)
