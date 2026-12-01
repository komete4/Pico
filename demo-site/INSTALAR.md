# Pico Lab · primera instalación manual

Este paquete es experimental y pertenece a la recuperación independiente de
Pico en komete4/Pico, rama revival. Conserva autores y licencia MIT originales.
No es una release estable ni un relevo oficial. Utiliza esta guía para una
instalación nueva en un alojamiento que controlas.

## Antes de subir

1. Usa `pico-website-0.1.0-beta.1.zip` para la web editorial bilingüe y su
   manual completo. `pico-revival-0.1.0-beta.1.zip` es el mínimo nativo con su
   bienvenida. Los builds de CI los llaman `pico-lab-manual.zip` y
   `pico-revival-candidate.zip`, respectivamente.
   El ZIP de fuentes descargado con el botón Code de GitHub no es este instalable.
   Obtén el paquete de los [assets de una release, cuando esté disponible](https://github.com/komete4/Pico/releases),
   o de los artefactos de una ejecución identificada y correcta del
   [constructor del manual](https://github.com/komete4/Pico/actions/workflows/beta-preparation.yml).
2. Compara el SHA-256 del ZIP con su `SHA256SUMS`. En PowerShell:
   `Get-FileHash -Algorithm SHA256 -LiteralPath .\pico-website-0.1.0-beta.1.zip`.
   En Linux: `sha256sum -c SHA256SUMS` desde la carpeta de los archivos.
   Si no coincide, no sigas con esa copia. Guarda ZIP, lista y manifiestos fuera
   del directorio público; el hash no sustituye la confianza en su procedencia.
3. Confirma PHP 8.3, 8.4 o 8.5 con DOM y mbstring nativo, parches de seguridad,
   `display_errors=Off` y registros privados. No hace falta base de datos ni
   ejecutar Composer en el alojamiento.

## Extraer y configurar

4. Extrae en una carpeta nueva. El paquete contiene:

   ```text
   LEEME.md
   lab-manifest.json
   candidate-build-manifest.json
   pico/
       index.php
       .htaccess
       config/config.yml
       content/index.md
       themes/default/
       themes/cabros/      # paquete editorial; el manual sencillo usa lab/
       assets/manual/archivo.svg
       lib/
       vendor/
   ```

5. Publica sólo el contenido de `pico/`, en un sitio de prueba independiente.
   Su document root debe contener directamente `index.php`. Conserva archivos
   ocultos, incluido `.htaccess`. No publiques la carpeta con ZIP/manifiestos.
6. Edita `pico/config/config.yml` antes de subir, o `config/config.yml` desde
   dentro del sitio: cambia `base_url: https://example.com/` por la URL real,
   con `/` final y el prefijo si existe. Cambia `site_title` si quieres.
   Conserva el tema incluido (`cabros` para la web editorial, `lab` para el
   manual sencillo), `debug: false`, `autoescape: html` y caché desactivada.
   El ZIP manual empieza con `rewrite_url: false`: las páginas usan `?publicar`.
   No actives direcciones limpias hasta verificar reglas de servidor.

## Proteger y abrir

7. En Apache 2.4, conserva el `.htaccess` completo: el perfil probado requiere
   AllowOverride All, mod_rewrite, mod_authz_core, mod_dir y PHP. Las reglas
   desactivan listado/MultiViews y deniegan fuentes y PHP ajeno a index.php.
   Si no se aplican, necesitas reglas equivalentes antes de exponer el sitio.
   `rewrite_url: false` no sustituye esa protección; sin mod_rewrite el paquete
   falla con 403.
8. Nginx ignora `.htaccess`: adapta su perfil real, incluidas denegaciones,
   con quien gestione el alojamiento. La guía y las reglas verificadas están en
   [DEPLOYMENT.md](https://github.com/komete4/Pico/blob/revival/docs/revival/DEPLOYMENT.md)
   y [nginx.conf](https://github.com/komete4/Pico/blob/revival/tests/deployment/nginx.conf).
   No uses una regla que ejecute cualquier PHP. Los perfiles probados cubren
   raíz de dominio; subcarpetas, TLS y paneles requieren comprobación propia.
   `php -S` es sólo para vista local, nunca producción.
9. Abre la portada y `?instalar`. Recorre páginas, imagen y estilos. Comprueba
   con el prefijo correcto que `/config/config.yml`, `/content/index.md`,
   `/vendor/autoload.php`, `/lib/Pico.php` y `/themes/cabros/index.twig` (o el tema seleccionado) responden
   403/404 sin mostrar contenido. Una portada con estado 200 no cuenta.
   Abre una ruta inventada y comprueba HTTP 404. Si falla una protección,
   retira la exposición pública hasta corregirla.

## Tu ejercicio

10. Copia `content/index.md` fuera del directorio publicado; cambia una frase
    de la portada, guarda/sube y recarga.
11. Crea `content/hola.md` como UTF-8 con este texto:

    ```markdown
    ---
    Title: Mi primera página
    Description: Mi primera prueba manual con Pico.
    ---

    # Hola desde mi carpeta.

    Estoy probando **Markdown** en mi propia instalación.
    ```

12. Abre `?hola` desde la raíz de tu sitio. Cambia título y frase, guarda/sube
    y vuelve a cargar. Añade después tu propia imagen a `assets/` y enlázala
    siguiendo el capítulo de archivos y rutas.
13. Guarda una copia de `hola.md` fuera del árbol público; retíralo, comprueba
    el 404 y restáuralo. Restaura también la portada original si lo deseas.
14. Registra qué hiciste, dónde dudaste, los errores, la ayuda recibida y tu
    experiencia técnica previa. Mide el tiempo sólo si realmente lo observas.
    Una primera sesión técnica no equivale por sí sola a una prueba de
    principiante independiente. Registra tu sesión por separado: una instalación
    asistida satisfactoria no demuestra por sí sola aceptación de principiantes.

## Si montas el manual sobre el ZIP nativo

Hazlo en una copia nueva. Desde el repositorio, copia `demo-site/content/` a
`content/` sustituyendo la bienvenida de la copia, `demo-site/themes/lab/` a
`themes/lab/` y `demo-site/assets/` a `assets/`. Conserva `themes/default/`:
Lab utiliza su CSS. Usa `demo-site/config/config.yml` como referencia para editar
tu configuración; fija tu URL y no sobrescribas configuraciones de una web real.
La configuración fuente utiliza la dirección de demostración del proyecto.
El ZIP manual cambia sólo su copia a example.com/rewrite:false y lo registra.
Fija tu propia URL y las rutas adecuadas al servidor. El origen inicial de la
demostración está documentado, pero sus cambios posteriores no sustituyen el
manifiesto de este paquete ni una copia de seguridad de tus archivos.
No reemplaces `index.php`, `lib/`, `vendor/`, `.htaccess` ni licencias al añadir
contenido; nunca copies secretos o borradores al árbol público.

El manual completo se abre desde la propia portada. La única hoja de ruta es
[ROADMAP.md](https://github.com/komete4/Pico/blob/revival/ROADMAP.md).
