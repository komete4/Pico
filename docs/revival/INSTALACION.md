# Instalar el candidato independiente de Pico

Este proyecto recupera Pico de forma independiente, conservando su autoría y
licencia MIT. Es experimental: no es un sucesor oficial ni una release pública.
Utiliza un ZIP preparado y conserva su commit completo y SHA256. La instalación
no requiere base de datos, panel de administración, servicio de IA ni Composer
durante la ejecución.

## Elegir el archivo y el destino

| Archivo | Contenido | Uso |
| --- | --- | --- |
| `pico-revival-candidate.zip` | Motor, siete bibliotecas, tema nativo y Markdown inicial | Instalar la carpeta `pico/` extraída o prepararla con Compose. |
| `pico-lab-manual.zip` | El mismo motor y el sitio manual del proyecto con su tema | El sitio instalable es `pico/`; los manifiestos e instrucciones quedan fuera de HTTP. Compose también acepta este ZIP. |
| **Source code (zip)** de GitHub o clon del repositorio | Fuentes de desarrollo, sin un entorno preparado | Seguir [la guía de construcción](BUILD.md), con PHP/Composer, y generar primero el ZIP. |

Un alojamiento PHP existente puede servir el sitio extraído siguiendo
[la guía de Apache/Nginx](DEPLOYMENT.md). El servidor de desarrollo de PHP sirve
para una [vista previa local](../../distribution/site/INSTALL.md), nunca para publicar
en Internet. Este perfil Compose utiliza un único contenedor PHP 8.4 + Apache
con Docker Engine local en Linux o Docker Desktop en modo contenedores Linux y
Compose v2. Python 3.12+ prepara los archivos; ese paso no necesita PHP ni
Composer en el equipo. Utiliza los scripts de la misma revisión que esta guía.

## Preparar una vez e iniciar con Compose

Prepara el sitio en el mismo equipo que contiene sus archivos y ejecuta Docker.
No se utiliza un contexto Docker remoto. Obtén el SHA256 esperado de evidencias
de construcción revisadas: calcular el hash de una descarga desconocida no
demuestra por sí solo su identidad.

```sh
python3 deploy/compose/prepare.py \
  --archive /ruta/pico-revival-candidate.zip \
  --artifact-sha256 SHA256_ESPERADO_DE_64_CARACTERES \
  --base-url http://127.0.0.1:8080/ \
  --output /ruta/mi-sitio-pico
cd /ruta/mi-sitio-pico
docker compose up --build --detach --wait
```

En Windows utiliza `python`, rutas de Windows entre comillas y el acento grave
de PowerShell para continuar líneas, o escribe cada orden en una sola línea.
Abre `http://127.0.0.1:8080/`. No hay un paso previo para construir o cargar una
imagen. El primer inicio descarga la imagen PHP fijada si hace falta y construye
la aplicación localmente; no descarga ni publica una imagen Pico. Composer sigue
siendo necesario para construir desde fuentes, pero no para iniciar el contenedor.

El preparador exige un ZIP nativo o manual limpio, con inventario y hashes
coincidentes. Rechaza builds sucias, enlaces en el archivo, rutas inseguras y
destinos existentes. Nunca sobrescribe una instalación. Para otra vista previa
usa `--port 8081` y `--base-url http://127.0.0.1:8081/`. El perfil sirve una URL
raíz; instalar bajo un subdirectorio necesita una configuración del servidor
probada por separado.

La estructura resultante es:

```text
mi-sitio-pico/
  compose.yaml
  coolify-compose.yaml     # misma política; sin publicar puertos del equipo
  installation.json        # identidad inicial y hashes; fuera de HTTP
  context/                 # motor, configuración del contenedor y manifiestos
  data/
    content/               # páginas Markdown
    config/                # config.yml, incluida la base_url explícita
    assets/                # imágenes y descargas públicas
    themes/                # tema nativo y tema manual, si corresponde
```

Conserva `context/` sin cambios. El contexto de construcción no incluye el
Markdown, los valores de configuración, assets ni cuerpos de los temas del
sitio: están en `data/` y se montan al ejecutar. Los hashes de `installation.json`
describen sólo los datos iniciales; cambiarán al editar. El inicio no vuelve a
preparar ni regenerar los archivos del propietario.

## Publicar editando tus archivos

Edita `data/content/index.md` y recarga el navegador. Crea una página como
`data/content/ejemplo.md`; su ruta es `/ejemplo` y la URL anterior `/?ejemplo`
también funciona. La preparación fija `rewrite_url: true` porque este Apache
habilita reescritura: las rutas desconocidas deben responder 404, sin devolver
la portada por error. Registra ese cambio y la `base_url` explícita en
`installation.json`, con hashes de la configuración original e instalada.
Configuración y temas también
son archivos del equipo. Mantén `base_url` igual a la URL pública final completa,
con barra final. No guardes secretos en assets públicos. Temas y plugins son
código de confianza: revísalos antes de instalarlos. Los plugins permanecen en
el contexto del motor; añadirlos o cambiarlos necesita una construcción revisada.

