# Instalar Pico nativo con una línea de terminal

[English](ONE-COMMAND.md) · [Guía completa de instalación, en inglés](INSTALLATION.md)

Este instalador experimental para Linux descarga el kit Compose nativo publicado
de **Pico Revival 0.1.0-beta.1**. Conserva el tema nativo de Pico, su autoría
original y la licencia MIT. Es un fork independiente, no una versión estable ni
un sucesor oficial.

## Antes de empezar

Necesitas Linux con Bash, `curl`, `unzip`, `sha256sum`, las herramientas básicas
de coreutils, Docker Engine y Docker Compose v2 ya instalados. Tu cuenta debe
poder ejecutar `docker info` y `docker compose version` **sin sudo**. El
instalador no instala Docker, cambia permisos del socket ni añade tu cuenta a
grupos. Admite un daemon Docker local, no un contexto remoto: los Markdown y el
daemon deben estar en la misma máquina.

Empieza en una carpeta vacía que te pertenezca. El primer arranque necesita
Internet y espacio para construir el contenedor PHP. Docker descarga la imagen
base fijada y los requisitos de construcción; el kit no contiene una imagen
Pico ya construida. No necesitas PHP, Composer, Git ni Python en el equipo.
El puerto HTTP **8132 debe estar libre**. El servicio escucha sólo en
`127.0.0.1`, sin publicarse en la red.

## Instalar

Pega esta única línea en esa carpeta. Descarga el instalador completo a un
archivo temporal antes de ejecutarlo con Bash:

```sh
( pico_installer=$(mktemp) && trap 'rm -f -- "$pico_installer"' EXIT && curl -fsSL 'https://raw.githubusercontent.com/komete4/Pico/0174bdbc90532a99f8f8ef6168cbbd28129179c9/scripts/install-native.sh' -o "$pico_installer" && bash "$pico_installer" )
```

La referencia inmutable anterior debe quedar resuelta y esa misma línea debe
probarse antes de llevar el comando a la portada pública. La PR enlazada recoge
la ejecución del candidato; un comando candidato no equivale a un despliegue.

El instalador crea `pico/` dentro de tu carpeta actual. Antes de extraerlo,
compara el paquete con su entrada exacta en el
[`SHA256SUMS` publicado](https://github.com/komete4/Pico/releases/download/revival-v0.1.0-beta.1/SHA256SUMS)
y con este SHA-256 fijado:

```text
a361144a1f2f08efd085c9f8add39ac8c5e4ef085c2c93176389264edc18d78a
```

Cuando su propio contenedor está saludable y HTTP responde con 200, muestra
**http://127.0.0.1:8132/** y la ruta exacta de tus Markdown. Abre esa URL, edita
`pico/data/content/index.md`, guarda y recarga el navegador. Crea más páginas
en `pico/data/content/`; las imágenes van en `pico/data/assets/`. La
configuración está en `pico/data/config/config.yml` y los temas en
`pico/data/themes/`.

Repite la misma línea desde la misma carpeta padre para arrancar una instalación
existente. Reutiliza la instalación reconocida y conserva contenido,
configuración y demás archivos. No copia un ZIP nuevo encima ni realiza una
actualización de versión. Rechaza una carpeta `pico/` ajena o incompleta.
Conserva el marcador de instalación y `.env`. El nombre del proyecto Compose
identifica esta instalación; cambiarla de ruta absoluta requiere una migración
deliberada.

## Parar y arrancar

Entra en la carpeta `pico/` exacta que mostró el instalador y ejecuta:

```sh
cd "/tu/ruta/completa/pico"
project=$(sed -n 's/^COMPOSE_PROJECT_NAME=//p' .env)
docker compose --project-directory "$PWD" -f "$PWD/compose.yaml" -p "$project" down
```

`down` para este proyecto y conserva los archivos del equipo. Para volver a
arrancarlo, repite la línea del instalador desde su carpeta padre, o utiliza el
mismo proyecto explícito:

```sh
docker compose --project-directory "$PWD" -f "$PWD/compose.yaml" -p "$project" up --build --detach --wait
```

Las opciones explícitas de archivo y proyecto evitan seleccionar otro proyecto
por variables Compose heredadas. Conserva permiso de escritura para el
propietario de los archivos; el proceso web ve sus montajes de datos en modo de
sólo lectura. No hacen falta permisos `0777` ni ceder los archivos al usuario web.

## Hacer copia y recuperar

1. Para el proyecto como se indica arriba. Desde la carpeta padre de `pico/`,
   guarda la instalación **completa**: `.env`, el marcador del instalador,
   `context/`, los archivos Compose y los cuatro directorios de `data/`:

   ```sh
   backup="pico-backup-$(date +%Y%m%d-%H%M%S).tar.gz"
   tar -czf "$backup" pico
   sha256sum "$backup" > "$backup.sha256"
   ```

2. Conserva el archivo y su checksum fuera de la web y cópialos a un lugar
   seguro. Guarda también la imagen Docker correspondiente si necesitas volver
   a esa imagen exacta. Una imagen sola no es una copia de Markdown/configuración;
   reconstruir no garantiza obtener una imagen idéntica byte a byte.
3. Para restaurar, para primero este proyecto. Desde su carpeta padre original,
   asigna a `backup` el nombre real de una copia de confianza. Los comandos la
   verifican, conservan `pico/` con otro nombre y extraen la copia guardada:

   ```sh
   backup="pico-backup-FECHA.tar.gz"
   sha256sum -c "$backup.sha256" &&
   mv -T -- pico "pico-before-restore-$(date +%Y%m%d-%H%M%S)" &&
   tar -xzf "$backup"
   ```

   Recupera la misma ruta absoluta y los permisos de lectura adecuados. Si no
   existe una carpeta `pico/` actual, omite sólo el paso `mv` tras verificar el
   checksum correctamente.
4. Repite la línea del instalador desde esa carpeta padre. Reconoce la
   instalación restaurada sin sustituir sus archivos. Comprueba las páginas
   editadas, configuración, imágenes y el 404 de una página inexistente antes de
   volver a utilizarla.

Si falla el checksum, no comienza la extracción. Si el puerto 8132 está ocupado
o falla el arranque, el comando devuelve un error: no mata el otro servicio ni
declara éxito. Conserva la instalación preparada para diagnóstico y reintento.
Resuelve la causa, revisa el diagnóstico que muestra o usa el comando Compose
explícito anterior con `logs --tail 50 pico`, y repite el instalador.

Para alojamiento, TLS y actualizaciones, consulta la
[guía independiente de instalación y despliegue, en inglés](INSTALLATION.md).
Comunica problemas reproducibles en
[komete4/Pico#30](https://github.com/komete4/Pico/issues/30). Las pruebas
automatizadas en Linux desechable no demuestran facilidad de uso para un
principiante independiente ni un tiempo de instalación garantizado.
