---
Title: Plugins y compatibilidad
Description: Cuándo necesita Pico un plugin, cómo funciona su API 4 y qué límites tienen los complementos históricos.
Language: es
Translations:
  en: "en/reference/plugins"
  es: "referencia/plugins"
---

# Ampliar con una razón.

Un plugin es código PHP que interviene en los eventos de Pico. Puede cambiar
datos, plantillas o la salida. Para una web de páginas, imágenes y enlaces no
hace falta instalar ninguno: el paquete nativo ya contiene lo necesario para
publicar. Antes de añadir uno, escribe qué problema concreto resuelve y cómo
comprobarás que sigue funcionando después de una actualización.

Un plugin ejecuta código con los permisos del proceso PHP. Revisa su origen,
licencia, mantenimiento y dependencias antes de copiarlo. Un artículo Markdown
no necesita esa capacidad. La ausencia de panel no reduce el poder de un
complemento que hayas instalado tú.

## Extensiones disponibles en `revival`

Estas extensiones opcionales de API 4 se incorporaron después de la [versión 0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1). Elige la que resuelva tu caso y sigue su guía de instalación en una copia de tu web.

| Qué quieres publicar | Plugin y primer paso |
| --- | --- |
| Una página de búsqueda en cada idioma del manual | [Pico Search](https://github.com/komete4/Pico/blob/revival/plugins/PicoSearch/README.md#español) incluye páginas de ejemplo en español e inglés y un formulario que funciona sin JavaScript. |
| Una lista de entradas sobre un tema | [Pico Tags](https://github.com/komete4/Pico/blob/revival/plugins/PicoTags/README.md#español) compara el campo `Filter` de la página de archivo con las `Tags` de cada entrada. |
| Enlaces «Siguiente» y «Anterior» en un listado largo | [Pagination](https://github.com/komete4/Pico/blob/revival/plugins/Pagination/README.md#español) divide la lista ordenada que recibe. En un archivo por etiqueta, [filtra antes de paginar](https://github.com/komete4/Pico/blob/revival/plugins/Pagination/examples/archive.twig) para mantener al lector dentro del mismo tema. |
| Un sitemap que refleje los cambios en Markdown | [PicoRobots](https://github.com/komete4/Pico/blob/revival/plugins/PicoRobots/README.md#español) genera XML con las páginas públicas. Revisa las reglas del servidor y la [guía de SEO](%base_url%?referencia/seo). |

Tags y Pagination también funcionan por separado. Usa solo Tags para un listado temático corto o solo Pagination para el índice completo de un blog.

## Cómo los encuentra Pico

La carga local reconoce un archivo `plugins/Nombre.php` o
`plugins/Nombre/Nombre.php`. La clase y el archivo deben corresponder al plugin.
El mecanismo Composer puede registrar complementos aparte; un complemento
local no sustituye sin más al ya registrado con Composer. La instalación nativa
mínima no incluye el instalador Composer histórico ni obliga a usar Composer
en el alojamiento.

Las implementaciones actuales usan `PicoPluginInterface`, normalmente a través
de `AbstractPicoPlugin`, y declaran `API_VERSION = 4`. El archivo
[DummyPlugin.php](https://github.com/komete4/Pico/blob/revival/plugins/DummyPlugin.php)
documenta los eventos reales y sus firmas. Es una plantilla de desarrollo,
desactivada por defecto, no una colección de funciones para activar por probar.

Por ejemplo, este complemento didáctico modifica una variable entregada al tema:

```php
<?php
declare(strict_types=1);

class MiLema extends AbstractPicoPlugin
{
    public const API_VERSION = 4;
    protected $enabled = false;

    public function onPageRendering(string &$templateName, array &$twigVariables): void
    {
        $twigVariables['lema_del_plugin'] = 'Publicar con archivos.';
    }
}
```

Para ensayarlo en una copia, guárdalo como `plugins/MiLema.php`, configura
`MiLema.enabled: true` y añade `{{ lema_del_plugin }}` a la plantilla. Suprimir
esa línea de plantilla y retirar el plugin revierte el ejercicio. Para un lema
fijo es más sencillo `config.lema`: este ejemplo enseña el mecanismo, no una
necesidad del manual.

Los eventos pueden recibir datos por referencia; conserva los tipos y la firma
de la plantilla actual. Si un plugin necesita claves nuevas de metadatos,
regístralas en `onMetaHeaders`. Que una clave propia esté disponible para un
tema no sustituye el contrato de registro para plugins.

## Lo histórico necesita su perfil

El tema histórico API 3 y PicoDeprecated se han probado en una composición
separada, fijada por commits. No están incluidos en el ZIP nativo. Copiar una
carpeta PicoDeprecated no prepara por sí solo su autoload: la guía de
[migración del repositorio](https://github.com/komete4/Pico/blob/revival/docs/revival/MIGRATION.md)
explica ese perfil.

No cambies un `api_version: 3` por `4` para saltarte un error: el número declara
un contrato, no adapta el código. Tampoco deduzcas que todos los plugins 2.x
funcionan porque una migración representativa haya pasado. Revisa cada uno con
su PHP, dependencias y rutas reales. Los endpoints PHP independientes quedan
fuera del perfil mínimo, que sólo permite ejecutar `index.php` directamente.

## Antes de aceptar una extensión

Anota nombre y versión, guarda la copia anterior y prueba portada, páginas
anidadas, 404, metadatos y contenido que afecte el complemento. Comprueba que
no aparecen recursos externos o JavaScript por sorpresa si deseas conservar
este sitio sin ellos. El manifiesto del paquete nativo ya no describe toda tu
instalación después de añadir código externo: conserva también el inventario
y las licencias de tus extensiones.
