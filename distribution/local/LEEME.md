# Pico Local — prototipo interno para revisión

Objetivo Windows 11 x64. Esta copia completa es para evaluación interna. **No redistribuyas el ZIP:**
siguen pendientes los derechos de redistribución del runtime de Microsoft y
los requisitos de reconstrucción/relink LGPL. Consulta `licenses/RUNTIME.md` y `licenses/`.

Incluye PHP y el `vcruntime140.dll` local fijado para probar el primer uso sin
descargar nada. UCRT sigue siendo un componente del sistema Windows. El primer
arranque en Windows limpio con Internet desconectado está **pendiente**;
funcionar en el equipo de desarrollo preparado es una prueba distinta.

1. Extrae el ZIP completo en una carpeta que puedas editar. No lo ejecutes dentro del ZIP.
2. Haz doble clic en **Iniciar Pico.cmd**. Mantén su ventana abierta.
3. El navegador se abre cuando Pico responde en **http://127.0.0.1:8139/**.
4. Abre `web/content/index.md` con el Bloc de notas u otro editor de texto plano.
   Cambia una frase, guarda en UTF-8 y refresca el navegador.
5. Para detenerlo, vuelve a la ventana del lanzador y pulsa **Intro**. Ctrl+C o
   cerrar esa ventana también detiene esta instancia. Tus archivos siguen en `web`.

El lanzador no instala PHP/CRT/Composer/Git/Docker en el sistema ni solicita
elevación. Utiliza Windows PowerShell 5.1 y el soporte .NET incluido en
Windows. El servidor escucha sólo en este equipo. Es un servidor de desarrollo,
no un alojamiento público.

Si el puerto 8139 está ocupado, el lanzador muestra un error y no detiene la otra
aplicación. Ciérrala tú y vuelve a intentarlo. Si falta un archivo o el antivirus
lo ha puesto en cuarentena, extrae una copia completa nueva; no desactives el
antivirus ni las políticas de seguridad. Los errores de arranque indican un log
dentro de `runtime/state`. Las políticas de una organización pueden impedir
ejecutar scripts; ese entorno no está validado.

Si PHP aún indica que falta runtime de Microsoft en un equipo limpio, conserva
el mensaje y el log exactos. No descargues DLL sueltas de otros sitios. La
alternativa de sistema es el redistribuible Visual C++ x64 oficial de Microsoft:
revisa sus términos y ejecuta el instalador, que puede necesitar ayuda de
administrador. Sería un paso manual adicional, no un resultado aceptado de
instalación sin preparación. El DLL local probado es 14.44.35211.0.

## Añadir una página o una imagen

Guarda `web/content/hola.md` como texto plano con este contenido:

```markdown
---
Title: Hola
---

# Mi primera página

Estas son mis palabras.
```

Abre **http://127.0.0.1:8139/?hola**. También funciona
`http://127.0.0.1:8139/hola` con el router de este kit. Para el archivo anidado
`web/content/notas/dia.md`, usa `http://127.0.0.1:8139/?notas/dia`.
Comprueba que el nombre acaba en `.md`, no en `.md.txt`; en Guardar como del
Bloc de notas selecciona **Todos los archivos** y UTF-8.

Pon una imagen en `web/assets/foto.jpg` y escribe
`![Describe la imagen](%assets_url%/foto.jpg)` dentro del Markdown.

Cambia el nombre de la web en `web/config/config.yml` (`site_title`). El tema
nativo se selecciona con `theme: default`; los temas opcionales compatibles
van en `web/themes` y requieren sus propias pruebas. El kit no descarga temas.

## Llevarte, respaldar o publicar tu web

Detén Pico antes de mover o respaldar la carpeta. **`web` es tu sitio web.**
Contiene contenido, imágenes, configuración, tema, motor y sus siete librerías.
Conserva junta toda la carpeta `web`. `runtime`, `licenses` y `sources` pertenecen
al kit local de revisión y no son la raíz pública de la web.

Para trasladarla a un hosting PHP compatible, copia `web` a su directorio
protegido y cambia `base_url` en `config/config.yml` por la URL HTTPS pública,
terminada en `/`. Sigue `web/INSTALL.md` para los requisitos PHP y las
protecciones del servidor. No expongas el servidor de desarrollo a Internet.

Para probar otro runtime local, extráelo aparte y copia tu **carpeta `web`
existente completa** al nuevo kit, con ambos detenidos. Haz una copia de
seguridad primero; no extraigas los archivos de ejemplo encima de tu trabajo.
El lanzador nunca reinicia tus Markdown ni tu configuración.

La PR de la issue #21 registra las pruebas en el equipo actual. Siguen sin
verificarse un Windows x64 limpio, el comportamiento de un ZIP descargado con
SmartScreen y una sesión independiente con un principiante. Las pruebas de
funcionamiento no resuelven los permisos de redistribución.
