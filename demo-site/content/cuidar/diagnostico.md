---
Title: Diagnóstico
Description: Revisa rutas, extensiones, YAML, fechas, CSS y protección del servidor sin adivinar ni exponer errores internos.
Language: es
Translations:
  en: "en/maintain/troubleshooting"
  es: "cuidar/diagnostico"
---

# Empezar por lo observable.

Anota qué URL abriste, qué esperabas y qué ocurrió. Un error de servidor,
una página 404, una imagen rota y una página correcta con mal título son
problemas diferentes. Cambia una sola cosa y vuelve a comprobar la misma URL;
restaurar una configuración conocida suele aclarar más que probar opciones
al azar.

## La portada no abre

Confirma que el document root apunta al `pico/` extraído donde está `index.php`,
no a su carpeta contenedora ni al repositorio completo. Comprueba PHP 8.3–8.5,
DOM y mbstring en el panel del alojamiento. El ZIP preparado incluye `vendor/`;
un ZIP automático del código fuente de GitHub no es ese instalable.

Si todo responde 403 en Apache, revisa con el administrador los módulos y las
directivas permitidas. Las reglas incluidas fallan cerradas si falta
`mod_rewrite`. No borres la protección para hacer aparecer la portada.
Si responde 500, consulta el registro privado de PHP y del servidor; evita
mostrar trazas y rutas internas a los visitantes.

## Una página no existe o no aparece en el menú

Comprueba la ruta exacta en `content`, mayúsculas y extensión `.md`, no
`.md.txt`. Una carpeta con `index.md` representa la sección; no crees también
un archivo del mismo nombre esperando dos rutas independientes. Usa
`?carpeta/pagina` para comprobar una ruta cuando aún no has verificado las URLs
sencillas. `rewrite_url` sólo cambia cómo Pico genera enlaces.

Un nombre con `_` en su ruta no se sirve como una página normal. Un archivo
normal con `Hidden: true` sigue pudiendo abrirse por URL, aunque el tema lo
omita del menú. Una navegación por secciones puede colocar una página dentro
de su nivel en lugar de añadirla a la cabecera. Revisa tanto la ruta como la
plantilla antes de atribuirlo al motor.

## YAML o fechas fallan

El bloque comienza en la primera línea y se cierra con otra línea `---`.
Usa espacios, revisa sangría y claves repetidas y entrecomilla texto con `: `.
`debug: false` es un booleano; `debug: 'false'` es una cadena y el núcleo lo
rechaza. Consulta el [tutorial YAML](%base_url%?aprender/yaml).

Las fechas requieren valores válidos y `date_format: 'php:d/m/Y'`, por ejemplo.
No basta con sustituir el nombre de un mes ni quitar `%` al formato histórico.
`Time` es un entero Unix, no una cadena numérica. Una fecha incorrecta en
otra página puede aparecer al construir la navegación: el diagnóstico del
núcleo identifica ese archivo. YAML inválido en una página no solicitada
puede registrarse como `YAML_ParseError`; revisa todos los artículos.

## CSS, imágenes y enlaces rotos

Comprueba `base_url` completa, con protocolo y cualquier subcarpeta, y que no
apunte todavía a localhost o a una dirección distinta de la publicada. Las URLs de
recursos en Twig no llevan barra final. El `lab` necesita su propio CSS y
`themes/default/style.css`. Las imágenes van en `assets/`; revisa nombres y
mayúsculas, especialmente al pasar de Windows a Linux.

Mira la URL que el navegador intenta cargar. Un archivo que falta no se arregla
añadiendo permisos de escritura. Si usas caché, descarta una respuesta antigua
de navegador, proxy o plantilla antes de repetir el cambio.

## Preparar un informe útil

Registra el commit o manifiesto del candidato, hash del ZIP, PHP, servidor,
tema y plugins. Añade los pasos mínimos, resultado esperado y real, estado
HTTP y un fragmento sin datos privados. Reproduce en una copia con contenido
inventado si el sitio contiene información sensible.

Consulta [el estado y las vías del proyecto](%base_url%?proyecto) antes de enviar
el informe. Los formularios de errores y pruebas del fork y su canal privado de
seguridad se verificaron en M005; el registro de mantenimiento distingue esa
comprobación de las protecciones de rama todavía pendientes.
No envíes los fallos de revival a los autores originales.