El propietario puede escribir en sus datos; Apache/PHP se ejecuta con UID/GID
`33:33` y ve los cuatro montajes en modo de sólo lectura. La raíz del contenedor
también es de sólo lectura, se eliminan sus capacidades y únicamente los
directorios temporales de Apache/PHP usan `tmpfs`. Los archivos generados tienen
permisos `0644` y las carpetas `0755`: no se usa `0777` ni se cede su propiedad al
usuario web. Docker Desktop traduce los permisos del equipo de otra forma, pero
los montajes de sólo lectura siguen aplicándose. Protege el directorio padre si
la configuración contiene información sensible.

Recrear el contenedor conserva los datos del equipo:

```sh
docker compose up --detach --force-recreate --wait
docker compose logs --tail 50 pico
docker compose down
```

`down` detiene este proyecto Compose y no borra `data/`. Los registros están en
el almacenamiento limitado de Docker, fuera de HTTP. El perfil desactiva caché
Twig y subidas; activar funciones con escritura requiere un diseño específico.

## Alojamiento y HTTPS

El puerto generado escucha **sólo en 127.0.0.1** para la vista previa local. Para
alojamiento, el administrador debe elegir destino aislado, dominio, terminación
TLS y conexión con el proxy existente y revisar esa configuración. Un proxy en
el mismo equipo puede usar el puerto de loopback; otro contenedor necesita una
red elegida explícitamente hacia el puerto `8080`. No supongas su nombre ni
expongas el socket Docker. Cambia primero `data/config/config.yml` a la
`base_url` HTTPS final. Esta guía local no autoriza cambios en producción,
Coolify, K4 LAB, GKS, DNS ni registros de imágenes.

