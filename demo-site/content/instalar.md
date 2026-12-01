---
Title: Instalar
Description: Instala el ZIP nativo o el manual completo en un alojamiento PHP compatible, configura su dirección y comprueba las protecciones.
Language: es
Translations:
    en: en/install
    es: instalar
---

# Instalar, comprobar, escribir.

Esta guía es para una instalación manual nueva en un alojamiento que tú
controlas. Puedes usarla para tu primera prueba y conservar el manual como
contenido de tu sitio.

<!-- pico-one-command:start -->
<h2 id="pico-one-command">Instala Pico en un comando</h2>

Un comando. Tu propio Pico.

Linux con Docker y Docker Compose. Ejecuta el comando desde una carpeta vacía y abre `http://127.0.0.1:8132/`.

```bash
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

[Guía del instalador, acceso remoto y recuperación](https://github.com/komete4/Pico/blob/revival/docs/revival/UN-COMANDO.md)
<!-- pico-one-command:end -->

## 1. Elige el paquete correcto

| Archivo preparado | Contenido | Uso |
| --- | --- | --- |
| [`pico-revival-0.1.0-beta.1.zip`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-revival-0.1.0-beta.1.zip) | Motor, siete bibliotecas y bienvenida nativa | Empezar con el mínimo |
| [`pico-website-0.1.0-beta.1.zip`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-website-0.1.0-beta.1.zip) | Mismo motor, manual bilingüe y CabrOS | Aprender y editar contenido real |

Estos paquetes pertenecen a la [beta experimental 0.1.0-beta.1](https://github.com/komete4/Pico/releases/tag/revival-v0.1.0-beta.1).
No confundas estos archivos con **Code → Download ZIP** de GitHub: el ZIP de
fuentes no equivale al instalable con bibliotecas.

El paquete del manual añade `LEEME.md`, un manifiesto del laboratorio y el
manifiesto original del candidato fuera de la carpeta `pico/`. **Sólo el
contenido de `pico/` constituye la instalación web.** Conserva los documentos
de verificación en tu equipo, fuera del directorio publicado.

## 2. Comprueba el archivo antes de extraerlo

Guarda el ZIP y su [`SHA256SUMS`](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/SHA256SUMS) juntos. En PowerShell, dentro de esa carpeta:

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath .\pico-website-0.1.0-beta.1.zip
Get-Content -LiteralPath .\SHA256SUMS
```

En Linux, desde la misma carpeta, puedes usar `sha256sum --ignore-missing -c SHA256SUMS`.
Comprueba que el resultado del ZIP descargado sea `OK`. Si lo verificas
manualmente, compara los 64 caracteres de SHA-256, sin importar mayúsculas. Si no coinciden,
consigue una copia correcta antes de seguir. El hash comprueba integridad
respecto a la lista recibida; no autentica al autor si ambos archivos vienen
de una fuente desconocida. Guarda también el commit del manifiesto.

## 3. Confirma los requisitos del alojamiento

La matriz probada del fork cubre **PHP 8.3, 8.4 y 8.5**, con **DOM y mbstring
nativo**, usando versiones con parches de seguridad. No necesitas MySQL ni
Composer para subir el ZIP preparado. Confirma PHP y sus extensiones en el
panel del alojamiento o con el proveedor.

El servidor necesita leer los archivos; no necesita escribir contenido desde
la web. PHP debe tener `display_errors=Off` y enviar errores a registros
privados. No dejes un `phpinfo.php` público tras comprobar la configuración.

## 4. Extrae en una carpeta nueva

No mezcles la primera prueba con una web existente. Extrae el ZIP en tu equipo.
Sube **todo el contenido** de `pico/`, incluido `.htaccess`, a la carpeta nueva
que será el document root, por ejemplo una carpeta llamada `pico-prueba`.
El punto de entrada debe quedar directamente en ese directorio:

```text
pico-prueba/             ← document root que configuras en el alojamiento
├── index.php
├── .htaccess
├── content/index.md
├── config/config.yml
├── themes/default/      ← tema nativo
├── themes/cabros/       ← solo en el paquete bilingüe
├── assets/manual/       ← imagen pública del manual
├── lib/
└── vendor/
```

No apuntes el document root a `content/`, ni a la carpeta exterior con el ZIP
y los manifiestos. Activa los archivos ocultos en el cliente de transferencia
para no perder `.htaccess`.

## 5. Configura tu dirección real

Abre `pico/config/config.yml` antes de subir, o `config/config.yml` si ya estás
dentro del sitio. Sustituye la dirección de ejemplo por tu URL pública exacta,
con `/` final. Por ejemplo, para el paquete del manual:

