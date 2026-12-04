---
Title: Cuaderno
Description: Evidencias y decisiones de la recuperación independiente de Pico.
Author: Equipo de recuperación
Date: 2026-11-30
Language: es
Translations:
  en: "en/journal"
  es: "cuaderno"
---

# Un cuaderno de decisiones.

Recuperar Pico significa conservar lo útil, corregir lo que falla y comprobar
el resultado. Estas son las etapas verificadas de nuestro trabajo.

## Misión 001: una base que se puede instalar

Reprodujimos defectos en el código original, incorporamos pruebas de renderizado
y preparamos archivos ZIP y tar.gz con sus dependencias incluidas.
El tema nativo usa la API 4; el tema histórico y su adaptador se prueban aparte.

La base integrada fue `e21d750`. El historial y los créditos originales se
mantuvieron intactos.

## Misión 002: estabilizar y publicar

El candidato `b920cec` añadió protección frente a ciclos de enlaces simbólicos,
diagnósticos de configuración y una migración explícita de fechas a PHP DateTime.
También mejoró el tema y la bienvenida.

Las pruebas cubrieron PHP 8.3, 8.4 y 8.5, una migración histórica representativa
con vuelta al directorio anterior y 40 escenarios del tema en claro y oscuro.
Estas pruebas técnicas no sustituyen la observación de una persona sin experiencia.

## Misión 003: preparar una beta honesta

La [PR #5](https://github.com/komete4/Pico/pull/5) corrigió una regresión de M002:
los valores vacíos de `Formatted Date` vuelven al formato automático histórico,
mientras que el texto explícito `'0'` se conserva. La
[PR #6](https://github.com/komete4/Pico/pull/6) integró la preparación de beta,
esta demostración y el contexto aislado de despliegue. El resultado integrado
es `b506788`.

El [registro M003](https://github.com/komete4/Pico/blob/revival/docs/revival/MISSION003.md)
reúne las pruebas y sus límites. Las medidas de archivos reproducibles y del
contenedor corresponden a `0393634`; no se atribuyen a todos los commits
posteriores. Las comprobaciones de aquel registro se ejecutaron en entornos
locales o de CI; no identifican por sí solas el sitio observado posteriormente.

La prueba de instalación y publicación con una persona sigue pendiente, igual
que las observaciones reales de ampliación del navegador, edición gráfica y
tecnologías de apoyo. Las pruebas automáticas de reflujo no sustituyen esas
observaciones. El 30 de noviembre se activaron las incidencias del fork y se
seleccionó `revival` como rama predeterminada. M005 verificó el selector de
formularios y el canal privado de seguridad; las protecciones de rama siguen
siendo una propuesta. Al cierre de aquel registro de noviembre, la primera beta pública seguía en preparación.

El sitio se ha observado accesible en `https://pico.gks.es/`. El propietario
editó `?hola`, cuyo archivo fuente no está en este repositorio. Esa publicación
no permite deducir el commit, el hash del paquete o el PHP desplegado, ni cierra
la observación de una persona principiante de R16. No reconstruimos ni
traducimos un Markdown que no tenemos.

La fecha que aparece sobre este artículo procede de sus metadatos Markdown.
El formato del sitio es `php:d/m/Y`; no depende de `strftime()` ni de una traducción
automática de la configuración antigua.

## El manual como contenido de prueba

La demo se amplía con explicaciones, ejemplos editables y un paquete separado
del instalable nativo. La navegación, los metadatos y las imágenes de esta web
usan las mismas interfaces públicas que explicamos. No se añade una función al
motor para poder escribir el manual.

El [registro del manual](https://github.com/komete4/Pico/blob/revival/docs/revival/MANUAL.md)
describe construcción y validación de este trabajo. Las cifras de M003
permanecen vinculadas a su propio commit; no son medidas del ZIP ampliado.
Tu instalación manual y tus observaciones se registrarán cuando ocurran.

## Del 1 al 4 de diciembre de 2026

El 1 de diciembre el fork publicó [0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1) con el paquete nativo y el de la web bilingüe. La [guía de instalación](%base_url%?instalar) explica qué ZIP elegir y cómo comprobarlo. Después llegaron a `revival` el [buscador, las etiquetas y la paginación opcionales](%base_url%?referencia/plugins), el [sitemap opcional y el índice editorial de guías](%base_url%?referencia/seo). Las descargas de la beta conservan su contenido original.

[Estado y cifras exactas](https://github.com/komete4/Pico/blob/revival/docs/revival/STATUS.md) · [Evidencias M003](https://github.com/komete4/Pico/blob/revival/docs/revival/MISSION003.md) · [Hoja de ruta única](https://github.com/komete4/Pico/blob/revival/ROADMAP.md) · [Leer sobre el proyecto](%base_url%?proyecto)