Los bind mounts usan rutas del equipo que ejecuta el daemon Docker, no las de
un cliente remoto. Por eso estas pruebas usan un daemon local.
[La referencia de montajes de Docker](https://docs.docker.com/engine/storage/bind-mounts/)
explica esa vinculación y el modo de sólo lectura;
[la referencia de servicios Compose](https://docs.docker.com/reference/compose-file/services/)
define los montajes y límites utilizados.

## Usar el directorio preparado con Coolify

Esta receta corresponde a un destino que se apruebe después; no es una conexión
a un panel. `coolify-compose.yaml` se genera desde la misma plantilla de servicio
y seguridad. Sustituye el puerto de loopback por `expose: ["8080"]` y sitúa el
contexto y los cuatro montajes bajo `${PICO_INSTALLATION_DIR:?required}`. No
contiene referencia de registro, puerto del equipo, red ni ruta de servidor
supuestas.

1. Aprobar un destino aislado, dominio público y **directorio absoluto en el
   equipo del daemon Docker**. Preparar una instalación nueva con la
   `--base-url` HTTPS final y copiar todo su directorio mediante un método
   autorizado. Conservar `context/` y los datos editables de `data/`; no volver
   a generar el contenido inicial en cada despliegue. Este trabajo no ha
   copiado nada a un servidor.
2. En el proyecto/entorno elegido de Coolify, crear **Docker Compose Empty** y
   pegar el `coolify-compose.yaml` generado en su editor. Definir
   `PICO_INSTALLATION_DIR` como ese directorio absoluto aprobado en las
   variables del recurso, disponible para la interpolación/construcción de
   Compose y la ejecución. Una ruta local de Windows no corresponde a un
   daemon alojado en Linux.
3. Asignar el dominio elegido al servicio `pico` y al puerto interno `8080`.
   La notación de Coolify es `https://DOMINIO_APROBADO:8080`: el sufijo elige
   el puerto del backend. La `base_url` del sitio sigue siendo
   `https://DOMINIO_APROBADO/`, con HTTPS público normal por el puerto 443.
4. Revisar la definición resultante: el contexto debe ser el `context/`
   copiado y los cuatro montajes su `data/`, manteniendo sólo lectura, UID 33
   y todas las restricciones. Antes de un despliegue autorizado, conservar
   la identidad de la imagen anterior y una copia de todos los datos. Después,
   desplegar ese recurso, revisar registros de construcción/ejecución y
   comprobar contenido HTTP, denegación de archivos privados y páginas ausentes.

El administrador es responsable del frontend, proxy/TLS, permisos y cambio
real del alojamiento; esta receta no los modifica ni autoriza. Coolify documenta
[la ruta Empty y el dominio con puerto interno](https://coolify.io/docs/applications/builds/docker-compose)
y [las variables Compose obligatorias](https://coolify.io/docs/applications/configuration/environment-variables).
Su [documentación del proxy](https://coolify.io/docs/core/networking/proxy/traefik/overview)
describe rutas y certificados HTTPS. El
[inicio de servicios upstream actual](https://github.com/coollabsio/coolify/blob/main/app/Actions/Service/StartService.php)
ejecuta Compose con `up --build`. **Inferencia:** combinar esas capacidades
documentadas con este contexto/datos absolutos debería permitir instalar un
directorio preparado. Se verifica su contrato Docker Compose localmente, no una
versión instalada o un panel concreto de Coolify. Confirmar que la versión
elegida acepta el contexto y los montajes resultantes antes de desplegar; no
debilitar la política para conseguir que el parser acepte la definición.

## Copias, restauración, actualización y vuelta atrás

Antes de cambiar una instalación, detén el proyecto y copia los **cuatro**
directorios de `data/`, `compose.yaml`, `installation.json`, el ZIP exacto y su
SHA256 esperado fuera de HTTP. Conserva además los scripts/contexto revisados
necesarios para reconstruir el motor anterior. Registra el ID/digest de imagen,
el commit y la configuración; una etiqueta mutable sin registrar no es suficiente.
Protege y prueba la copia con la cuenta propietaria de los archivos. Una imagen
Docker por sí sola no es una copia del contenido.

Para restaurar, detén el proyecto, conserva los datos actuales con otro nombre y
recupera todo `data/` en su ruta original, con archivos legibles para UID 33.
Inicia y comprueba portada, navegación, assets, respuesta de página ausente y
protección de archivos privados antes de devolver tráfico. Restaura únicamente
copias fiables: configuración, temas y plugins pueden ejecutar código.

Para actualizar, prepara un **directorio hermano nuevo** desde el ZIP revisado.
Conserva su nuevo `context/` y sustituye sólo sus datos iniciales por una copia
de tu `data/` respaldado, incluidos tema y configuración anteriores. Revisa los
cambios de configuración/API documentados, compara el tema nuevo con el tuyo y
prueba la copia en otro puerto de loopback con su propia URL explícita. El tema
anterior se conserva como dato; no se promete compatibilidad con todos los
plugins o temas históricos. Consulta [el alcance probado de migración](MIGRATION.md).
El cambio de tráfico requiere validación y autorización del alojamiento real.
Conserva el directorio anterior y su copia correspondiente: para volver atrás,
detén el proyecto nuevo e inicia el anterior con sus datos/configuración
respaldados. Si hubo ediciones posteriores a la copia, reconcilia esos cambios
antes del cambio.

El [bundle K4 inmutable anterior](K4-LAB.md) sigue siendo una alternativa para
un sitio congelado que se edita reconstruyendo y cargando su imagen. Este perfil
Compose evita ese paso para cambios de Markdown/configuración/tema; no migra ni
sustituye un despliegue K4 existente.

## Evidencias e imagen preconstruida futura

`tests/compose-inputs.py` prueba ZIP nativo/manual limpios, repetibilidad, hashes,
rechazo de entradas sucias/alteradas/enlazadas y protección del destino existente.
`tests/compose.py` construye e inicia el contenedor real en Docker local, edita
Markdown del equipo, recrea el contenedor, restaura las cuatro carpetas, compara
hashes, comprueba respuestas HTTP 403/404 y demuestra que UID 33 no puede escribir
en motor ni datos. También resuelve `coolify-compose.yaml` con una ruta temporal
absoluta, rechaza la variable ausente, compara las políticas y ejecuta la
variante Coolify añadiendo un puerto temporal sólo de loopback para las pruebas.
Con `--previous-archive ZIP_NATIVO_ANTERIOR`, inicia el artefacto anterior,
publica ediciones del propietario, copia todos los datos, inicia el artefacto
actual con una copia de ese respaldo y vuelve a la imagen anterior exacta más
su copia. Registra ambos SHA256, commits e IDs distintos de imagen, compara
hashes y comprueba contenido, URLs, rutas privadas y páginas ausentes en cada fase.
CI construye el ZIP anterior desde el commit limpio
`bad311bcf73d342f2733b90733d90fd2253c3e85`, en un worktree temporal separado y
mediante el builder existente. Es una prueba de compatibilidad dentro de la
misma familia, no de actualización de producción ni de todas las versiones
anteriores de Pico. El [workflow de instalación](../../.github/workflows/install-container.yml)
lo ejecuta en Ubuntu desechable con token de lectura y acciones fijadas por SHA.
WIN11-WORK no dispone de Docker: las pruebas locales de entrada no demuestran
por sí solas el inicio del contenedor. Consulta la ejecución CI real y sus JSON
antes de afirmar que está verificado. No equivale a una sesión con un principiante.

Una imagen preconstruida podría evitar la construcción local. **Es una propuesta,
no una imagen publicada en este trabajo.** Un nombre posible ligado al repositorio
es `ghcr.io/komete4/pico`, con etiquetas inmutables `sha-COMMIT_COMPLETO` y una
versión explícita sólo después de aprobar una release. La instalación debería
fijar el digest OCI en lugar de `latest`; GitHub documenta
[la descarga por digest](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#pulling-container-images).
Antes de publicar debe nombrarse un responsable de mantenimiento que revise el
digest PHP, dependencias, seguridad, frecuencia de reconstrucción y retención
para volver atrás. Exigir pruebas reales por plataforma `linux/amd64` y
`linux/arm64`, digest multiplataforma, identidades exactas de fuente/artefacto,
licencias MIT y de dependencias, SBOM, procedencia de construcción y evidencias
firmadas/atestadas. Acordar arquitecturas soportadas, responsable y visibilidad
antes de pedir autorización para escribir en el registro. Este workflow no
inicia sesión ni publica imágenes.