```yaml
site_title: Mi laboratorio Pico
base_url: https://example.com/pico/
rewrite_url: false
debug: false
timezone: Europe/Madrid
language: es
date_format: 'php:d/m/Y'
theme: cabros
twig_config:
    autoescape: html
    debug: false
    cache: false
```

`example.com` es un ejemplo que debes cambiar. Si publicas en la raíz de un
subdominio, la dirección no lleva `/pico/`. Con `rewrite_url: false`, las páginas
usan consulta, como `?publicar`. Los enlaces con el marcador de Pico se adaptan.

La fuente `demo-site/config/config.yml` utiliza la dirección de demostración
del proyecto y reescritura activada. El constructor del ZIP manual cambia
**sólo su copia** a `https://example.com/` y reescritura desactivada; el manifiesto
registra esa diferencia. Cambia siempre la URL a la de tu copia y comprueba su
contrato de rutas. El origen inicial de la demostración está documentado, pero
los cambios del propietario requieren su propio inventario antes de actualizar;
no sustituyas esos archivos por los del paquete sin compararlos.

## 6. Protege las fuentes antes de abrir el sitio

Pico tiene una estructura plana: hay archivos privados junto a `index.php`.
Que PHP renderice la portada no demuestra que estén protegidos.

**Apache 2.4:** conserva el `.htaccess` completo del paquete. El perfil
comprobado usa `AllowOverride All`, `mod_rewrite`, `mod_authz_core`, `mod_dir`
y un manejador PHP. Desactiva listados y MultiViews, como hacen esas reglas.
Si el alojamiento ignora `.htaccess`, espera a tener reglas equivalentes
verificadas. El paquete devuelve 403 si falta rewrite. `rewrite_url: false`
sólo cambia los enlaces; las protecciones siguen siendo necesarias.

**Nginx:** no interpreta `.htaccess`. Quien administra el alojamiento debe
adaptar el [perfil Nginx real](https://github.com/komete4/Pico/blob/revival/tests/deployment/nginx.conf),
incluidas las denegaciones y el único punto PHP `/index.php`. No basta una
regla genérica que ejecute cualquier `.php`.

Los perfiles de servidor probados cubren una raíz de dominio. Una subcarpeta,
TLS y un panel de hosting necesitan comprobación en su entorno; en Apache
puede hacer falta adaptar `RewriteBase`. Consulta el
[alcance de despliegue](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md).
El servidor integrado `php -S` y el router de previsualización son sólo para
pruebas locales, nunca la receta de producción.

## 7. Comprueba la instalación

1. Abre portada y página interior. Los enlaces y la imagen deben usar tu propia
   dirección; comprueba también que carga el estilo.
2. Solicita `/config/config.yml`, `/content/index.md`, `/vendor/autoload.php`,
   `/lib/Pico.php` y `/themes/cabros/index.twig`, con el prefijo de instalación si
   lo hay. Deben devolver 403 o 404 **sin mostrar su contenido**. Una portada
   de error con respuesta 200 no demuestra una denegación correcta.
3. Prueba una dirección inventada: debe devolver HTTP 404. Puedes ver el estado
   en las herramientas de red del navegador o con `curl -I`, adaptando la URL.
4. Cambia una frase en `content/index.md`, guarda y recarga. Crea después
   `content/hola.md` siguiendo [Publicar](%base_url%?publicar).
5. Si quieres direcciones limpias, verifica las reglas reales y cambia después
   `rewrite_url: true`. Comprueba otra vez enlaces, imágenes y 404.

Si falla una protección, retira la exposición pública hasta corregirla. No
copies secretos ni borradores al árbol web para hacer la prueba.

## Tu ejercicio de primera sesión

Instala en una carpeta nueva, publica una página con tus palabras y una imagen
propia, cambia su título y comprueba su URL. Haz una copia fuera del sitio,
retira la página y restáurala desde esa copia. Anota qué entendiste, dónde te
atascaste, qué ayuda necesitaste y, si lo mides, el tiempo real. No hay un tiempo
demostrado para tu instalación.

La primera experiencia con Pico es valiosa. Registra también la experiencia
técnica previa: una sesión de alguien acostumbrado a servidores no equivale
automáticamente a una prueba de principiante no técnico. R11 y R16 siguen
abiertos hasta evaluar la evidencia correspondiente a cada requisito.
Una instalación relatada en GKS no cierra por sí sola R16.


## Coolify

[Guía de despliegue, persistencia y restauración en Coolify 4.7.10](https://github.com/komete4/Pico/blob/revival/docs/revival/COOLIFY-ES.md)
