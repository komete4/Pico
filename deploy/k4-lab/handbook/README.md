# Publicar los ocho capítulos de Pico Lab

Este procedimiento actualiza en `pico.gks.es` las páginas existentes de plugins, SEO, proyecto y cuaderno en español e inglés. El contenido procede de la revisión documental de la [PR #54](https://github.com/komete4/Pico/pull/54). La base de comparación es la beta pública `1c9f353265ce14dcf42542e1afa43c612c9d66a1`. Los ocho Markdown eran idénticos en la anterior base editorial `902cd36`.

El directorio del sitio es `/srv/pico-lab/site-editorial/pico`. El publicador trabaja exclusivamente sobre los ocho archivos de `content/` enumerados en el código. La instalación o activación de plugins, las rutas de búsqueda y blog, el sitemap y `llms.txt` son operaciones distintas. Los capítulos documentan su disponibilidad en el proyecto.

Antes y después de aplicar, comprueba también las dos portadas, los índices del manual y la página del propietario `?hola`. Registra la respuesta y el tipo de contenido de `/robots.txt`, `/sitemap.xml` y `/llms.txt`. Si el sitio todavía necesita la edición anterior del sitemap y del índice editorial, consulta el [actualizador de esa edición](https://github.com/komete4/Pico/blob/28aee74e8800fa4fb83148423cbff419f67ed472/scripts/update-editorial.py) y coteja su base con el contenido vivo antes de usarlo. El propietario puede haber personalizado la portada.

## Ensayar

Usa una copia de ambas utilidades del mismo commit de operaciones, Python 3, Git, PHP compatible con Pico y el [ZIP editorial publicado](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/pico-website-0.1.0-beta.1.zip). Se validan el SHA-256 del ZIP y la revisión documental integrada. El repositorio de fuentes debe tener historial y una referencia `origin/revival` que contenga el merge.

Obtén una copia nueva del repositorio en el equipo que ejecutará el procedimiento. La rama de operaciones contiene las utilidades. El publicador verifica que la revisión de las ocho páginas pertenece al historial de `origin/revival`.

```sh
DOCS_SHA=841e8e2a70e7c93ebb47f038b849f625052b2de3
repo_pico=$(mktemp -d)
git clone --quiet --branch ops/handbook-close-20261204 https://github.com/komete4/Pico.git "$repo_pico"
cd "$repo_pico/deploy/k4-lab/handbook"
```

Para repetir el ensayo local, indica la ruta del ZIP editorial descargado:

```sh
: "${WEBSITE_ZIP:?Indica la ruta local del ZIP editorial publicado}"
python3 -B rehearse-chapters.py --repo "$repo_pico" --revision "$DOCS_SHA" --archive "$WEBSITE_ZIP"
```

El ensayo extrae el ZIP en una carpeta temporal y usa el PHP y las plantillas reales del paquete para renderizar los ocho capítulos. Comprueba los títulos y encabezados nuevos, repetición, rechazo de ediciones desconocidas y restauración en los ocho archivos ante un resultado antiguo. Introduce una página y una edición de portada propias para comprobar su conservación. Las URLs que imprime durante el ensayo son las rutas que procesa el PHP local. La comprobación de red real se realiza durante la publicación.

## Aplicar en K4

Desde el directorio de las utilidades revisadas en el host, usa la misma variable `DOCS_SHA` y la copia del repositorio `repo_pico`. Si el ensayo se ejecutó en otro equipo, repite el clone en K4. El plan puede ejecutarse con permisos de lectura. Para aplicar hacen falta permisos sobre los capítulos, la carpeta privada de copias y Docker.

```sh
python3 -B publish-chapters.py plan --repo "$repo_pico" --revision "$DOCS_SHA"
python3 -B publish-chapters.py apply --repo "$repo_pico" --revision "$DOCS_SHA"
```

El plan acepta capítulos idénticos al original de referencia o al contenido solicitado, con finales de línea LF o CRLF. Un archivo ausente, cambiado por el propietario o enlazado simbólicamente detiene el plan antes de escribir. `apply` identifica el contenedor Coolify del dominio, comprueba el montaje de solo lectura y vuelve a comprobar los archivos bajo el bloqueo empleado por el actualizador anterior.

El proceso imprime la carpeta privada de reversión bajo `/srv/pico-lab/backups` antes de reemplazar los archivos. Luego abre las ocho URLs por HTTPS y verifica HTTP 200, HTML, el título y el nuevo encabezado específico de cada capítulo. Si hay un error, intenta recuperar los archivos que llegó a escribir. Una modificación posterior de terceros exige revisión antes de restaurar ese archivo. Una segunda ejecución sobre una edición ya aplicada verifica las URLs.

Para revertir una publicación concreta, establece `RECEIPT_DIR` en la ruta absoluta que imprimió esa ejecución:

```sh
: "${RECEIPT_DIR:?Indica la carpeta privada de la publicación que quieres revertir}"
python3 -B publish-chapters.py rollback --receipt "$RECEIPT_DIR"
```
