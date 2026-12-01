---
Title: Seguridad y límites
Description: Protege los archivos de un Pico plano, separa los borradores privados y comprende la confianza en autores, temas y plugins.
Language: es
Translations:
  en: "en/maintain/security"
  es: "cuidar/seguridad"
---

# El servidor también publica.

Pico tiene una instalación plana: `index.php` comparte directorio con
`config`, `content`, `lib` y `vendor`. Sólo algunos recursos deben ser públicos.
Que la portada funcione no demuestra que el servidor esté negando la descarga
de archivos privados. Comprueba ambas cosas antes de dejar una copia accesible.

## Lo que debe impedir el alojamiento

En el perfil mínimo, `index.php` es la única entrada PHP ejecutable por HTTP.
Los visitantes pueden pedir páginas renderizadas y recursos públicos como CSS
e imágenes. No deben descargar YAML, Markdown fuente, dependencias, plantillas,
archivos ocultos, copias de seguridad ni ejecutar otros PHP directamente.

Apache necesita el `.htaccess` incluido y permiso efectivo para sus directivas,
además de los módulos requeridos. Nginx ignora `.htaccess`: requiere su propia
configuración. Usa los perfiles exactos y sus límites en la
[guía de despliegue](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md).
Una instalación en subcarpeta, un panel de hosting o IIS necesita aceptación
en ese entorno; las pruebas de una raíz de dominio no la sustituyen.

Desde fuera, comprueba al menos:

```text
/config/config.yml
/content/index.md
/vendor/autoload.php
/themes/lab/index.twig
```

Deben responder 403/404 sin contenido fuente ni diagnósticos internos.
Comprueba también una página correcta y una inexistente. No publiques una
página `phpinfo()` para diagnosticar: usa la información del panel o del
administrador. PHP debe registrar errores fuera del directorio público, con
`display_errors` desactivado y `debug: false` en Pico y Twig.

## Oculto no significa privado

`Hidden: true` permite que el tema omita una página del menú; la URL de un
archivo normal sigue siendo accesible. Un nombre que empieza por `_` oculta
la ruta en Pico, pero no crea una caja fuerte: el archivo sigue siendo entrada
del motor y puede quedar expuesto por una regla de servidor incorrecta,
una plantilla o un plugin. `Robots: noindex` tampoco es control de acceso.

Mantén contraseñas, investigaciones privadas, copias y borradores sensibles
fuera de toda la instalación publicada. No crees enlaces simbólicos desde
`content` a directorios privados; Pico conserva usos legítimos de alias de
archivos y no los convierte en una frontera de seguridad.

## En quién confía Pico

Markdown admite HTML del autor. Twig recibe configuración y datos del sitio;
PHP puede ejecutar plugins. El producto está pensado para contenido y código
de personas de confianza, no para recibir artículos anónimos directamente.
`content_config.escape: true` no es un modo seguro completo para ese caso.
Revisa contribuciones antes de copiarlas al sitio.

El proceso web necesita leer los archivos; no necesita escribir el contenido,
el código o `vendor`. Publica con la cuenta del propietario. Si activas caché
Twig, proporciona una carpeta privada de caché escribible, no permisos de
escritura sobre toda la web. Usa HTTPS y los controles del alojamiento para
una zona de prueba que deba permanecer restringida.

## Actualizaciones y comunicación

Usa parches vigentes de PHP dentro de la matriz comprobada 8.3–8.5. Revisa
dependencias y extensiones con una prueba y una copia antes de cambiarlas.
Un ZIP con hashes correctos identifica sus bytes, pero no certifica que sea
seguro ni sustituye una fuente de confianza.

Los formularios de errores y pruebas del fork y su canal privado se verificaron
en M005. Esa recepción no implica una auditoría de todos los sitios ni una
protección de rama ya aplicada. Para vulnerabilidades,
consulta primero la [política de seguridad de revival](https://github.com/komete4/Pico/blob/revival/SECURITY.md)
y la ruta privada del fork. No envíes secretos en una reproducción ni publiques
detalles sensibles en una PR. Los autores originales no son el soporte de esta
recuperación independiente.
