---
Title: Cuaderno
Description: Evidencias y decisiones de la recuperación independiente de Pico.
Author: Equipo de recuperación
Date: 2026-11-30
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

Revisamos el candidato de forma independiente, preparamos una prueba de uso
y esta web real de demostración. La beta seguirá siendo experimental: antes
de publicarla necesitamos cerrar los bloqueos y tener un canal de errores operativo.

La fecha que aparece sobre este artículo procede de sus metadatos Markdown.
El formato del sitio es `php:d/m/Y`; no depende de `strftime()` ni de una traducción
automática de la configuración antigua.

[Ver el código y las pruebas](https://github.com/komete4/Pico/tree/revival) · [Leer sobre el proyecto](%base_url%?proyecto)
